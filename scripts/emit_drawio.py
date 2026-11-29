#!/usr/bin/env python3
"""Compile normalized topology.json into a clean group-aware, publication-styled native .drawio XML file.

Used only in Mode 4 (Draw.io Export) when the user explicitly requests an editable .drawio deliverable.
Guarantees zero sibling container overlaps and zero swallowed nodes via super-graph group layering.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

FONT_STACK = "Inter,PingFang SC,Microsoft YaHei,Arial"

# Neutral-first v1.2 palettes (soft borders on routine cards, crisp primary accent on hero core)
THEMES = {
    "sapphire": {
        "core": ("#F0F6FE", "#1E5AA8", "#0F172A"),
        "service": ("#FFFFFF", "#9BBCE3", "#0F172A"),
        "gateway": ("#FFFFFF", "#CBD5E1", "#0F172A"),
        "database": ("#EFFAF5", "#97CCB7", "#0F543D"),
        "cache": ("#FFFFFF", "#E2BA86", "#874A0B"),
        "queue": ("#F6F3FD", "#BDB0E6", "#3E2A7A"),
        "decision": ("#FFFFFF", "#E2BA86", "#0F172A"),
        "external": ("#F8FAFC", "#CBD5E1", "#1E293B"),
        "group_fill": "#F8FAFC",
        "group_stroke": "#CBD5E1",
        "edge_solid": "#1E5AA8",
        "edge_dashed": "#C27018",
    },
    "journal": {
        "core": ("#F3F8FD", "#1864A8", "#111827"),
        "service": ("#FFFFFF", "#9BC0E3", "#111827"),
        "gateway": ("#FFFFFF", "#CBD5E1", "#111827"),
        "database": ("#F2FBF7", "#96CEB8", "#0E593E"),
        "cache": ("#FFFFFF", "#E4BE86", "#8F5008"),
        "queue": ("#F7F4FD", "#C1B1E8", "#4A2D82"),
        "decision": ("#FFFFFF", "#E4BE86", "#111827"),
        "external": ("#F8FAFC", "#CBD5E1", "#1E293B"),
        "group_fill": "#F8FAFC",
        "group_stroke": "#CBD5E1",
        "edge_solid": "#1864A8",
        "edge_dashed": "#CC7712",
    },
}

SHAPE_BASE = {
    "core": "rounded=1;arcSize=12;whiteSpace=wrap;html=1;strokeWidth=1.8;",
    "service": "rounded=1;arcSize=12;whiteSpace=wrap;html=1;strokeWidth=1.4;",
    "gateway": "rounded=1;arcSize=12;whiteSpace=wrap;html=1;strokeWidth=1.4;",
    "database": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=12;strokeWidth=1.4;",
    "cache": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=12;strokeWidth=1.4;",
    "queue": "rounded=1;arcSize=12;whiteSpace=wrap;html=1;strokeWidth=1.4;",
    "decision": "rhombus;whiteSpace=wrap;html=1;strokeWidth=1.4;",
    "external": "rounded=1;arcSize=12;dashed=1;whiteSpace=wrap;html=1;strokeWidth=1.3;",
}


def node_dimensions(node: dict[str, Any]) -> tuple[int, int]:
    kind = node.get("kind", "service")
    if kind in ("database", "cache"):
        return (180, 88)
    if kind == "decision":
        return (156, 84)
    if kind == "core":
        return (216, 86)
    return (200, 76)


def compute_dag_layers(ids: list[str], edges: list[tuple[str, str]], sink_bias: set[str] | None = None) -> dict[str, int]:
    id_set = set(ids)
    indeg = {i: 0 for i in ids}
    adj: dict[str, list[str]] = defaultdict(list)
    seen_pairs: set[tuple[str, str]] = set()
    for u, v in edges:
        if u in id_set and v in id_set and u != v and (u, v) not in seen_pairs:
            seen_pairs.add((u, v))
            adj[u].append(v)
            indeg[v] += 1

    layer = {i: 0 for i in ids}
    q = deque([i for i in ids if indeg[i] == 0])
    visited: set[str] = set()
    while q:
        u = q.popleft()
        visited.add(u)
        for v in adj[u]:
            layer[v] = max(layer[v], layer[u] + 1)
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)

    max_l = max(layer.values(), default=0)
    sink_bias = sink_bias or set()
    for i in ids:
        if i not in visited:
            layer[i] = max_l + 1 if i in sink_bias else max(1, max_l)
    # Compact layer indices to 0..k-1
    used = sorted(set(layer.values()))
    remap = {v: idx for idx, v in enumerate(used)}
    return {k: remap[v] for k, v in layer.items()}


def layout_nodes_and_groups(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    groups: list[dict[str, Any]],
) -> tuple[dict[str, tuple[int, int, int, int]], dict[str, dict[str, Any]], int, int]:
    """Compute guaranteed non-overlapping group containers and balanced node positions."""
    margin_x, margin_y = 60, 108
    valid_group_ids = {g["id"] for g in groups}
    group_members: dict[str, list[dict[str, Any]]] = defaultdict(list)
    unit_of: dict[str, str] = {}
    units: list[tuple[str, bool, list[dict[str, Any]]]] = []  # (unit_id, is_group, members)

    for n in nodes:
        gid = n.get("group")
        if gid and gid in valid_group_ids:
            group_members[gid].append(n)
            unit_of[n["id"]] = f"g:{gid}"

    for g in groups:
        mems = group_members.get(g["id"], [])
        if mems:
            units.append((f"g:{g['id']}", True, mems))

    for n in nodes:
        if n["id"] not in unit_of:
            uid = f"n:{n['id']}"
            unit_of[n["id"]] = uid
            units.append((uid, False, [n]))

    # Step 1: Layout each unit internally (relative to unit top-left 0,0)
    unit_rel_pos: dict[str, dict[str, tuple[int, int, int, int]]] = {}
    unit_size: dict[str, tuple[int, int]] = {}

    for uid, is_grp, mems in units:
        if not is_grp:
            n = mems[0]
            w, h = node_dimensions(n)
            unit_rel_pos[uid] = {n["id"]: (0, 0, w, h)}
            unit_size[uid] = (w, h)
            continue

        mem_ids = [m["id"] for m in mems]
        mem_set = set(mem_ids)
        inner_edges = [(e["from"], e["to"]) for e in edges if e.get("from") in mem_set and e.get("to") in mem_set]
        sink_ids = {m["id"] for m in mems if m.get("kind") in ("database", "cache")}
        inner_layers = compute_dag_layers(mem_ids, inner_edges, sink_bias=sink_ids)

        # Cap internal columns at 2 so groups stay tall/compact instead of stretching 5:1 horizontally
        cols: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for m in mems:
            c = min(1, inner_layers[m["id"]]) if len(mems) <= 6 else min(2, inner_layers[m["id"]])
            cols[c].append(m)

        pad_x, pad_top, pad_bottom = 28, 48, 28
        col_gap, row_gap = 64, 34
        col_keys = sorted(cols.keys())
        cur_x = pad_x
        rel: dict[str, tuple[int, int, int, int]] = {}
        max_right, max_bottom = pad_x, pad_top

        for ck in col_keys:
            items = cols[ck]
            col_w = max(node_dimensions(m)[0] for m in items)
            cur_y = pad_top
            for m in items:
                w, h = node_dimensions(m)
                rel[m["id"]] = (cur_x + (col_w - w) // 2, cur_y, w, h)
                cur_y += h + row_gap
                max_bottom = max(max_bottom, cur_y - row_gap)
            max_right = max(max_right, cur_x + col_w)
            cur_x += col_w + col_gap

        unit_rel_pos[uid] = rel
        unit_size[uid] = (max_right + pad_x, max_bottom + pad_bottom)

    # Step 2: Order units into super-graph layers (guarantees disjoint bounding boxes!)
    unit_ids = [u[0] for u in units]
    super_edges: list[tuple[str, str]] = []
    for e in edges:
        su = unit_of.get(e.get("from", ""))
        sv = unit_of.get(e.get("to", ""))
        if su and sv and su != sv:
            super_edges.append((su, sv))

    sink_units = {
        uid for uid, _, mems in units
        if all(m.get("kind") in ("database", "cache") for m in mems)
    }
    super_layers = compute_dag_layers(unit_ids, super_edges, sink_bias=sink_units)
    super_cols: dict[int, list[tuple[str, bool, list[dict[str, Any]]]]] = defaultdict(list)
    for item in units:
        super_cols[super_layers[item[0]]].append(item)

    # Step 3: Place super-columns left-to-right with explicit non-overlapping gutters
    col_gutter = 96
    row_gutter = 48
    pos: dict[str, tuple[int, int, int, int]] = {}
    group_map: dict[str, dict[str, Any]] = {}

    cur_x = margin_x
    max_x = margin_x + 800
    max_y = margin_y + 420

    for ck in sorted(super_cols.keys()):
        col_units = super_cols[ck]
        col_w = max(unit_size[u[0]][0] for u in col_units)
        cur_y = margin_y
        for uid, is_grp, mems in col_units:
            uw, uh = unit_size[uid]
            ux = cur_x + (col_w - uw) // 2
            uy = cur_y
            if is_grp:
                gid = uid[2:]
                group_map[gid] = {"x": ux, "y": uy, "w": uw, "h": uh}
            for nid, (rx, ry, nw, nh) in unit_rel_pos[uid].items():
                pos[nid] = (ux + rx, uy + ry, nw, nh)
            cur_y += uh + row_gutter
            max_y = max(max_y, uy + uh + 72)
        max_x = max(max_x, cur_x + col_w + margin_x)
        cur_x += col_w + col_gutter

    return pos, group_map, max(1100, max_x), max(680, max_y)


def build_xml(topo: dict[str, Any], title: str, theme: str = "sapphire") -> str:
    pal = THEMES.get(theme.lower(), THEMES["sapphire"])
    nodes = topo.get("nodes", [])
    edges = topo.get("edges", [])
    groups = topo.get("groups", [])

    pos, group_map, canvas_w, canvas_h = layout_nodes_and_groups(nodes, edges, groups)

    cells_xml: list[str] = [
        '<mxCell id="0"/>',
        '<mxCell id="1" parent="0"/>',
    ]

    if title:
        safe_title = html.escape(title)
        cells_xml.append(
            f'<mxCell id="fig_title" value="&lt;b&gt;{safe_title}&lt;/b&gt;" '
            f'style="text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;fontSize=20;fontColor=#0F172A;fontFamily={FONT_STACK};" '
            f'vertex="1" parent="1"><mxGeometry x="60" y="28" width="{canvas_w - 120}" height="38" as="geometry"/></mxCell>'
        )

    # Emit non-overlapping group containers first
    for g in groups:
        gid = g["id"]
        if gid not in group_map:
            continue
        gb = group_map[gid]
        glbl = html.escape(g.get("label", gid))
        cells_xml.append(
            f'<mxCell id="grp_{html.escape(gid)}" value="&lt;b&gt;{glbl}&lt;/b&gt;" '
            f'style="rounded=1;arcSize=6;whiteSpace=wrap;html=1;container=1;collapsible=0;verticalAlign=top;align=left;spacingLeft=12;spacingTop=8;fillColor={pal["group_fill"]};strokeColor={pal["group_stroke"]};strokeWidth=1.4;dashed=1;fontSize=13;fontColor=#0F172A;fontFamily={FONT_STACK};" '
            f'vertex="1" parent="1"><mxGeometry x="{gb["x"]}" y="{gb["y"]}" width="{gb["w"]}" height="{gb["h"]}" as="geometry"/></mxCell>'
        )

    # Emit vertex nodes nested cleanly inside their group containers
    id_to_cell: dict[str, str] = {}
    for n in nodes:
        nid = n["id"]
        if nid not in pos:
            continue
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
        val = f"&lt;b&gt;{lbl}&lt;/b&gt;" + (f"&lt;br&gt;&lt;font style=&quot;font-size:11px;color:#475569&quot;&gt;{role}&lt;/font&gt;" if role else "")
        style = f"{base_style}fillColor={fill};strokeColor={stroke};fontColor={ink};fontSize=13;fontFamily={FONT_STACK};"
        cells_xml.append(
            f'<mxCell id="{html.escape(cid)}" value="{val}" style="{style}" vertex="1" parent="{html.escape(parent_id)}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )

    # Distribute ports evenly per (node, side) so multi-edge faces never collide
    valid_edges = [e for e in edges if e.get("from") in pos and e.get("to") in pos and e["from"] != e["to"]]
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

    # Sort each bucket by target/source opposite-axis coordinate to minimize line crossings
    for (nid, side), idxs in exit_buckets.items():
        if side in ("L", "R"):
            idxs.sort(key=lambda i: pos[valid_edges[i]["to"]][1])
        else:
            idxs.sort(key=lambda i: pos[valid_edges[i]["to"]][0])
    for (nid, side), idxs in entry_buckets.items():
        if side in ("L", "R"):
            idxs.sort(key=lambda i: pos[valid_edges[i]["from"]][1])
        else:
            idxs.sort(key=lambda i: pos[valid_edges[i]["from"]][0])

    def side_port(side: str, rank: int, count: int) -> tuple[float, float]:
        frac = round((rank + 1) / (count + 1), 3)
        if side == "R":
            return (1.0, frac)
        if side == "L":
            return (0.0, frac)
        if side == "B":
            return (frac, 1.0)
        return (frac, 0.0)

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
            f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=14;html=1;"
            f"exitX={exit_x};exitY={exit_y};exitDx=0;exitDy=0;entryX={entry_x};entryY={entry_y};entryDx=0;entryDy=0;"
            f"strokeColor={stroke};strokeWidth=1.6;{dashed}endArrow=block;endFill=1;fontSize=11;fontColor=#334155;"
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
        '<mxfile host="figure-studio" modified="2026-11-29T00:00:00.000Z" agent="figure-studio" version="1.2">\n'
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
    parser = argparse.ArgumentParser(description="Compile topology.json to group-aware publication-styled .drawio XML.")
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
