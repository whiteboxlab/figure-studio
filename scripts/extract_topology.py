#!/usr/bin/env python3
"""Pure-stdlib topology extractor for Mode 4.

Parses real engineering sources into a unified topology.json graph:
- SQL DDL (.sql): tables, columns, PK/FK/UK/not_null flags, foreign-key edges
- Kubernetes YAML (.yaml / .yml with apiVersion/kind): Ingress, Deployment, StatefulSet, Service, env dependencies
- Docker Compose (docker-compose*.yml / compose*.yml): services, images, depends_on edges
- OpenAPI JSON or YAML (.json / .yaml / .yml with openapi/swagger): tags/groups and API endpoints with summaries
- Mermaid (.mmd or Markdown .md fenced ```mermaid blocks): subgraphs, nodes, edges
- Legacy Draw.io (.drawio / .xml with mxGraphModel): containers, vertices, edges
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


def clean_html(text: str) -> str:
    txt = re.sub(r"<br\s*/?>", " / ", text or "", flags=re.I)
    txt = re.sub(r"<[^>]+>", "", txt)
    return re.sub(r"\s+", " ", txt).strip()


def classify_workload_kind(name: str, image: str = "", default: str = "service", fanout: int = 0) -> str:
    blob = f"{name} {image}".lower()
    if any(k in blob for k in ("redis", "memcached", "dragonfly", "valkey", "cache")):
        return "cache"
    if any(k in blob for k in ("kafka", "rabbit", "nats", "pulsar", "mq", "queue")):
        return "queue"
    if any(k in blob for k in ("postgres", "mysql", "mariadb", "mongo", "clickhouse", "orthanc", "pacs", "minio", "elastic", "db")):
        return "database"
    if any(k in blob for k in ("ingress", "nginx", "envoy", "traefik", "gateway", "kong")):
        return "core" if fanout >= 3 else "gateway"
    if fanout >= 3:
        return "core"
    return default


def parse_sql(text: str, source: str) -> dict[str, Any]:
    nodes, edges = [], []
    table_re = re.compile(
        r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"']?([a-zA-Z0-9_.\-]+)[`\"']?\s*\((.*?)\)\s*;",
        re.I | re.S,
    )
    for m in table_re.finditer(text):
        tname = m.group(1).split(".")[-1]
        body = m.group(2)
        cols = []
        pks: set[str] = set()
        uks: set[str] = set()
        for raw_line in body.splitlines():
            line = raw_line.strip().rstrip(",")
            if not line or line.startswith("--"):
                continue
            pk_m = re.match(r"PRIMARY\s+KEY\s*\(([^)]+)\)", line, re.I)
            if pk_m:
                for c in pk_m.group(1).split(","):
                    pks.add(c.strip().strip("`\"'"))
                continue
            uk_m = re.match(r"(?:CONSTRAINT\s+\S+\s+)?UNIQUE(?:\s+KEY|\s+INDEX)?(?:\s+\S+)?\s*\(([^)]+)\)", line, re.I)
            if uk_m:
                for c in uk_m.group(1).split(","):
                    uks.add(c.strip().strip("`\"'"))
                continue
            fk_m = re.search(
                r"FOREIGN\s+KEY\s*\(([^)]+)\)\s*REFERENCES\s+[`\"']?([a-zA-Z0-9_.\-]+)[`\"']?\s*\(([^)]+)\)",
                line,
                re.I,
            )
            if fk_m:
                col_from = fk_m.group(1).strip().strip("`\"'")
                tgt_table = fk_m.group(2).split(".")[-1]
                col_to = fk_m.group(3).strip().strip("`\"'")
                edges.append({"from": tname, "to": tgt_table, "label": f"{col_from} -> {col_to}", "style": "solid"})
                continue
            if re.match(r"(?:KEY|INDEX|CONSTRAINT|CHECK)\b", line, re.I):
                continue
            col_m = re.match(r"[`\"']?([a-zA-Z0-9_]+)[`\"']?\s+([a-zA-Z0-9_(),\s]+)", line)
            if col_m:
                cname = col_m.group(1)
                ctype = col_m.group(2).strip().split()[0]
                inline_pk = bool(re.search(r"\bPRIMARY\s+KEY\b", line, re.I))
                inline_uk = bool(re.search(r"\bUNIQUE\b", line, re.I))
                inline_fk = re.search(r"REFERENCES\s+[`\"']?([a-zA-Z0-9_.\-]+)[`\"']?\s*\(([^)]+)\)", line, re.I)
                if inline_pk:
                    pks.add(cname)
                if inline_uk:
                    uks.add(cname)
                if inline_fk:
                    edges.append({"from": tname, "to": inline_fk.group(1).split(".")[-1], "label": f"{cname} -> {inline_fk.group(2).strip()}", "style": "solid"})
                cols.append({
                    "name": cname,
                    "type": ctype,
                    "not_null": bool(re.search(r"\bNOT\s+NULL\b", line, re.I)),
                })

        for c in cols:
            flags = []
            if c["name"] in pks:
                flags.append("PK")
            if c["name"] in uks:
                flags.append("UK")
            if any(e["from"] == tname and e["label"].startswith(c["name"] + " ") for e in edges):
                flags.append("FK")
            c["keys"] = flags

        nodes.append({
            "id": tname,
            "label": tname,
            "kind": "database",
            "role": f"{len(cols)} cols",
            "columns": cols,
            "provenance": source,
        })
    return {"source_type": "sql", "source": source, "groups": [], "nodes": nodes, "edges": edges, "warnings": []}


def parse_k8s(text: str, source: str) -> dict[str, Any]:
    """Pure-stdlib multi-document Kubernetes YAML parser (Ingress, Deployment, StatefulSet, Service, env refs)."""
    docs = re.split(r"(?m)^---\s*$", text)
    workloads: dict[str, dict[str, Any]] = {}
    services: dict[str, dict[str, Any]] = {}
    ingresses: list[dict[str, Any]] = []
    namespaces: set[str] = set()

    for doc in docs:
        if not doc.strip():
            continue
        kind_m = re.search(r"(?m)^\s*kind\s*:\s*([A-Za-z0-9_]+)", doc)
        if not kind_m:
            continue
        k8s_kind = kind_m.group(1).strip()

        # Extract metadata block name & namespace cleanly
        meta_m = re.search(r"(?ms)^metadata\s*:\s*\n((?:[ \t]+.*\n?)*)", doc)
        meta_block = meta_m.group(1) if meta_m else ""
        name_m = re.search(r"(?m)^\s+name\s*:\s*([^\s#]+)", meta_block)
        ns_m = re.search(r"(?m)^\s+namespace\s*:\s*([^\s#]+)", meta_block)
        if not name_m:
            continue
        name = name_m.group(1).strip("\"'")
        ns = ns_m.group(1).strip("\"'") if ns_m else ""
        if ns:
            namespaces.add(ns)

        if k8s_kind in ("Deployment", "StatefulSet", "DaemonSet"):
            rep_m = re.search(r"(?m)^\s+replicas\s*:\s*(\d+)", doc)
            replicas = int(rep_m.group(1)) if rep_m else 1
            images = [m.strip("\"'") for m in re.findall(r"(?m)^\s+image\s*:\s*([^\s#]+)", doc)]
            cports = [int(p) for p in re.findall(r"(?m)^\s+containerPort\s*:\s*(\d+)", doc)]
            cnames = re.findall(r"(?ms)containers\s*:\s*\n(?:\s*-\s*name\s*:\s*([^\s#]+))", doc)
            # Parse env name/value pairs
            envs: list[tuple[str, str]] = []
            env_pairs = re.findall(
                r"(?m)^\s*-\s*name\s*:\s*([A-Za-z0-9_]+)\s*\n\s*value\s*:\s*([^\n#]+)",
                doc,
            )
            for ek, ev in env_pairs:
                envs.append((ek.strip(), ev.strip().strip("\"'")))
            workloads[name] = {
                "name": name,
                "k8s_kind": k8s_kind,
                "namespace": ns,
                "replicas": replicas,
                "image": images[0] if images else "",
                "containers": [c.strip("\"'") for c in cnames],
                "ports": cports,
                "envs": envs,
            }
        elif k8s_kind == "Service":
            ports = [int(p) for p in re.findall(r"(?m)^\s*(?:-\s*)?port\s*:\s*(\d+)", doc)]
            sel_m = re.search(r"(?m)^\s+app\s*:\s*([^\s#]+)", doc)
            services[name] = {
                "name": name,
                "ports": ports,
                "target": sel_m.group(1).strip("\"'") if sel_m else name,
            }
        elif k8s_kind == "Ingress":
            host_m = re.search(r"(?m)^\s*(?:-\s*)?host\s*:\s*([^\s#]+)", doc)
            host = host_m.group(1).strip("\"'") if host_m else ""
            routes: list[dict[str, Any]] = []
            path_blocks = re.split(r"(?m)^\s*-\s*path\s*:\s*", doc)[1:]
            for blk in path_blocks:
                path_val = blk.splitlines()[0].strip().strip("\"'")
                svc_m = re.search(r"(?m)service\s*:\s*\n\s*name\s*:\s*([^\s#]+)", blk)
                if not svc_m:
                    svc_m = re.search(r"(?m)serviceName\s*:\s*([^\s#]+)", blk)
                port_m = re.search(r"(?m)(?:number|servicePort)\s*:\s*(\d+)", blk)
                if svc_m:
                    routes.append({
                        "path": path_val,
                        "service": svc_m.group(1).strip("\"'"),
                        "port": int(port_m.group(1)) if port_m else None,
                    })
            ingresses.append({"name": name, "namespace": ns, "host": host, "routes": routes})

    known_targets = set(workloads.keys()) | set(services.keys())
    groups: list[dict[str, Any]] = []
    default_ns = sorted(namespaces)[0] if namespaces else ""
    ns_gid = f"ns_{re.sub(r'[^a-zA-Z0-9_]', '_', default_ns)}" if default_ns else None
    if ns_gid:
        groups.append({"id": ns_gid, "label": f"Kubernetes Namespace: {default_ns}"})

    # Compute env-based outgoing edges first so high fan-out workloads get kind='core'
    raw_edges: list[dict[str, Any]] = []
    fanout_counts: dict[str, int] = {}
    for wname, info in workloads.items():
        seen_tgt: set[str] = set()
        for ek, ev in info["envs"]:
            for tgt in sorted(known_targets, key=len, reverse=True):
                if tgt == wname or tgt in seen_tgt:
                    continue
                if re.search(rf"(?<![a-zA-Z0-9_\-]){re.escape(tgt)}(?![a-zA-Z0-9_\-])", ev):
                    seen_tgt.add(tgt)
                    raw_edges.append({"from": wname, "to": tgt, "label": ek, "style": "solid"})
                    fanout_counts[wname] = fanout_counts.get(wname, 0) + 1
                    break

    nodes: list[dict[str, Any]] = []
    for ing in ingresses:
        route_summary = ", ".join(r["path"] for r in ing["routes"][:3])
        nodes.append({
            "id": ing["name"],
            "label": ing["name"],
            "kind": "gateway",
            "role": f"Ingress ({ing['host'] or route_summary})",
            "group": ns_gid,
            "routes": ing["routes"],
            "provenance": source,
        })
        for r in ing["routes"]:
            tgt = services.get(r["service"], {}).get("target", r["service"])
            raw_edges.append({"from": ing["name"], "to": tgt, "label": r["path"], "style": "solid"})

    for wname, info in workloads.items():
        svc = services.get(wname, {})
        ports = svc.get("ports") or info["ports"]
        port_str = f":{ports[0]}" if ports else ""
        short_kind = "Deploy" if info["k8s_kind"] == "Deployment" else info["k8s_kind"]
        default_k = "database" if info["k8s_kind"] == "StatefulSet" else "service"
        kind = classify_workload_kind(wname, info["image"], default=default_k, fanout=fanout_counts.get(wname, 0))
        nodes.append({
            "id": wname,
            "label": wname,
            "kind": kind,
            "k8s_kind": info["k8s_kind"],
            "role": f"{short_kind} x{info['replicas']} {port_str}".strip(),
            "image": info["image"],
            "containers": info["containers"],
            "replicas": info["replicas"],
            "ports": ports,
            "env_map": {ek: ev for ek, ev in info["envs"]},
            "group": ns_gid,
            "provenance": source,
        })

    # Add standalone Services without a matching workload
    for sname, sinfo in services.items():
        if sname not in workloads:
            port_str = f":{sinfo['ports'][0]}" if sinfo["ports"] else ""
            nodes.append({
                "id": sname,
                "label": sname,
                "kind": classify_workload_kind(sname),
                "role": f"Service {port_str}".strip(),
                "group": ns_gid,
                "provenance": source,
            })

    return {
        "source_type": "kubernetes",
        "source": source,
        "groups": groups,
        "nodes": nodes,
        "edges": raw_edges,
        "warnings": [] if nodes else [f"No Kubernetes workloads parsed from {source}"],
    }


def parse_compose(text: str, source: str) -> dict[str, Any]:
    """Lightweight indent-based parser for docker-compose services/depends_on/ports."""
    lines = text.splitlines()
    nodes, edges = [], []
    in_services = False
    cur_svc: str | None = None
    in_depends = False
    svc_data: dict[str, dict[str, Any]] = {}

    for raw in lines:
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        stripped = raw.strip()
        if indent == 0:
            in_services = stripped.startswith("services:")
            cur_svc = None
            in_depends = False
            continue
        if not in_services:
            continue
        if indent == 2 and stripped.endswith(":"):
            cur_svc = stripped[:-1].strip()
            svc_data[cur_svc] = {"image": "", "ports": [], "depends": []}
            in_depends = False
            continue
        if cur_svc and indent == 4:
            in_depends = stripped.startswith("depends_on:")
            if stripped.startswith("image:"):
                svc_data[cur_svc]["image"] = stripped.split(":", 1)[1].strip().strip("\"'")
            continue
        if cur_svc and in_depends and indent >= 6:
            dep = stripped.lstrip("- ").rstrip(":").strip()
            if dep and dep not in ("condition", "restart", "required"):
                if ":" in dep:
                    dep = dep.split(":", 1)[0].strip()
                if dep and dep not in svc_data[cur_svc]["depends"]:
                    svc_data[cur_svc]["depends"].append(dep)

    for sname, info in svc_data.items():
        kind = classify_workload_kind(sname, info["image"], fanout=len(info["depends"]))
        nodes.append({
            "id": sname,
            "label": sname,
            "kind": kind,
            "role": info["image"] or "service",
            "provenance": source,
        })
        for dep in info["depends"]:
            edges.append({"from": sname, "to": dep, "label": "depends_on", "style": "solid"})

    return {"source_type": "docker-compose", "source": source, "groups": [], "nodes": nodes, "edges": edges, "warnings": []}


def parse_mermaid(text: str, source: str) -> dict[str, Any]:
    fence = re.search(r"```mermaid\s*\n(.*?)```", text, re.S | re.I)
    body = fence.group(1) if fence else text
    nodes_map: dict[str, dict[str, Any]] = {}
    groups: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    group_stack: list[str] = []

    def resolve_kind(label: str, shape: str) -> str:
        if shape == "database":
            return classify_workload_kind(label, default="database")
        if shape == "decision":
            return "decision"
        return classify_workload_kind(label, default="service")

    def ensure_node(nid: str, raw_label: str = "", shape: str = "service") -> None:
        clean_lbl = raw_label.strip("\"' ")
        if nid not in nodes_map:
            lbl = clean_lbl or nid
            nodes_map[nid] = {
                "id": nid,
                "label": lbl,
                "kind": resolve_kind(lbl, shape),
                "group": group_stack[-1] if group_stack else None,
                "provenance": source,
            }
        elif clean_lbl and nodes_map[nid]["label"] == nid:
            nodes_map[nid]["label"] = clean_lbl
            nodes_map[nid]["kind"] = resolve_kind(clean_lbl, shape)

    node_token = r"([a-zA-Z0-9_\-]+)(?:\[\(([^)]+)\)\]|\(\[([^\]]+)\]\)|\[([^\]]+)\]|\(([^)]+)\)|\{([^}]+)\})?"
    edge_re = re.compile(
        rf"^\s*{node_token}\s*(-->|-.->|==>|--\s*([^->]+?)\s*-->|-\.\s*([^->]+?)\s*\.->)\s*(?:\|([^|]+)\|)?\s*{node_token}"
    )

    for raw in body.splitlines():
        line = raw.strip()
        if not line or line.startswith("%%") or re.match(r"^(graph|flowchart|classDef|class|style|linkStyle)\b", line, re.I):
            continue
        sg = re.match(r"^subgraph\s+([a-zA-Z0-9_\-]+)?\s*(?:\[([^\]]+)\]|(.+))?$", line, re.I)
        if sg:
            gid = sg.group(1) or f"group_{len(groups) + 1}"
            glabel = (sg.group(2) or sg.group(3) or gid).strip("\"' ")
            groups.append({"id": gid, "label": glabel})
            group_stack.append(gid)
            continue
        if line == "end" and group_stack:
            group_stack.pop()
            continue

        em = edge_re.match(line)
        if em:
            a_id = em.group(1)
            a_lbl = em.group(2) or em.group(3) or em.group(4) or em.group(5) or em.group(6) or ""
            a_kind = "database" if em.group(2) else ("decision" if em.group(6) else "service")
            op = em.group(7)
            e_lbl = (em.group(8) or em.group(9) or em.group(10) or "").strip()
            b_id = em.group(11)
            b_lbl = em.group(12) or em.group(13) or em.group(14) or em.group(15) or em.group(16) or ""
            b_kind = "database" if em.group(12) else ("decision" if em.group(16) else "service")
            ensure_node(a_id, a_lbl, a_kind)
            ensure_node(b_id, b_lbl, b_kind)
            edges.append({
                "from": a_id,
                "to": b_id,
                "label": e_lbl,
                "style": "dashed" if "." in op else "solid",
            })
            continue

        nm = re.match(rf"^\s*{node_token}\s*$", line)
        if nm:
            nid = nm.group(1)
            lbl = nm.group(2) or nm.group(3) or nm.group(4) or nm.group(5) or nm.group(6) or ""
            kind = "database" if nm.group(2) else ("decision" if nm.group(6) else "service")
            ensure_node(nid, lbl, kind)

    return {
        "source_type": "mermaid",
        "source": source,
        "groups": groups,
        "nodes": list(nodes_map.values()),
        "edges": edges,
        "warnings": [],
    }


def parse_drawio(text: str, source: str) -> dict[str, Any]:
    root = ET.fromstring(text)
    cells = root.findall(".//mxCell")
    parent_children: dict[str, int] = {}
    for c in cells:
        p = c.attrib.get("parent")
        if p and c.attrib.get("vertex") == "1":
            parent_children[p] = parent_children.get(p, 0) + 1

    groups, nodes, edges = [], [], []
    for c in cells:
        cid = c.attrib.get("id", "")
        if cid in ("0", "1"):
            continue
        style = c.attrib.get("style", "")
        label = clean_html(c.attrib.get("value", ""))
        if c.attrib.get("edge") == "1":
            src = c.attrib.get("source")
            tgt = c.attrib.get("target")
            if src and tgt:
                edges.append({
                    "from": src,
                    "to": tgt,
                    "label": label,
                    "style": "dashed" if "dashed=1" in style else "solid",
                })
        elif c.attrib.get("vertex") == "1":
            is_group = parent_children.get(cid, 0) > 0 or "swimlane" in style or "container=1" in style
            if is_group:
                groups.append({"id": cid, "label": label or cid})
            else:
                kind = "service"
                if "cylinder" in style:
                    kind = classify_workload_kind(label, default="database")
                elif "rhombus" in style:
                    kind = "decision"
                elif "cloud" in style:
                    kind = "external"
                nodes.append({
                    "id": cid,
                    "label": label or cid,
                    "kind": kind,
                    "group": c.attrib.get("parent") if c.attrib.get("parent") not in ("0", "1") else None,
                    "provenance": source,
                })

    return {"source_type": "drawio", "source": source, "groups": groups, "nodes": nodes, "edges": edges, "warnings": []}


def _plural(n: int, singular: str) -> str:
    return f"{n} {singular}" if n == 1 else f"{n} {singular}s"


def parse_openapi(text: str, source: str) -> dict[str, Any]:
    title = "API Gateway"
    version = ""
    tag_eps: dict[str, list[dict[str, str]]] = {}

    stripped = text.lstrip()
    if stripped.startswith("{"):
        spec = json.loads(text)
        title = spec.get("info", {}).get("title", title)
        version = str(spec.get("openapi") or spec.get("swagger") or "")
        for path, ops in (spec.get("paths") or {}).items():
            if not isinstance(ops, dict):
                continue
            for method, meta in ops.items():
                if method.lower() not in ("get", "post", "put", "patch", "delete"):
                    continue
                tags = (meta or {}).get("tags") or ["default"]
                tag_eps.setdefault(tags[0], []).append({
                    "endpoint": f"{method.upper()} {path}",
                    "summary": str((meta or {}).get("summary", "")).strip(),
                })
    else:
        # Lightweight stdlib OpenAPI YAML extraction
        ver_m = re.search(r"(?m)^(?:openapi|swagger)\s*:\s*([^\s#]+)", text)
        version = ver_m.group(1).strip("\"'") if ver_m else ""
        title_m = re.search(r"(?m)^\s+title\s*:\s*([^\n#]+)", text)
        if title_m:
            title = title_m.group(1).strip().strip("\"'")
        cur_path = ""
        cur_method = ""
        cur_tag = "default"
        cur_summary = ""
        in_paths = False

        def flush_op() -> None:
            nonlocal cur_method, cur_tag, cur_summary
            if cur_path and cur_method:
                tag_eps.setdefault(cur_tag, []).append({
                    "endpoint": f"{cur_method.upper()} {cur_path}",
                    "summary": cur_summary,
                })
            cur_method = ""
            cur_tag = "default"
            cur_summary = ""

        for raw in text.splitlines():
            if not raw.strip() or raw.strip().startswith("#"):
                continue
            indent = len(raw) - len(raw.lstrip(" "))
            s = raw.strip()
            if indent == 0:
                if in_paths:
                    flush_op()
                in_paths = s.startswith("paths:")
                continue
            if not in_paths:
                continue
            if indent == 2 and s.startswith("/") and s.endswith(":"):
                flush_op()
                cur_path = s[:-1].strip("\"'")
            elif indent == 4 and s.rstrip(":").lower() in ("get", "post", "put", "patch", "delete"):
                flush_op()
                cur_method = s.rstrip(":").lower()
            elif cur_method and indent >= 6:
                if s.startswith("summary:"):
                    cur_summary = s.split(":", 1)[1].strip().strip("\"'")
                elif s.startswith("tags:"):
                    inline = s.split(":", 1)[1].strip()
                    m_inline = re.search(r"\[([^\]]+)\]", inline)
                    if m_inline:
                        cur_tag = m_inline.group(1).split(",")[0].strip().strip("\"'")
                elif s.startswith("- ") and cur_tag == "default":
                    cur_tag = s[2:].strip().strip("\"'")
        flush_op()

    gid = "grp_openapi"
    groups = [{"id": gid, "label": f"OpenAPI {version}".strip()}]
    nodes = [{
        "id": "api_gateway",
        "label": title,
        "kind": "gateway",
        "role": f"OpenAPI {version}".strip(),
        "group": gid,
        "provenance": source,
    }]
    edges = []
    for tag, eps in tag_eps.items():
        tid = "api_" + re.sub(r"[^a-zA-Z0-9_]", "_", tag.lower())
        nodes.append({
            "id": tid,
            "label": tag,
            "kind": "service",
            "role": _plural(len(eps), "endpoint"),
            "group": gid,
            "endpoints": eps[:8],
            "provenance": source,
        })
        edges.append({"from": "api_gateway", "to": tid, "label": _plural(len(eps), "route"), "style": "solid"})
    return {"source_type": "openapi", "source": source, "groups": groups, "nodes": nodes, "edges": edges, "warnings": []}


def parse_file(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    ext = path.suffix.lower()
    name = path.name.lower()
    if ext == ".sql":
        return parse_sql(text, str(path))
    if ext == ".drawio" or (ext == ".xml" and "mxGraphModel" in text):
        return parse_drawio(text, str(path))
    if ext == ".mmd" or (ext == ".md" and "```mermaid" in text.lower()):
        return parse_mermaid(text, str(path))
    if ext in (".yml", ".yaml") and re.search(r"(?m)^\s*apiVersion\s*:", text) and re.search(r"(?m)^\s*kind\s*:", text):
        return parse_k8s(text, str(path))
    if ext in (".yml", ".yaml") and re.search(r"(?m)^(?:openapi|swagger)\s*:", text) and re.search(r"(?m)^paths\s*:", text):
        return parse_openapi(text, str(path))
    if "compose" in name and ext in (".yml", ".yaml"):
        return parse_compose(text, str(path))
    if ext == ".json" and ('"openapi"' in text or '"swagger"' in text):
        return parse_openapi(text, str(path))
    if "CREATE TABLE" in text.upper():
        return parse_sql(text, str(path))
    if "services:" in text and ext in (".yml", ".yaml"):
        return parse_compose(text, str(path))
    return {"source_type": "unknown", "source": str(path), "groups": [], "nodes": [], "edges": [], "warnings": [f"Unrecognized format for {path}"]}


def reconcile_and_diagnose(merged: dict[str, Any]) -> dict[str, Any]:
    """Merge duplicate entities across multi-file sources (e.g., K8s + Mermaid) and emit cross-source diagnostics."""
    # Map normalized label -> canonical node (prefer nodes with richer infrastructure metadata such as K8s)
    by_label: dict[str, dict[str, Any]] = {}
    id_remap: dict[str, str] = {}
    dedup_nodes: list[dict[str, Any]] = []

    def richness(n: dict[str, Any]) -> int:
        return sum(1 for k in ("k8s_kind", "replicas", "image", "routes", "columns", "endpoints") if n.get(k))

    # Pass 1: pick richest canonical node per normalized label
    for n in merged["nodes"]:
        key = n.get("label", n["id"]).strip().lower()
        if key not in by_label:
            by_label[key] = dict(n)
        else:
            cur = by_label[key]
            if richness(n) > richness(cur):
                # Keep semantic group if the existing node had a non-namespace group
                old_grp = cur.get("group")
                merged_n = dict(n)
                if old_grp and not str(old_grp).startswith("ns_"):
                    merged_n["group"] = old_grp
                id_remap[cur["id"]] = merged_n["id"]
                by_label[key] = merged_n
            else:
                # Merge semantic Mermaid group onto canonical K8s node
                new_grp = n.get("group")
                if new_grp and not str(new_grp).startswith("ns_") and (not cur.get("group") or str(cur.get("group")).startswith("ns_")):
                    cur["group"] = new_grp
                id_remap[n["id"]] = cur["id"]

    dedup_nodes = list(by_label.values())
    node_by_id = {n["id"]: n for n in dedup_nodes}

    # Drop unused namespace wrapper groups if all members moved into semantic groups
    used_groups = {n.get("group") for n in dedup_nodes if n.get("group")}
    merged["groups"] = [g for g in merged["groups"] if g["id"] in used_groups]
    merged["nodes"] = dedup_nodes

    # Pass 2: remap & deduplicate edges while checking protocol mismatches (e.g., http:// vs gRPC)
    diagnostics: list[dict[str, str]] = []
    edge_map: dict[tuple[str, str], dict[str, Any]] = {}
    for e in merged["edges"]:
        u = id_remap.get(e["from"], e["from"])
        v = id_remap.get(e["to"], e["to"])
        if u == v:
            continue
        pair = (u, v)
        ne = {**e, "from": u, "to": v}
        if pair not in edge_map:
            edge_map[pair] = ne
        else:
            prev = edge_map[pair]
            # Check protocol conflict (K8s env http:// vs semantic gRPC label)
            src_node = node_by_id.get(u, {})
            env_val = str((src_node.get("env_map") or {}).get(prev.get("label", ""), "")) or str((src_node.get("env_map") or {}).get(ne.get("label", ""), ""))
            combined_lbl = f"{prev.get('label', '')} {ne.get('label', '')}".lower()
            if "http://" in env_val.lower() and "grpc" in combined_lbl:
                diagnostics.append({
                    "kind": "protocol-mismatch",
                    "detail": f"Edge {u} -> {v} has K8s env '{env_val}' while topology label mentions gRPC.",
                })
            # Prefer human-readable semantic label over raw ALL_CAPS env var name
            prev_is_env = bool(re.fullmatch(r"[A-Z0-9_]+", prev.get("label", "")))
            new_is_env = bool(re.fullmatch(r"[A-Z0-9_]+", ne.get("label", "")))
            if prev_is_env and not new_is_env and ne.get("label"):
                prev["label"] = ne["label"]
            if ne.get("style") == "dashed":
                prev["style"] = "dashed"
    merged["edges"] = list(edge_map.values())

    # Pass 3: Cross-source diagnostics (unrouted OpenAPI prefixes, single-replica StatefulSets, high fan-out hubs)
    ingress_prefixes: list[str] = []
    for n in dedup_nodes:
        for r in n.get("routes") or []:
            if r.get("path"):
                ingress_prefixes.append(str(r["path"]))
        if n.get("k8s_kind") == "StatefulSet" and n.get("replicas") == 1:
            diagnostics.append({
                "kind": "single-replica-stateful",
                "detail": f"StatefulSet '{n['id']}' runs with replicas=1 (single point of failure).",
            })

    if ingress_prefixes:
        for n in dedup_nodes:
            for ep in n.get("endpoints") or []:
                ep_str = ep["endpoint"] if isinstance(ep, dict) else str(ep)
                parts = ep_str.split(" ", 1)
                ep_path = parts[1].strip() if len(parts) == 2 else ep_str
                if not any(ep_path.startswith(pfx) for pfx in ingress_prefixes):
                    diagnostics.append({
                        "kind": "unrouted-openapi-endpoint",
                        "detail": f"OpenAPI endpoint '{ep_str}' has no matching Kubernetes Ingress path rule (configured prefixes: {ingress_prefixes}).",
                    })

    out_counts: dict[str, int] = {}
    for e in merged["edges"]:
        out_counts[e["from"]] = out_counts.get(e["from"], 0) + 1
    for nid, cnt in out_counts.items():
        if cnt >= 4:
            diagnostics.append({
                "kind": "high-fanout-hub",
                "detail": f"Node '{nid}' fans out to {cnt} downstream dependencies; treat as hero hub in layout.",
            })

    merged["diagnostics"] = diagnostics
    return merged


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract normalized topology.json from SQL/Kubernetes/Compose/OpenAPI/Mermaid/Drawio.")
    parser.add_argument("source", help="Source file or directory.")
    parser.add_argument("--out", "-o", default="", help="Optional path to write topology.json.")
    args = parser.parse_args()

    src = Path(args.source)
    if not src.exists():
        print(f"ERROR: source not found: {src}", file=sys.stderr)
        return 1

    if src.is_file():
        topo = parse_file(src)
    else:
        merged: dict[str, Any] = {
            "source_type": "directory",
            "source": str(src),
            "parsed_sources": [],
            "groups": [],
            "nodes": [],
            "edges": [],
            "warnings": [],
            "diagnostics": [],
        }
        seen_groups: set[str] = set()
        seen_nodes: set[str] = set()
        for f in sorted(src.rglob("*")):
            if not f.is_file():
                continue
            ext = f.suffix.lower()
            if ext not in (".sql", ".yml", ".yaml", ".json", ".mmd", ".md", ".drawio"):
                continue
            if any(part in (".git", "node_modules", ".venv", "dist", "__pycache__") for part in f.parts):
                continue
            if ext == ".md":
                txt_peek = f.read_text(encoding="utf-8", errors="replace")
                if "```mermaid" not in txt_peek.lower():
                    continue
            sub = parse_file(f)
            if sub.get("warnings"):
                merged["warnings"].extend(sub["warnings"])
            if sub["nodes"]:
                merged["parsed_sources"].append({"file": str(f), "source_type": sub["source_type"], "nodeCount": len(sub["nodes"])})
                for g in sub["groups"]:
                    if g["id"] not in seen_groups:
                        seen_groups.add(g["id"])
                        merged["groups"].append(g)
                for n in sub["nodes"]:
                    if n["id"] not in seen_nodes:
                        seen_nodes.add(n["id"])
                        merged["nodes"].append(n)
                merged["edges"].extend(sub["edges"])
        topo = reconcile_and_diagnose(merged)

    topo["summary"] = {
        "groupCount": len(topo["groups"]),
        "nodeCount": len(topo["nodes"]),
        "edgeCount": len(topo["edges"]),
    }
    encoded = json.dumps(topo, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(encoded, encoding="utf-8")
    print(encoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
