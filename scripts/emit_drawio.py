#!/usr/bin/env python3
"""Compile normalized topology.json into a clean publication-styled native .drawio XML file.

Used only in Mode 4 (Draw.io Export) when the user explicitly requests an editable .drawio deliverable.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

FONT_STACK = "Inter,PingFang SC,Microsoft YaHei,Arial"

THEMES = {
    "sapphire": {
        "core": ("#F0F6FE", "#1E5AA8", "#0F172A"),
        "service": ("#FFFFFF", "#1E5AA8", "#0F172A"),
        "gateway": ("#FEF7EC", "#C27018", "#0F172A"),
        "database": ("#EFFAF5", "#177A5A", "#0F543D"),
        "cache": ("#FEF7EC", "#C27018", "#874A0B"),
        "queue": ("#F5F2FD", "#5E43B3", "#3E2A7A"),
        "decision": ("#FEF7EC", "#C27018", "#0F172A"),
        "external": ("#F5F7FA", "#52657D", "#1E293B"),
        "group_fill": "#F5F7FA",
        "group_stroke": "#7E8FA6",
        "edge_solid": "#1E5AA8",
        "edge_dashed": "#C27018",
    },
    "journal": {
        "core": ("#F3F8FD", "#1864A8", "#111827"),
        "service": ("#FFFFFF", "#1864A8", "#111827"),
        "gateway": ("#FFF9EE", "#CC7712", "#111827"),
        "database": ("#F2FBF7", "#16825B", "#0E593E"),
        "cache": ("#FFF9EE", "#CC7712", "#8F5008"),
        "queue": ("#F7F3FD", "#6C46B8", "#4A2D82"),
        "decision": ("#FFF9EE", "#CC7712", "#111827"),
        "external": ("#F7F8FA", "#566578", "#1E293B"),
        "group_fill": "#F7F8FA",
        "group_stroke": "#8290A3",
        "edge_solid": "#1864A8",
        "edge_dashed": "#CC7712",
    },
}

SHAPE_BASE = {
    "core": "rounded=1;arcSize=12;whiteSpace=wrap;html=1;strokeWidth=1.8;",
    "service": "rounded=1;arcSize=12;whiteSpace=wrap;html=1;strokeWidth=1.4;",
    "gateway": "rounded=1;arcSize=12;whiteSpace=wrap;html=1;strokeWidth=1.6;",
    "database": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=12;strokeWidth=1.5;",
    "cache": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=12;strokeWidth=1.5;",
    "queue": "rounded=1;arcSize=12;whiteSpace=wrap;html=1;strokeWidth=1.5;",
    "decision": "rhombus;whiteSpace=wrap;html=1;strokeWidth=1.5;",
    "external": "rounded=1;arcSize=12;dashed=1;whiteSpace=wrap;html=1;strokeWidth=1.4;",
}


def compute_layers(nodes: list[dict[str, Any]], edges: list[dict[str, Any]]) -> dict[str, int]:
    ids = [n["id"] for n in nodes]
    id_set = set(ids)
    indeg = {i: 0 for i in ids}
    adj: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        u, v = e.get("from"), e.get("to")
        if u in id_set and v in id_set and u != v:
            adj[u].append(v)
            indeg[v] += 1

    layer = {i: 0 for i in ids}
    q = deque([i for i in ids if indeg[i] == 0])
    visited = set()
    while q:
        u = q.popleft()
        visited.add(u)
        for v in adj[u]:
            layer[v] = max(layer[v], layer[u] + 1)
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)

    # Push sinks like databases/caches to the right if unvisited/cyclic
    max_l = max(layer.values(), default=0)
    for n in nodes:
        if n["id"] not in visited:
            if n.get("kind") in ("database", "cache"):
                layer[n["id"]] = max_l + 1
            elif n.get("kind") in ("gateway", "external"):
                layer[n["id"]] = 0
            else:
                layer[n["id"]] = max(1, max_l)
    return layer


def build_xml(topo: dict[str, Any], title: str, theme: str = "sapphire") -> str:
    pal = THEMES.get(theme.lower(), THEMES["sapphire"])
    nodes = topo.get("nodes", [])
    edges = topo.get("edges", [])
    groups = topo.get("groups", [])

    layers = compute_layers(nodes, edges)
    cols: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for n in nodes:
        cols[layers[n["id"]]].append(n)

    col_keys = sorted(cols.keys())
    col_w = 220
    col_gap = 120
    row_h = 84
    row_gap = 44
    margin_x = 60
    margin_y = 110

    pos: dict[str, tuple[int, int, int, int]] = {}
    max_y = margin_y + 200
    for c_idx, ck in enumerate(col_keys):
        x = margin_x + c_idx * (col_w + col_gap)
        items = cols[ck]
        for r_idx, n in enumerate(items):
            kind = n.get("kind", "service")
            w = 180 if kind in ("database", "cache") else (150 if kind == "decision" else 200)
            h = 88 if kind in ("database", "cache") else (84 if kind == "decision" else 76)
            y = margin_y + r_idx * (row_h + row_gap)
            pos[n["id"]] = (x + (col_w - w) // 2, y, w, h)
            max_y = max(max_y, y + h + 80)

    canvas_w = max(1100, margin_x * 2 + max(1, len(col_keys)) * (col_w + col_gap) - col_gap)
    canvas_h = max(680, max_y)

    cells_xml: list[str] = [
        '<mxCell id="0"/>',
        '<mxCell id="1" parent="0"/>',
    ]

    if title:
        safe_title = html.escape(title)
        cells_xml.append(
            f'<mxCell id="fig_title" value="&lt;b&gt;{safe_title}&lt;/b&gt;" '
            f'style="text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;fontSize=20;fontColor=#141D2B;fontFamily={FONT_STACK};" '
            f'vertex="1" parent="1"><mxGeometry x="{margin_x}" y="28" width="{canvas_w - margin_x * 2}" height="38" as="geometry"/></mxCell>'
        )

    # Emit group containers around member nodes when groups are present
    group_map: dict[str, dict[str, Any]] = {}
    for g in groups:
        members = [pos[n["id"]] for n in nodes if n.get("group") == g["id"] and n["id"] in pos]
        if not members:
            continue
        gx0 = min(b[0] for b in members) - 24
        gy0 = min(b[1] for b in members) - 42
        gx1 = max(b[0] + b[2] for b in members) + 24
        gy1 = max(b[1] + b[3] for b in members) + 24
        group_map[g["id"]] = {"x": gx0, "y": gy0, "w": gx1 - gx0, "h": gy1 - gy0}
        glbl = html.escape(g.get("label", g["id"]))
        cells_xml.append(
            f'<mxCell id="grp_{html.escape(g["id"])}" value="&lt;b&gt;{glbl}&lt;/b&gt;" '
            f'style="rounded=1;arcSize=6;whiteSpace=wrap;html=1;container=1;collapsible=0;verticalAlign=top;align=left;spacingLeft=12;spacingTop=8;fillColor={pal["group_fill"]};strokeColor={pal["group_stroke"]};strokeWidth=1.5;dashed=1;fontSize=13;fontColor=#0F172A;fontFamily={FONT_STACK};" '
            f'vertex="1" parent="1"><mxGeometry x="{gx0}" y="{gy0}" width="{gx1 - gx0}" height="{gy1 - gy0}" as="geometry"/></mxCell>'
        )

    # Emit vertex nodes (nested under group if grouped)
    id_to_cell: dict[str, str] = {}
    for n in nodes:
        nid = n["id"]
        cid = f"node_{nid}"
        id_to_cell[nid] = cid
        x, y, w, h = pos[nid]
        gid = n.get("group")
        parent_id = f"grp_{gid}" if (gid and gid in group_map) else "1"
        if parent_id != "1":
            x -= group_map[gid]["x"]
            y -= group_map[gid]["y"]

        kind = n.get("kind", "service")
        fill, stroke, ink = pal.get(kind, pal["service"])
        base_style = SHAPE_BASE.get(kind, SHAPE_BASE["service"])
        lbl = html.escape(n.get("label", nid))
        role = html.escape(n.get("role", ""))
        val = f"&lt;b&gt;{lbl}&lt;/b&gt;" + (f"&lt;br&gt;&lt;font style=&quot;font-size:11px;color:#334155&quot;&gt;{role}&lt;/font&gt;" if role else "")
        style = f"{base_style}fillColor={fill};strokeColor={stroke};fontColor={ink};fontSize=13;fontFamily={FONT_STACK};"
        cells_xml.append(
            f'<mxCell id="{html.escape(cid)}" value="{val}" style="{style}" vertex="1" parent="{html.escape(parent_id)}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )

    # Precompute port buckets per (node, side) so multi-edge faces distribute evenly without colliding trunks
    valid_edges = [e for e in edges if e.get("from") in pos and e.get("to") in pos]
    exit_buckets: dict[tuple[str, str], list[int]] = defaultdict(list)
    entry_buckets: dict[tuple[str, str], list[int]] = defaultdict(list)
    edge_sides: list[tuple[str, str]] = []
    for idx, e in enumerate(valid_edges):
        u, v = e["from"], e["to"]
        ux, uy, uw, uh = pos[u]
        vx, vy, vw, vh = pos[v]
        ucx, ucy = ux + uw / 2, uy + uh / 2
        vcx, vcy = vx + vw / 2, vy + vh / 2
        if abs(vcx - ucx) >= abs(vcy - ucy):
            es = "R" if vcx >= ucx else "L"
            ns = "L" if vcx >= ucx else "R"
        else:
            es = "B" if vcy >= ucy else "T"
            ns = "T" if vcy >= ucy else "B"
        edge_sides.append((es, ns))
        exit_buckets[(u, es)].append(idx)
        entry_buckets[(v, ns)].append(idx)

    def side_port(side: str, rank: int, count: int) -> tuple[float, float]:
        frac = round((rank + 1) / (count + 1), 3)
        if side == "R":
            return (1.0, frac)
        if side == "L":
            return (0.0, frac)
        if side == "B":
            return (frac, 1.0)
        return (frac, 0.0)

    # Emit edges with distributed non-overlapping ports
    for idx, e in enumerate(valid_edges):
        u, v = e["from"], e["to"]
        es, ns = edge_sides[idx]
        ex_list = exit_buckets[(u, es)]
        en_list = entry_buckets[(v, ns)]
        exit_x, exit_y = side_port(es, ex_list.index(idx), len(ex_list))
        entry_x, entry_y = side_port(ns, en_list.index(idx), len(en_list))

        dashed = "dashed=1;dashPattern=6 4;" if e.get("style") == "dashed" else ""
        stroke = pal["edge_dashed"] if e.get("style") == "dashed" else pal["edge_solid"]
        elbl = html.escape(e.get("label", ""))
        estyle = (
            f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;"
            f"exitX={exit_x};exitY={exit_y};exitDx=0;exitDy=0;entryX={entry_x};entryY={entry_y};entryDx=0;entryDy=0;"
            f"strokeColor={stroke};strokeWidth=1.8;{dashed}endArrow=block;endFill=1;fontSize=11;fontColor=#2A3647;"
            f"labelBackgroundColor=#FFFFFF;fontFamily={FONT_STACK};"
        )
        cells_xml.append(
            f'<mxCell id="edge_{idx + 1}" value="{elbl}" style="{estyle}" edge="1" parent="1" '
            f'source="{html.escape(id_to_cell[u])}" target="{html.escape(id_to_cell[v])}">'
            f'<mxGeometry relative="1" as="geometry"/></mxCell>'
        )

    body = "\n        ".join(cells_xml)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<mxfile host="figure-studio" modified="2026-11-29T00:00:00.000Z" agent="figure-studio" version="1.0">\n'
        '  <diagram id="page-1" name="Architecture">\n'
        f'    <mxGraphModel dx="{canvas_w}" dy="{canvas_h}" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{canvas_w}" pageHeight="{canvas_h}" background="#FFFFFF">\n'
        '      <root>\n'
        f'        {body}\n'
        '      </root>\n'
        '    </mxGraphModel>\n'
        '  </diagram>\n'
        '</mxfile>\n'
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile topology.json to crisp publication-styled .drawio XML.")
    parser.add_argument("input", help="Path to topology.json.")
    parser.add_argument("--out", "-o", required=True, help="Output .drawio path.")
    parser.add_argument("--title", default="", help="Optional diagram title.")
    parser.add_argument("--theme", default="sapphire", choices=["sapphire", "journal"], help="Official palette theme.")
    args = parser.parse_args()

    in_p = Path(args.input)
    if not in_p.exists():
        print(f"ERROR: topology file not found: {in_p}", file=sys.stderr)
        return 1

    topo = json.loads(in_p.read_text(encoding="utf-8"))
    xml_out = build_xml(topo, args.title, theme=args.theme)
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(xml_out, encoding="utf-8")
    print(json.dumps({"ok": True, "output": str(out_p.resolve()), "nodes": len(topo.get("nodes", [])), "edges": len(topo.get("edges", []))}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
