#!/usr/bin/env python3
"""Structural, geometry, container-overlap, node-occlusion, and typography auditor + blocking PNG exporter for Mode 4 .drawio files."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SERIF_RE = re.compile(r"\b(times|georgia|cambria|garamond|simsun|songti|serif)\b", re.I)


def strip_html(text: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", txt).strip()


def find_drawio_exe() -> str | None:
    env_bin = os.environ.get("DRAWIO_BIN")
    if env_bin and Path(env_bin).exists():
        return env_bin
    candidates = [
        r"C:\Program Files\draw.io\draw.io.exe",
        r"C:\Program Files (x86)\draw.io\draw.io.exe",
        str(Path.home() / r"AppData\Local\Programs\draw.io\draw.io.exe"),
        "/Applications/draw.io.app/Contents/MacOS/draw.io",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    for cmd in ("drawio", "draw.io"):
        found = shutil.which(cmd)
        if found:
            return found
    return None


def _overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> tuple[float, float]:
    ix = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    iy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return ix, iy


def audit_drawio(path: Path) -> dict:
    errors: list[dict] = []
    warnings: list[dict] = []

    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except Exception as exc:
        return {"ok": False, "errors": [{"kind": "parse", "detail": str(exc)}], "warnings": [], "stats": {}}

    cells = root.findall(".//mxCell")
    seen_ids: set[str] = set()
    vertices: dict[str, dict] = {}
    edges: list[dict] = []

    for c in cells:
        cid = c.attrib.get("id", "")
        if not cid:
            errors.append({"kind": "missing-id", "detail": "Found mxCell without id attribute."})
            continue
        if cid in seen_ids:
            errors.append({"kind": "duplicate-id", "detail": f"Duplicate mxCell id='{cid}'."})
        seen_ids.add(cid)
        if cid in ("0", "1"):
            continue

        style = c.attrib.get("style", "")
        val = strip_html(c.attrib.get("value", ""))
        if SERIF_RE.search(re.sub(r"sans-serif", "", style, flags=re.I)):
            errors.append({"kind": "serif-font", "detail": f"Cell '{cid}' uses forbidden serif font in style."})

        geom = c.find("mxGeometry")
        if c.attrib.get("edge") == "1":
            if geom is None or geom.attrib.get("relative") != "1":
                errors.append({"kind": "edge-geometry", "detail": f"Edge '{cid}' missing <mxGeometry relative='1' as='geometry'/>."})
            edges.append({
                "id": cid,
                "source": c.attrib.get("source"),
                "target": c.attrib.get("target"),
                "label": val,
                "style": style,
            })
        elif c.attrib.get("vertex") == "1" and geom is not None:
            x = float(geom.attrib.get("x", 0))
            y = float(geom.attrib.get("y", 0))
            w = float(geom.attrib.get("width", 0))
            h = float(geom.attrib.get("height", 0))
            is_text = style.startswith("text;")
            is_container = "container=1" in style or "swimlane" in style
            vertices[cid] = {
                "id": cid,
                "parent": c.attrib.get("parent", "1"),
                "x": x,
                "y": y,
                "w": w,
                "h": h,
                "label": val,
                "is_text": is_text,
                "is_container": is_container,
            }
            if not is_text and not is_container:
                if w > 0 and h > 0 and (w / h) > 4.5:
                    warnings.append({"kind": "flat-brick", "detail": f"Node '{cid}' ({val[:24]}) has flat aspect ratio {w/h:.1f}:1 (>4.5)."})
                if len(val) > 95:
                    warnings.append({"kind": "prose-bloat", "detail": f"Node '{cid}' label has {len(val)} chars (>95); keep labels concise."})

    # Compute absolute coordinates & parent ancestry for all vertices
    def abs_box(vid: str) -> tuple[float, float, float, float]:
        v = vertices[vid]
        ax, ay = v["x"], v["y"]
        p = v["parent"]
        guard = 0
        while p in vertices and guard < 10:
            ax += vertices[p]["x"]
            ay += vertices[p]["y"]
            p = vertices[p]["parent"]
            guard += 1
        return (ax, ay, v["w"], v["h"])

    def ancestors(vid: str) -> set[str]:
        res: set[str] = set()
        p = vertices[vid]["parent"]
        guard = 0
        while p in vertices and guard < 10:
            res.add(p)
            p = vertices[p]["parent"]
            guard += 1
        return res

    all_abs = {vid: abs_box(vid) for vid in vertices}
    leaf_ids = [vid for vid, v in vertices.items() if not v["is_container"] and not v["is_text"]]
    container_ids = [vid for vid, v in vertices.items() if v["is_container"]]

    # 1. Leaf-to-leaf overlap check
    for i in range(len(leaf_ids)):
        for j in range(i + 1, len(leaf_ids)):
            ix, iy = _overlap(all_abs[leaf_ids[i]], all_abs[leaf_ids[j]])
            if ix > 2 and iy > 2:
                errors.append({
                    "kind": "node-overlap",
                    "detail": f"Nodes '{leaf_ids[i]}' and '{leaf_ids[j]}' overlap by {round(ix)}x{round(iy)}px.",
                })

    # 2. Non-nested container-to-container overlap check
    for i in range(len(container_ids)):
        for j in range(i + 1, len(container_ids)):
            ci, cj = container_ids[i], container_ids[j]
            if ci in ancestors(cj) or cj in ancestors(ci):
                continue
            ix, iy = _overlap(all_abs[ci], all_abs[cj])
            if ix > 4 and iy > 4:
                errors.append({
                    "kind": "container-overlap",
                    "detail": f"Containers '{ci}' and '{cj}' overlap by {round(ix)}x{round(iy)}px (risk of occluding child nodes).",
                })

    # 3. Non-ancestor container occluding a leaf node
    for lid in leaf_ids:
        l_anc = ancestors(lid)
        for cid in container_ids:
            if cid in l_anc:
                continue
            ix, iy = _overlap(all_abs[lid], all_abs[cid])
            if ix > 4 and iy > 4:
                errors.append({
                    "kind": "container-occludes-node",
                    "detail": f"Container '{cid}' intersects non-member node '{lid}' by {round(ix)}x{round(iy)}px.",
                })

    # 4. Edge endpoint validity & colliding shared ports
    port_usage: dict[tuple[str, str, str, str], list[str]] = {}
    for e in edges:
        if e["source"] and e["source"] not in seen_ids:
            errors.append({"kind": "dangling-edge", "detail": f"Edge '{e['id']}' source '{e['source']}' does not exist."})
        if e["target"] and e["target"] not in seen_ids:
            errors.append({"kind": "dangling-edge", "detail": f"Edge '{e['id']}' target '{e['target']}' does not exist."})
        st = e.get("style", "")
        ex = re.search(r"exitX=([^;]+).*?exitY=([^;]+)", st)
        en = re.search(r"entryX=([^;]+).*?entryY=([^;]+)", st)
        if e["source"] and ex:
            port_usage.setdefault((e["source"], "exit", ex.group(1), ex.group(2)), []).append(e["id"])
        if e["target"] and en:
            port_usage.setdefault((e["target"], "entry", en.group(1), en.group(2)), []).append(e["id"])
    for (nid, ptype, px, py), eids in port_usage.items():
        if len(eids) > 1:
            warnings.append({
                "kind": "shared-port",
                "detail": f"Node '{nid}' shares {ptype} port ({px},{py}) across edges {eids}; distribute ports evenly to avoid trunk overlap.",
            })

    stats = {
        "vertexCount": len(leaf_ids),
        "containerCount": len(container_ids),
        "edgeCount": len(edges),
        "errorCount": len(errors),
        "warningCount": len(warnings),
    }
    return {"ok": len(errors) == 0, "input": str(path.resolve()), "errors": errors, "warnings": warnings, "stats": stats}


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit .drawio XML (including container overlap & occlusion) and optionally export PNG.")
    parser.add_argument("input", help="Path to .drawio file.")
    parser.add_argument("--json-out", default="", help="Optional JSON audit report path.")
    parser.add_argument("--render-png", default="", help="Optional path to render draft PNG via local draw.io binary.")
    parser.add_argument("--width", type=int, default=2000, help="Export PNG width (default 2000).")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    in_p = Path(args.input)
    if not in_p.exists():
        print(f"ERROR: .drawio file not found: {in_p}", file=sys.stderr)
        return 1

    report = audit_drawio(in_p)

    if args.render_png:
        exe = find_drawio_exe()
        out_png = Path(args.render_png)
        out_png.parent.mkdir(parents=True, exist_ok=True)
        if not exe:
            report["renderError"] = "draw.io executable not found; set DRAWIO_BIN or install draw.io desktop."
        else:
            cmd = [exe, "-x", "-f", "png", "--width", str(args.width), "-o", str(out_png), str(in_p)]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res.returncode == 0 and out_png.exists() and out_png.stat().st_size > 1024:
                report["outputPng"] = str(out_png.resolve())
            else:
                report["renderError"] = f"draw.io export failed (rc={res.returncode}): {(res.stderr or res.stdout)[:300]}"

    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_out:
        out_j = Path(args.json_out)
        out_j.parent.mkdir(parents=True, exist_ok=True)
        out_j.write_text(encoded, encoding="utf-8")
    print(encoded)
    return 2 if (args.strict and not report["ok"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
