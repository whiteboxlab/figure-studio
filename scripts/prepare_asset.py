#!/usr/bin/env python3
"""Prepare an AI-generated isolated focal visual asset for Mode 2 Hybrid Composite SVG embedding.

Uses border-connected flood-fill background matting (preserving white highlights
inside the subject), applies soft anti-aliased edge feathering, tight-crops to
the subject bounding box, resizes neatly, and outputs transparent PNG + embed metadata.
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
from collections import deque
from pathlib import Path

from PIL import Image


def is_bg_color(r: int, g: int, b: int, bg_rgb: tuple[int, int, int], tol: int) -> bool:
    return (
        abs(r - bg_rgb[0]) <= tol
        and abs(g - bg_rgb[1]) <= tol
        and abs(b - bg_rgb[2]) <= tol
    )


def estimate_border_bg(im: Image.Image) -> tuple[int, int, int]:
    w, h = im.size
    px = im.load()
    samples = []
    step_x = max(1, w // 40)
    step_y = max(1, h // 40)
    for x in range(0, w, step_x):
        samples.append(px[x, 0][:3])
        samples.append(px[x, h - 1][:3])
    for y in range(0, h, step_y):
        samples.append(px[0, y][:3])
        samples.append(px[w - 1, y][:3])
    rs = sorted(p[0] for p in samples)
    gs = sorted(p[1] for p in samples)
    bs = sorted(p[2] for p in samples)
    mid = len(samples) // 2
    return (rs[mid], gs[mid], bs[mid])


def flood_remove_backdrop(im: Image.Image, tol: int = 24, soft_band: int = 18) -> tuple[Image.Image, dict]:
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    bg = estimate_border_bg(rgba)

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q: deque[tuple[int, int]] = deque()

    def try_seed(x: int, y: int) -> None:
        idx = y * w + x
        if visited[idx]:
            return
        r, g, b, a = px[x, y]
        if a < 10 or is_bg_color(r, g, b, bg, tol):
            visited[idx] = 1
            bg_mask[idx] = 1
            q.append((x, y))

    for x in range(w):
        try_seed(x, 0)
        try_seed(x, h - 1)
    for y in range(h):
        try_seed(0, y)
        try_seed(w - 1, y)

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if visited[nidx]:
                    continue
                r, g, b, a = px[nx, ny]
                if a < 10 or is_bg_color(r, g, b, bg, tol):
                    visited[nidx] = 1
                    bg_mask[nidx] = 1
                    q.append((nx, ny))

    # Clear confirmed exterior background and gently feather 1px border transition
    cleared = 0
    for y in range(h):
        row_off = y * w
        for x in range(w):
            idx = row_off + x
            if bg_mask[idx]:
                px[x, y] = (0, 0, 0, 0)
                cleared += 1
            else:
                # Check if touching removed backdrop for anti-aliased edge softening
                touching = (
                    (x > 0 and bg_mask[idx - 1])
                    or (x + 1 < w and bg_mask[idx + 1])
                    or (y > 0 and bg_mask[idx - w])
                    or (y + 1 < h and bg_mask[idx + w])
                )
                if touching:
                    r, g, b, a = px[x, y]
                    dist = max(abs(r - bg[0]), abs(g - bg[1]), abs(b - bg[2]))
                    if dist < tol + soft_band:
                        alpha_ratio = max(0.0, min(1.0, (dist - tol * 0.5) / max(1, soft_band + tol * 0.5)))
                        px[x, y] = (r, g, b, int(a * alpha_ratio))

    bbox = rgba.getbbox()
    if bbox:
        pad = 6
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(w, bbox[2] + pad)
        y1 = min(h, bbox[3] + pad)
        cropped = rgba.crop((x0, y0, x1, y1))
    else:
        cropped = rgba

    # Count remaining opaque pixels and semi-bright rim pixels for edge halo scoring
    cw, ch = cropped.size
    cpx = cropped.load()
    opaque = 0
    semi_halo = 0
    for yy in range(ch):
        for xx in range(cw):
            r, g, b, a = cpx[xx, yy]
            if a > 20:
                opaque += 1
                if 20 < a < 210 and min(r, g, b) > 225:
                    semi_halo += 1
    fill_pct = round(opaque / max(1, cw * ch) * 100.0, 1)
    edge_halo_pct = round(semi_halo / max(1, opaque) * 100.0, 2)

    stats = {
        "estimated_bg_rgb": list(bg),
        "orig_size": [w, h],
        "cropped_size": [cw, ch],
        "backdrop_cleared_pct": round(cleared / max(1, w * h) * 100.0, 1),
        "subject_fill_pct": fill_pct,
        "edge_halo_score": "clean" if edge_halo_pct < 3.0 else ("mild" if edge_halo_pct < 8.0 else "check"),
        "edge_halo_pct": edge_halo_pct,
        "transparency_ok": cleared > 0 and fill_pct >= 12.0,
    }
    return cropped, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Remove flat light backdrop & tight-crop focal asset for SVG embedding.")
    parser.add_argument("input", help="Path to raw generated PNG/JPG image.")
    parser.add_argument("--out", "-o", required=True, help="Output transparent PNG path.")
    parser.add_argument("--json-out", default="", help="Optional JSON metadata path (includes base64 data URI).")
    parser.add_argument("--inject", default="", help="Optional SVG file to inject data_uri into.")
    parser.add_argument("--placeholder", default="{{ASSET_DATA_URI}}", help="Placeholder string to replace when --inject is set.")
    parser.add_argument("--tol", type=int, default=20, help="RGB tolerance around estimated border backdrop (use 10-16 for bright white-bodied 3D renders).")
    parser.add_argument("--max-dim", type=int, default=900, help="Resize longest side down to max-dim for lean SVG.")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: input asset not found: {in_path}", file=sys.stderr)
        return 1

    with Image.open(in_path) as im:
        cleaned, stats = flood_remove_backdrop(im, tol=args.tol)

    if max(cleaned.size) > args.max_dim:
        cleaned.thumbnail((args.max_dim, args.max_dim), Image.Resampling.LANCZOS)
        stats["final_size"] = list(cleaned.size)
    else:
        stats["final_size"] = list(cleaned.size)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.save(out_path, format="PNG", optimize=True)

    b64 = base64.b64encode(out_path.read_bytes()).decode("ascii")
    full_meta = {
        "input": str(in_path.resolve()),
        "output": str(out_path.resolve()),
        "aspect_ratio": round(cleaned.size[0] / max(1, cleaned.size[1]), 4),
        "bytes": out_path.stat().st_size,
        "audit": stats,
        "data_uri": f"data:image/png;base64,{b64}",
    }
    if args.json_out:
        jp = Path(args.json_out)
        jp.parent.mkdir(parents=True, exist_ok=True)
        jp.write_text(json.dumps(full_meta, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.inject:
        svg_p = Path(args.inject)
        if svg_p.exists():
            svg_txt = svg_p.read_text(encoding="utf-8")
            if args.placeholder in svg_txt:
                svg_p.write_text(svg_txt.replace(args.placeholder, full_meta["data_uri"]), encoding="utf-8")
                full_meta["injected_into"] = str(svg_p.resolve())

    # Print without huge base64 blob
    console_meta = {k: v for k, v in full_meta.items() if k != "data_uri"}
    console_meta["json_out"] = str(Path(args.json_out).resolve()) if args.json_out else None
    print(json.dumps(console_meta, ensure_ascii=False, indent=2))
    return 0 if stats["transparency_ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
