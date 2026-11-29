#!/usr/bin/env python3
"""Deterministic quality gate for Mode 2 Full Concept raster figures."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageStat


def audit_image(path: Path, min_width: int) -> dict:
    errors: list[dict] = []
    warnings: list[dict] = []

    with Image.open(path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        aspect = round(w / max(1, h), 3)

        if w < min_width:
            errors.append({"kind": "low-res", "detail": f"Width {w}px is below minimum {min_width}px."})

        # Check mean luminance & contrast
        gray = rgb.convert("L")
        stat = ImageStat.Stat(gray)
        mean_l = round(stat.mean[0], 1)
        std_l = round(stat.stddev[0], 1)
        if std_l < 12.0:
            errors.append({"kind": "flat-image", "detail": f"Image appears nearly blank or flat (stddev={std_l})."})
        if mean_l < 95.0:
            warnings.append({"kind": "dark-canvas", "detail": f"Overall luminance is dark (mean={mean_l}); verify white/light paper canvas preference."})

        # Check edge clipping: share of dark/high-contrast pixels touching the outer 4px rim
        px = gray.load()
        rim_vals = []
        for x in range(0, w, max(1, w // 200)):
            for d in range(4):
                rim_vals.append(px[x, d])
                rim_vals.append(px[x, h - 1 - d])
        for y in range(0, h, max(1, h // 200)):
            for d in range(4):
                rim_vals.append(px[d, y])
                rim_vals.append(px[w - 1 - d, y])
        non_white_rim_pct = round(sum(1 for v in rim_vals if v < 220) / max(1, len(rim_vals)) * 100.0, 1)
        if non_white_rim_pct > 25.0:
            warnings.append({
                "kind": "edge-bleed",
                "detail": f"{non_white_rim_pct}% of outer 4px rim pixels are non-white; check for cropped borders or unwanted frame boxes.",
            })

    return {
        "ok": len(errors) == 0,
        "input": str(path.resolve()),
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "width": w,
            "height": h,
            "aspect": aspect,
            "meanLuminance": mean_l,
            "stdLuminance": std_l,
            "nonWhiteRimPct": non_white_rim_pct,
            "errorCount": len(errors),
            "warningCount": len(warnings),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit conceptual raster figure resolution and margins.")
    parser.add_argument("input", help="Path to raster image.")
    parser.add_argument("--min-width", type=int, default=1200)
    parser.add_argument("--json-out", default="")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    p = Path(args.input)
    if not p.exists():
        print(f"ERROR: image not found: {p}", file=sys.stderr)
        return 1

    report = audit_image(p, args.min_width)
    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(encoded, encoding="utf-8")
    print(encoded)
    return 2 if (args.strict and not report["ok"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
