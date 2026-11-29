#!/usr/bin/env python3
"""Pure-stdlib topology extractor for Mode 4.

Parses real engineering sources into a unified topology.json graph:
- SQL DDL (.sql): tables, columns, PK/FK/UK keys, foreign-key edges
- Docker Compose (docker-compose*.yml / compose*.yml): services, images, ports, depends_on edges
- Kubernetes YAML (.yaml / .yml with apiVersion/kind): Ingress, Service, Deployment, StatefulSet
- OpenAPI JSON (.json with openapi/swagger): tags/groups and API endpoint clusters
- Mermaid (.mmd or Markdown fenced ```mermaid blocks): subgraphs, nodes, edges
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
        img = info["image"].lower()
        kind = "service"
        if any(k in img or k in sname.lower() for k in ("mysql", "postgres", "mongo", "clickhouse", "db")):
            kind = "database"
        elif any(k in img or k in sname.lower() for k in ("redis", "memcached", "cache")):
            kind = "cache"
        elif any(k in img or k in sname.lower() for k in ("kafka", "rabbit", "nats", "mq", "queue")):
            kind = "queue"
        elif any(k in img or k in sname.lower() for k in ("nginx", "envoy", "traefik", "gateway")):
            kind = "core" if len(info["depends"]) >= 2 else "gateway"
        elif len(info["depends"]) >= 3:
            kind = "core"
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

    def ensure_node(nid: str, raw_label: str = "", shape: str = "service") -> None:
        if nid not in nodes_map:
            nodes_map[nid] = {
                "id": nid,
                "label": raw_label.strip("\"' ") or nid,
                "kind": shape,
                "group": group_stack[-1] if group_stack else None,
                "provenance": source,
            }
        elif raw_label and nodes_map[nid]["label"] == nid:
            nodes_map[nid]["label"] = raw_label.strip("\"' ")
            if shape != "service":
                nodes_map[nid]["kind"] = shape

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
                    kind = "database"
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


def parse_openapi(text: str, source: str) -> dict[str, Any]:
    spec = json.loads(text)
    paths = spec.get("paths", {})
    tag_eps: dict[str, list[str]] = {}
    for path, ops in paths.items():
        if not isinstance(ops, dict):
            continue
        for method, meta in ops.items():
            if method.lower() not in ("get", "post", "put", "patch", "delete"):
                continue
            tags = (meta or {}).get("tags") or ["default"]
            tag_eps.setdefault(tags[0], []).append(f"{method.upper()} {path}")

    nodes = [{"id": "api_gateway", "label": spec.get("info", {}).get("title", "API Gateway"), "kind": "gateway", "role": f"OpenAPI {spec.get('openapi', '')}", "provenance": source}]
    edges = []
    for tag, eps in tag_eps.items():
        tid = re.sub(r"[^a-zA-Z0-9_]", "_", tag.lower())
        nodes.append({"id": tid, "label": tag, "kind": "service", "role": f"{len(eps)} endpoints", "endpoints": eps[:6], "provenance": source})
        edges.append({"from": "api_gateway", "to": tid, "label": f"{len(eps)} routes", "style": "solid"})
    return {"source_type": "openapi", "source": source, "groups": [], "nodes": nodes, "edges": edges, "warnings": []}


def parse_file(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    ext = path.suffix.lower()
    name = path.name.lower()
    if ext == ".sql":
        return parse_sql(text, str(path))
    if ext == ".drawio" or (ext == ".xml" and "mxGraphModel" in text):
        return parse_drawio(text, str(path))
    if ext == ".mmd" or ("```mermaid" in text.lower()):
        return parse_mermaid(text, str(path))
    if "compose" in name and ext in (".yml", ".yaml"):
        return parse_compose(text, str(path))
    if ext == ".json" and ('"openapi"' in text or '"swagger"' in text):
        return parse_openapi(text, str(path))
    # Fallback heuristics
    if "CREATE TABLE" in text.upper():
        return parse_sql(text, str(path))
    if "services:" in text and ext in (".yml", ".yaml"):
        return parse_compose(text, str(path))
    return {"source_type": "unknown", "source": str(path), "groups": [], "nodes": [], "edges": [], "warnings": [f"Unrecognized format for {path}"]}


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract normalized topology.json from SQL/Compose/OpenAPI/Mermaid/Drawio.")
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
        merged: dict[str, Any] = {"source_type": "directory", "source": str(src), "groups": [], "nodes": [], "edges": [], "warnings": []}
        for f in sorted(src.rglob("*")):
            if f.is_file() and f.suffix.lower() in (".sql", ".yml", ".yaml", ".json", ".mmd", ".drawio"):
                if any(part in (".git", "node_modules", ".venv", "dist") for part in f.parts):
                    continue
                sub = parse_file(f)
                if sub["nodes"]:
                    merged["groups"].extend(sub["groups"])
                    merged["nodes"].extend(sub["nodes"])
                    merged["edges"].extend(sub["edges"])
        topo = merged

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
