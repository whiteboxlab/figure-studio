#!/usr/bin/env python3
"""End-to-end verification test suite for all 4 Figure Studio modes."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def run_cmd(cmd: list[str], expect_rc: int | None = 0) -> subprocess.CompletedProcess:
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if expect_rc is not None and res.returncode != expect_rc:
        raise AssertionError(
            f"Command failed (rc={res.returncode}, expected={expect_rc}): {' '.join(cmd)}\n"
            f"STDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )
    return res


def test_track1_archetype_and_vector_audit(tmp: Path) -> None:
    # 1. Archetype selector (EN + ZH)
    r = run_cmd([sys.executable, str(SCRIPTS / "select_archetype.py"), "--query", "高并发订单库存扣减 Redis 分布式事务补偿", "--top", "2"])
    data = json.loads(r.stdout)
    assert data["count"] == 2
    assert data["archetypes"][0]["id"] == "eng-two-phase-rfc", f"Unexpected top archetype: {data['archetypes'][0]['id']}"

    # 2. Vector auditor catches bad SVG defects (overflow, serif, electric blue, overlap, line-hit, slant)
    bad_svg = tmp / "bad.svg"
    bad_svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300" width="800" height="300">'
        '<rect x="0" y="0" width="800" height="300" fill="#FFFFFF"/>'
        '<rect x="40" y="40" width="110" height="50" rx="8" fill="#E6EEF7" stroke="#2563EB" stroke-width="2"/>'
        '<text x="95" y="70" text-anchor="middle" font-size="16" fill="#141D2B">Way Too Long Box Text Here</text>'
        '<text x="320" y="80" font-size="16" font-family="Times New Roman, serif" fill="#141D2B">Serif Bad</text>'
        '<text x="335" y="84" font-size="16" fill="#141D2B">Collision Text</text>'
        '<line x1="200" y1="200" x2="600" y2="230" stroke="#355C8A" stroke-width="2"/>'
        '<text x="400" y="218" text-anchor="middle" font-size="14" fill="#141D2B">Sliced Label</text>'
        '</svg>',
        encoding="utf-8",
    )
    bad_res = run_cmd(["node", str(SCRIPTS / "audit_vector.mjs"), str(bad_svg), "--strict"], expect_rc=2)
    bad_json = json.loads(bad_res.stdout)
    err_kinds = {e["kind"] for e in bad_json["errors"]}
    warn_kinds = {w["kind"] for w in bad_json["warnings"]}
    assert "box-overflow" in err_kinds, err_kinds
    assert "serif-font" in err_kinds, err_kinds
    assert "text-overlap" in err_kinds, err_kinds
    assert "connector-hits-text" in err_kinds, err_kinds
    assert "electric-color" in warn_kinds, warn_kinds
    assert "near-axis-slant" in warn_kinds, warn_kinds

    # 3. Clean Oxford SVG passes --strict with 0 errors and renders 2x PNG
    good_svg = tmp / "good.svg"
    good_png = tmp / "good.png"
    good_svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 360" width="800" height="360">'
        '<rect x="0" y="0" width="800" height="360" fill="#FFFFFF"/>'
        '<rect x="40" y="40" width="320" height="280" rx="12" fill="#E6EEF7" stroke="#355C8A" stroke-width="2"/>'
        '<text x="64" y="80" font-size="18" font-weight="700" fill="#141D2B">Core Engine</text>'
        '<rect x="440" y="40" width="320" height="280" rx="12" fill="#E5F1EB" stroke="#2E6B58" stroke-width="2"/>'
        '<text x="464" y="80" font-size="18" font-weight="700" fill="#141D2B">Durable Store</text>'
        '<line x1="360" y1="180" x2="438" y2="180" stroke="#355C8A" stroke-width="2.2"/>'
        '<rect x="372" y="150" width="56" height="22" rx="4" fill="#FFFFFF" stroke="#C7D0DE"/>'
        '<text x="400" y="165" text-anchor="middle" font-size="12" font-weight="600" fill="#223F63">Sync</text>'
        '</svg>',
        encoding="utf-8",
    )
    good_res = run_cmd(["node", str(SCRIPTS / "audit_vector.mjs"), str(good_svg), "--out", str(good_png), "--strict"])
    good_json = json.loads(good_res.stdout)
    assert good_json["ok"] and good_json["stats"]["errorCount"] == 0
    assert good_png.exists() and good_png.stat().st_size > 2000
    print("[PASS] Mode 1: archetype selector + vector DOM auditor (bad catch & clean pass)")


def test_track1_brand_icons(tmp: Path) -> None:
    icons_dir = tmp / "icons"
    r = run_cmd([sys.executable, str(SCRIPTS / "brand_icons.py"), "--out", str(icons_dir), "redis", "mysql", "openai", "lucide/shield"])
    data = json.loads(r.stdout)
    assert data["ok_count"] >= 3, data
    manifest = json.loads((icons_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["icons"]["redis"]["data_uri"].startswith("data:image/svg+xml;base64,")
    print(f"[PASS] Mode 1: brand_icons fetched {data['ok_count']}/{data['total']} genuine SVG marks")


def test_track2_asset_prep_and_raster_audit(tmp: Path) -> None:
    # Synthesize a clean white-backdrop focal subject with an internal white highlight
    raw = tmp / "raw_subject.png"
    im = Image.new("RGB", (600, 600), (255, 255, 255))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([140, 120, 460, 480], radius=36, fill=(53, 92, 138), outline=(20, 29, 43), width=4)
    dr.ellipse([240, 240, 360, 360], fill=(255, 255, 255))  # Interior white highlight must stay opaque!
    im.save(raw)

    out_png = tmp / "clean_asset.png"
    out_json = tmp / "clean_asset.json"
    r = run_cmd([sys.executable, str(SCRIPTS / "prepare_asset.py"), str(raw), "--out", str(out_png), "--json-out", str(out_json)])
    meta = json.loads(r.stdout)
    assert meta["audit"]["transparency_ok"] is True
    with Image.open(out_png) as cleaned:
        rgba = cleaned.convert("RGBA")
        w, h = rgba.size
        assert rgba.getpixel((0, 0))[3] == 0, "Corner backdrop should be transparent"
        assert rgba.getpixel((w // 2, h // 2))[3] == 255, "Interior white highlight must stay opaque"

    # Raster audit check
    big = tmp / "raster_poster.png"
    im.resize((1600, 900)).save(big)
    rr = run_cmd([sys.executable, str(SCRIPTS / "audit_raster.py"), str(big), "--min-width", "1200", "--strict"])
    rj = json.loads(rr.stdout)
    assert rj["ok"] and rj["stats"]["errorCount"] == 0
    print("[PASS] Mode 2: prepare_asset flood-fill cutout (interior highlight preserved) + audit_raster")


def test_track3_plot_kit_and_audit(tmp: Path) -> None:
    plot_script = tmp / "make_plot.py"
    svg_out = tmp / "plot.svg"
    png_out = tmp / "plot.png"
    prov_out = tmp / "provenance.json"
    prov_out.write_text(json.dumps({
        "source": "user-supplied-table",
        "script": str(plot_script),
        "series": [{"name": "Baseline", "n": 3}, {"name": "Ours", "n": 3}],
        "claims": ["Ours achieves lower P99 latency across all concurrency tiers."],
    }), encoding="utf-8")

    plot_script.write_text(
        f"import sys\nsys.path.insert(0, r'{SCRIPTS}')\n"
        "import matplotlib.pyplot as plt\n"
        "from plot_kit import apply_oxford_style, OXFORD, save_publication_figure, add_panel_badge\n"
        "apply_oxford_style()\n"
        "fig, ax = plt.subplots(figsize=(7, 4.2))\n"
        "x = [100, 500, 1000]\n"
        "ax.plot(x, [45, 110, 290], marker='o', linestyle='--', color=OXFORD['slate'], label='Baseline')\n"
        "ax.plot(x, [28, 52, 88], marker='s', color=OXFORD['steel'], label='Ours')\n"
        "ax.set_xlabel('Concurrency (req/s)')\n"
        "ax.set_ylabel('P99 Latency (ms)')\n"
        "add_panel_badge(ax, '(a)', 'Tail Latency Scaling')\n"
        "ax.legend()\n"
        f"save_publication_figure(fig, r'{svg_out}', r'{png_out}', dpi=300)\n",
        encoding="utf-8",
    )
    run_cmd([sys.executable, str(plot_script)])
    ar = run_cmd([sys.executable, str(SCRIPTS / "audit_plot.py"), "--svg", str(svg_out), "--png", str(png_out), "--provenance", str(prov_out), "--strict"])
    aj = json.loads(ar.stdout)
    assert aj["ok"] and aj["stats"]["svgTextNodes"] >= 5 and aj["stats"]["pngWidth"] >= 1500
    print("[PASS] Mode 3: plot_kit publication Matplotlib rendering + audit_plot strict pass")


def test_track4_extract_emit_and_audit_drawio(tmp: Path) -> None:
    sql_file = tmp / "schema.sql"
    sql_file.write_text(
        "CREATE TABLE users (id BIGINT PRIMARY KEY, email VARCHAR(120) UNIQUE);\n"
        "CREATE TABLE orders (id BIGINT PRIMARY KEY, user_id BIGINT, FOREIGN KEY (user_id) REFERENCES users(id));\n",
        encoding="utf-8",
    )
    topo_out = tmp / "topo.json"
    r = run_cmd([sys.executable, str(SCRIPTS / "extract_topology.py"), str(sql_file), "--out", str(topo_out)])
    topo = json.loads(r.stdout)
    assert topo["summary"]["nodeCount"] == 2 and topo["summary"]["edgeCount"] == 1

    # Also test Mermaid extraction -> emit_drawio -> audit_drawio
    mmd = tmp / "legacy.mmd"
    mmd.write_text(
        "flowchart LR\n"
        "  subgraph Edge\n"
        "    GW[API Gateway]\n"
        "  end\n"
        "  GW -->|auth| Core[Order Engine]\n"
        "  Core -->|write| DB[(MySQL Ledger)]\n"
        "  Core -.->|cache| RD[(Redis Cache)]\n",
        encoding="utf-8",
    )
    mmd_topo = tmp / "mmd_topo.json"
    r2 = run_cmd([sys.executable, str(SCRIPTS / "extract_topology.py"), str(mmd), "--out", str(mmd_topo)])
    t2 = json.loads(r2.stdout)
    assert t2["summary"]["nodeCount"] == 4 and t2["summary"]["edgeCount"] == 3 and t2["summary"]["groupCount"] == 1

    drawio_out = tmp / "diagram.drawio"
    run_cmd([sys.executable, str(SCRIPTS / "emit_drawio.py"), str(mmd_topo), "--out", str(drawio_out), "--title", "Order Service Topology"])
    aud = run_cmd([sys.executable, str(SCRIPTS / "audit_drawio.py"), str(drawio_out), "--strict"])
    aj = json.loads(aud.stdout)
    assert aj["ok"] and aj["stats"]["errorCount"] == 0 and aj["stats"]["vertexCount"] == 4
    print("[PASS] Mode 4: extract_topology (SQL + Mermaid) + emit_drawio + audit_drawio strict pass")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="figstudio-test-") as td:
        tmp = Path(td)
        test_track1_archetype_and_vector_audit(tmp)
        test_track1_brand_icons(tmp)
        test_track2_asset_prep_and_raster_audit(tmp)
        test_track3_plot_kit_and_audit(tmp)
        test_track4_extract_emit_and_audit_drawio(tmp)
    print("\nALL 5 SUITE GROUPS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
