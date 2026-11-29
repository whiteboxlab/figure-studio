#!/usr/bin/env python3
"""Audit Mode 3 publication statistical plots: provenance, DPI, editable SVG, sans-serif, and glyph integrity."""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageStat

SERIF_RE = re.compile(
    r"\b(times|georgia|cambria|garamond|palatino|simsun|songti|mingliu|computer modern|cmr\d+|cmmi\d+|serif)\b",
    re.I,
)


def run_audit(svg_path: Path, png_path: Path, prov_path: Path) -> dict:
    errors: list[dict] = []
    warnings: list[dict] = []
    stats: dict = {}

    # 1. Provenance manifest check
    if not prov_path.exists():
        errors.append({"kind": "missing-provenance", "detail": f"Missing data provenance manifest: {prov_path}"})
    else:
        try:
            prov = json.loads(prov_path.read_text(encoding="utf-8"))
            for key in ("source", "script", "series", "claims"):
                if not prov.get(key):
                    errors.append({"kind": "incomplete-provenance", "detail": f"provenance.json missing non-empty '{key}'."})
            stats["provenanceSeriesCount"] = len(prov.get("series", [])) if isinstance(prov.get("series"), list) else 0
            stats["provenanceClaimsCount"] = len(prov.get("claims", [])) if isinstance(prov.get("claims"), list) else 0
        except Exception as exc:
            errors.append({"kind": "invalid-provenance", "detail": f"Failed to parse provenance.json: {exc}"})

    # 2. PNG resolution, contrast & margin check
    if not png_path.exists():
        errors.append({"kind": "missing-png", "detail": f"PNG output not found: {png_path}"})
    else:
        with Image.open(png_path) as im:
            dpi_info = im.info.get("dpi")
            dpi_val = round(dpi_info[0], 1) if isinstance(dpi_info, tuple) and dpi_info else 0
            rgb = im.convert("RGB")
            w, h = rgb.size
            stats["pngWidth"] = w
            stats["pngHeight"] = h
            stats["pngDpi"] = dpi_val
            if w < 1500 and dpi_val < 295:
                errors.append({"kind": "low-dpi", "detail": f"PNG resolution too low ({w}x{h}, dpi={dpi_val}); require >=300 DPI or >=1500px width."})
            gray = rgb.convert("L")
            mean_l = round(ImageStat.Stat(gray).mean[0], 1)
            stats["meanLuminance"] = mean_l
            if mean_l < 150:
                warnings.append({"kind": "dark-bg", "detail": f"Plot luminance is unusually dark (mean={mean_l}); verify pure white background."})

    # 3. SVG XML validity, editable <text>, sans-serif & missing-glyph checks
    if not svg_path.exists():
        errors.append({"kind": "missing-svg", "detail": f"SVG output not found: {svg_path}"})
    else:
        raw = svg_path.read_text(encoding="utf-8", errors="replace")
        try:
            root = ET.fromstring(raw)
            text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
            stats["svgTextNodes"] = len(text_nodes)
            if len(text_nodes) < 3:
                errors.append({"kind": "outlined-text", "detail": f"SVG contains only {len(text_nodes)} <text> nodes; set rcParams['svg.fonttype'] = 'none' so labels stay editable."})
            # Check serif declarations ONLY inside font-family style/attributes
            ff_matches = re.findall(r'font-family\s*[:=]\s*["\']?([^;"\']+)', raw, flags=re.I)
            ff_blob = " ".join(re.sub(r"sans-serif", "", m, flags=re.I) for m in ff_matches)
            serif_hits = sorted(set(SERIF_RE.findall(ff_blob)))
            if serif_hits:
                errors.append({"kind": "serif-font", "detail": f"Forbidden serif font reference found in SVG font-family: {serif_hits}"})
            # Check replacement / tofu glyph characters inside visible text
            bad_glyphs = ["".join(el.itertext()).strip()[:40] for el in text_nodes if "\ufffd" in "".join(el.itertext()) or "\u25a1" in "".join(el.itertext())]
            if bad_glyphs:
                errors.append({"kind": "missing-glyph", "detail": f"Missing-glyph tofu/replacement character detected in SVG text: {bad_glyphs[:3]}"})
        except Exception as exc:
            errors.append({"kind": "invalid-svg", "detail": f"SVG XML parse failed: {exc}"})

    stats["errorCount"] = len(errors)
    stats["warningCount"] = len(warnings)
    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings, "stats": stats}


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Mode 3 statistical plot deliverables.")
    parser.add_argument("--svg", required=True)
    parser.add_argument("--png", required=True)
    parser.add_argument("--provenance", required=True)
    parser.add_argument("--json-out", default="")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    report = run_audit(Path(args.svg), Path(args.png), Path(args.provenance))
    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(encoded, encoding="utf-8")
    print(encoded)
    return 2 if (args.strict and not report["ok"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
