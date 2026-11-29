#!/usr/bin/env python3
"""End-to-end verification test suite for all 4 Figure Studio v1.2 modes and strict regression gates."""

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


def test_mode1_archetype_and_vector_audit(tmp: Path) -> None:
    # 1. Archetype selector (EN + ZH + audience alias + new multi-region DR archetype)
    r = run_cmd([sys.executable, str(SCRIPTS / "select_archetype.py"), "--query", "高并发订单库存扣减 Redis 分布式事务补偿", "--domain", "engineering-rfc", "--top", "2"])
    data = json.loads(r.stdout)
    assert data["count"] == 2 and data["domain"] == "engineering"
    assert data["archetypes"][0]["id"] == "eng-two-phase-rfc", f"Unexpected top archetype: {data['archetypes'][0]['id']}"

    r_dr = run_cmd([sys.executable, str(SCRIPTS / "select_archetype.py"), "--query", "两地三中心同城双活异地灾备 Raft RPO=0 切流状态机", "--domain", "engineering-rfc", "--top", "2"])
    dr_data = json.loads(r_dr.stdout)
    assert dr_data["archetypes"][0]["id"] == "eng-multi-region-dr", f"Unexpected DR archetype: {dr_data['archetypes'][0]['id']}"

    r_ag = run_cmd([sys.executable, str(SCRIPTS / "select_archetype.py"), "--query", "AI Agent workflow react planner tool-calling reflection sandbox hitl memory loop", "--domain", "auto", "--top", "2"])
    assert json.loads(r_ag.stdout)["archetypes"][0]["id"] == "agent-cognitive-loop"

    r_kf = run_cmd([sys.executable, str(SCRIPTS / "select_archetype.py"), "--query", "Kafka broker partition ISR replication KRaft consensus cluster consumer-group", "--domain", "auto", "--top", "2"])
    assert json.loads(r_kf.stdout)["archetypes"][0]["id"] == "eng-cluster-control-data"

    # 2. Vector auditor catches strict XML comment bug (--), negative padding overflow, jarring red/amber bricks, rainbow outer zones, meta leak, ASCII ->, verbose copy, serif, overlap, line-hit, slant
    bad_svg = tmp / "bad.svg"
    bad_svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 420" width="1100" height="420">'
        '<!-- broken comment with -- double hyphen -->'
        '<rect x="0" y="0" width="1100" height="420" fill="#FFFFFF"/>'
        '<text x="40" y="34" font-size="14" fill="#334155">Crisp Sapphire pipeline -> stage2 with an excessively verbose subtitle explaining every single step in full prose</text>'
        '<rect x="20" y="50" width="205" height="150" rx="8" fill="#F0F6FE" stroke="#1E5AA8" stroke-width="2"/>'
        '<rect x="235" y="50" width="205" height="150" rx="8" fill="#EFFAF5" stroke="#177A5A" stroke-width="2"/>'
        '<rect x="450" y="50" width="205" height="150" rx="8" fill="#FBE7C6" stroke="#C27018" stroke-width="2"/>'
        '<rect x="665" y="50" width="205" height="150" rx="8" fill="#F5F2FD" stroke="#5E43B3" stroke-width="2"/>'
        '<rect x="880" y="50" width="205" height="150" rx="8" fill="#FEF2F2" stroke="#C2383B" stroke-width="2"/>'
        '<rect x="895" y="110" width="150" height="22" rx="4" fill="#C2383B"/>'
        '<rect x="465" y="110" width="150" height="22" rx="4" fill="#C27018"/>'
        '<text x="40" y="290" font-size="12" fill="#475569">这是一条非常冗长的描述性灰字废话用来测试长句拦截器是否能够准确捕获框内小作文</text>'
        '<rect x="40" y="220" width="110" height="46" rx="8" fill="#FFFFFF" stroke="#2563EB" stroke-width="2"/>'
        '<text x="95" y="248" text-anchor="middle" font-size="16" fill="#0F172A">Way Too Long Box Text Here</text>'
        '<text x="320" y="250" font-size="16" font-family="Times New Roman, serif" fill="#0F172A">Serif Bad</text>'
        '<text x="335" y="254" font-size="16" fill="#0F172A">Collision Text</text>'
        '<line x1="200" y1="350" x2="600" y2="380" stroke="#1E5AA8" stroke-width="2"/>'
        '<text x="400" y="368" text-anchor="middle" font-size="14" fill="#0F172A">Sliced Label</text>'
        '</svg>',
        encoding="utf-8",
    )
    bad_res = run_cmd(["node", str(SCRIPTS / "audit_vector.mjs"), str(bad_svg), "--strict"], expect_rc=2)
    bad_json = json.loads(bad_res.stdout)
    err_kinds = {e["kind"] for e in bad_json["errors"]}
    warn_kinds = {w["kind"] for w in bad_json["warnings"]}
    for expected_err in ("xml-syntax", "box-overflow", "serif-font", "text-overlap", "connector-hits-text"):
        assert expected_err in err_kinds, f"Missing error {expected_err}: {err_kinds}"
    for expected_warn in ("electric-color", "near-axis-slant", "jarring-red-brick", "jarring-amber-brick", "palette-overload", "jarring-panel-fill", "meta-label-leak", "ascii-arrow", "verbose-subtitle", "long-body-text"):
        assert expected_warn in warn_kinds, f"Missing warning {expected_warn}: {warn_kinds}"

    # 3. Grounded 3-step SVG (with earned Sapphire/Emerald focal anchors, micro-visual solid bars, silhouette & SI unit dot) passes --strict with 0 errors / 0 warnings
    good_svg = tmp / "good.svg"
    good_png = tmp / "good.png"
    good_svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 380" width="840" height="380">'
        '<rect x="0" y="0" width="840" height="380" fill="#FFFFFF"/>'
        '<rect x="36" y="36" width="350" height="308" rx="12" fill="#F0F6FE" stroke="#1E5AA8" stroke-width="1.8"/>'
        '<rect x="54" y="54" width="120" height="24" rx="5" fill="#1E5AA8"/>'
        '<text x="114" y="70" text-anchor="middle" font-size="12" font-weight="700" fill="#FFFFFF">Core Engine</text>'
        '<rect data-role="silhouette" x="66" y="102" width="290" height="120" rx="8" fill="#D8E8FC" stroke="#7A96B8" stroke-width="1"/>'
        '<rect x="60" y="108" width="290" height="120" rx="8" fill="#FFFFFF" stroke="#1E5AA8" stroke-width="1.5"/>'
        '<text x="80" y="140" font-size="14" font-weight="700" fill="#0F172A">Matcher (34 Ω·cm²)</text>'
        '<g data-role="micro-visual">'
        '<line x1="80" y1="190" x2="220" y2="205" stroke="#1E5AA8" stroke-width="1.4"/>'
        '<rect x="240" y="176" width="80" height="22" rx="4" fill="#177A5A"/>'
        '</g>'
        '<rect x="460" y="36" width="344" height="308" rx="12" fill="#EFFAF5" stroke="#177A5A" stroke-width="1.6"/>'
        '<text x="484" y="72" font-size="17" font-weight="700" fill="#0F172A">Durable Store</text>'
        '<line x1="386" y1="190" x2="458" y2="190" stroke="#1E5AA8" stroke-width="2"/>'
        '<rect x="394" y="158" width="56" height="22" rx="4" fill="#FFFFFF" stroke="#52657D"/>'
        '<text x="422" y="173" text-anchor="middle" font-size="12" font-weight="600" fill="#153E75">Sync</text>'
        '</svg>',
        encoding="utf-8",
    )
    good_res = run_cmd(["node", str(SCRIPTS / "audit_vector.mjs"), str(good_svg), "--out", str(good_png), "--strict"])
    good_json = json.loads(good_res.stdout)
    assert good_json["ok"] and good_json["stats"]["errorCount"] == 0 and good_json["stats"]["warningCount"] == 0, good_json
    assert good_png.exists() and good_png.stat().st_size > 2000
    print("[PASS] Mode 1: archetype selector (aliases + DR) + strict XML & visual-restraint DOM auditor")


def test_mode1_brand_icons(tmp: Path) -> None:
    # Unit-test viewBox normalization helper directly
    sys.path.insert(0, str(SCRIPTS))
    import brand_icons
    patched = brand_icons.normalize_svg_viewbox('<svg xmlns="http://www.w3.org/2000/svg" width="200px" height="200px"><circle r="50"/></svg>')
    assert 'viewBox="0 0 200 200"' in patched, patched

    # Live fetch modern data stack + non-destructive manifest merge + --no-global-cache
    icons_dir = tmp / "icons"
    r1 = run_cmd([sys.executable, str(SCRIPTS / "brand_icons.py"), "--out", str(icons_dir), "--no-global-cache", "redis", "flink", "iceberg", "minio"])
    d1 = json.loads(r1.stdout)
    assert d1["ok_count"] == 4, d1
    for meta in d1["icons"]:
        assert meta["viewBox"] is not None, f"Missing normalized viewBox for {meta['alias']}"

    # Second fetch merges rather than clobbering manifest.json + tests lucide/#HEX tinting
    r2 = run_cmd([sys.executable, str(SCRIPTS / "brand_icons.py"), "--out", str(icons_dir), "--no-global-cache", "duckdb", "shield_blue:lucide/shield#1E5AA8"])
    d2 = json.loads(r2.stdout)
    assert d2["total"] == 6 and d2["ok_count"] == 6, d2
    shield_svg = (icons_dir / "shield_blue.svg").read_text(encoding="utf-8")
    assert "#1E5AA8" in shield_svg and "currentColor" not in shield_svg, shield_svg
    print(f"[PASS] Mode 1: brand_icons fetched 6/6 marks with viewBox normalization, lucide tinting & manifest merge")


def test_mode2_asset_prep_and_raster_audit(tmp: Path) -> None:
    raw = tmp / "raw_subject.png"
    im = Image.new("RGB", (600, 600), (255, 255, 255))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([140, 120, 460, 480], radius=36, fill=(30, 90, 168), outline=(15, 23, 42), width=4)
    dr.ellipse([240, 240, 360, 360], fill=(255, 255, 255))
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

    # Fail-fast --inject on missing SVG and unmatched placeholder
    run_cmd([sys.executable, str(SCRIPTS / "prepare_asset.py"), str(raw), "--out", str(out_png), "--inject", str(tmp / "nonexistent.svg")], expect_rc=1)
    tpl = tmp / "tpl.svg"
    tpl.write_text('<svg><image href="{{OTHER}}"/></svg>', encoding="utf-8")
    run_cmd([sys.executable, str(SCRIPTS / "prepare_asset.py"), str(raw), "--out", str(out_png), "--inject", str(tpl), "--placeholder", "{{ASSET_AUV}}"], expect_rc=1)
    tpl.write_text('<svg><image href="{{ASSET_AUV}}"/></svg>', encoding="utf-8")
    r_inj = run_cmd([sys.executable, str(SCRIPTS / "prepare_asset.py"), str(raw), "--out", str(out_png), "--inject", str(tpl), "--placeholder", "{{ASSET_AUV}}"])
    assert json.loads(r_inj.stdout)["injected_count"] == 1
    assert "data:image/png;base64," in tpl.read_text(encoding="utf-8")

    # Raster audit check
    big = tmp / "raster_poster.png"
    im.resize((1600, 900)).save(big)
    rr = run_cmd([sys.executable, str(SCRIPTS / "audit_raster.py"), str(big), "--min-width", "1200", "--strict"])
    assert json.loads(rr.stdout)["ok"]
    print("[PASS] Mode 2: prepare_asset cutout + fail-fast --inject + audit_raster")


def test_mode3_plot_kit_and_audit(tmp: Path) -> None:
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
        "import matplotlib as mpl\n"
        "import matplotlib.pyplot as plt\n"
        "from plot_kit import apply_style, get_series_colors, save_publication_figure, add_panel_badge\n"
        "pal = apply_style('journal', lang='en')\n"
        "assert mpl.rcParams['mathtext.fontset'] == 'dejavusans'\n"
        "assert get_series_colors()[0] == '#1864A8'\n"
        "fig, ax = plt.subplots(figsize=(7, 4.2))\n"
        "x = [100, 500, 1000]\n"
        "ax.plot(x, [45, 110, 290], marker='o', linestyle='--', color=pal['slate'], label='Baseline')\n"
        "ax.plot(x, [28, 52, 88], marker='s', color=pal['primary'], label='Ours')\n"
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
    print("[PASS] Mode 3: plot_kit (journal theme + dejavusans mathtext + EN font priority) + audit_plot strict pass")


def test_mode4_k8s_extract_group_emit_and_container_audit(tmp: Path) -> None:
    # 1. Real multi-doc Kubernetes YAML + Mermaid multi-group extraction + OpenAPI YAML
    src_dir = tmp / "k8s_project"
    src_dir.mkdir()
    (src_dir / "cluster.yaml").write_text(
        "apiVersion: networking.k8s.io/v1\nkind: Ingress\nmetadata:\n  name: edge-ing\n  namespace: prod\n"
        "spec:\n  rules:\n    - host: api.example.com\n      http:\n        paths:\n          - path: /v1/jobs\n            backend:\n              service:\n                name: api-gw\n                port:\n                  number: 8080\n---\n"
        "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: api-gw\n  namespace: prod\n"
        "spec:\n  replicas: 3\n  template:\n    spec:\n      containers:\n        - name: gw\n          image: ghcr.io/app/gw:1.0\n          ports:\n            - containerPort: 8080\n          env:\n            - name: WORKER_URL\n              value: http://worker-core:8081\n            - name: REDIS_ADDR\n              value: redis-cache:6379\n            - name: DB_URL\n              value: postgres://pg-main:5432/app\n---\n"
        "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: worker-core\n  namespace: prod\n"
        "spec:\n  replicas: 2\n  template:\n    spec:\n      containers:\n        - name: worker\n          image: ghcr.io/app/worker:1.0\n---\n"
        "apiVersion: apps/v1\nkind: StatefulSet\nmetadata:\n  name: redis-cache\n  namespace: prod\n"
        "spec:\n  replicas: 1\n  template:\n    spec:\n      containers:\n        - name: redis\n          image: redis:7.4\n---\n"
        "apiVersion: apps/v1\nkind: StatefulSet\nmetadata:\n  name: pg-main\n  namespace: prod\n"
        "spec:\n  replicas: 2\n  template:\n    spec:\n      containers:\n        - name: postgres\n          image: postgres:16\n",
        encoding="utf-8",
    )
    (src_dir / "bad.yaml").write_text("foo: bar\n", encoding="utf-8")  # Should surface a warning, never swallowed

    topo_out = tmp / "k8s_topo.json"
    rk = run_cmd([sys.executable, str(SCRIPTS / "extract_topology.py"), str(src_dir), "--out", str(topo_out)])
    tk = json.loads(rk.stdout)
    assert tk["summary"]["nodeCount"] == 5, tk
    assert tk["summary"]["edgeCount"] == 4, tk
    assert len(tk["warnings"]) == 1, f"Expected warning from unrecognized bad.yaml, got {tk['warnings']}"
    kinds = {n["id"]: n["kind"] for n in tk["nodes"]}
    assert kinds["api-gw"] == "core" and kinds["redis-cache"] == "cache" and kinds["pg-main"] == "database", kinds
    diag_kinds = {d["kind"] for d in tk.get("diagnostics", [])}
    assert "single-replica-stateful" in diag_kinds, tk.get("diagnostics")

    # 2. Multi-group Mermaid (with cross-group edges that broke old emit_drawio) -> group-aware emit -> strict audit 0 errors
    mmd = tmp / "multi_group.mmd"
    mmd.write_text(
        "flowchart LR\n"
        "  subgraph Edge[Hospital Edge]\n"
        "    ING[medvision-ingress]\n"
        "    GW[dicom-gateway]\n"
        "  end\n"
        "  subgraph Core[AI Triage Core]\n"
        "    RTR[study-router]\n"
        "    GPU[gpu-worker]\n"
        "    RPT[report-agg]\n"
        "    ALT[alert-notifier]\n"
        "  end\n"
        "  subgraph Store[Clinical Data]\n"
        "    PACS[(orthanc-pacs)]\n"
        "    REDIS[(redis-queue)]\n"
        "    PG[(postgres-emr)]\n"
        "  end\n"
        "  ING --> GW\n  ING --> RPT\n  GW --> PACS\n  GW --> RTR\n"
        "  RTR --> REDIS\n  RTR --> GPU\n  RTR --> RPT\n  RTR --> ALT\n"
        "  GPU --> PACS\n  GPU --> RPT\n  RPT --> PG\n  RPT --> ALT\n  ALT -.-> REDIS\n",
        encoding="utf-8",
    )
    mmd_topo = tmp / "mmd_topo.json"
    rm = run_cmd([sys.executable, str(SCRIPTS / "extract_topology.py"), str(mmd), "--out", str(mmd_topo)])
    tm = json.loads(rm.stdout)
    assert tm["summary"]["groupCount"] == 3 and tm["summary"]["nodeCount"] == 9, tm
    mkinds = {n["id"]: n["kind"] for n in tm["nodes"]}
    assert mkinds["REDIS"] == "cache" and mkinds["PG"] == "database", mkinds

    drawio_out = tmp / "diagram.drawio"
    run_cmd([sys.executable, str(SCRIPTS / "emit_drawio.py"), str(mmd_topo), "--out", str(drawio_out), "--title", "Multi-Group Cluster"])
    aud = run_cmd([sys.executable, str(SCRIPTS / "audit_drawio.py"), str(drawio_out), "--strict"])
    aj = json.loads(aud.stdout)
    assert aj["ok"] and aj["stats"]["errorCount"] == 0 and aj["stats"]["containerCount"] == 3, aj

    # 3. Negative test: audit_drawio MUST catch overlapping containers & occluded nodes
    bad_drawio = tmp / "overlap_containers.drawio"
    bad_drawio.write_text(
        '<mxfile><diagram id="p1" name="p1"><mxGraphModel><root>'
        '<mxCell id="0"/><mxCell id="1" parent="0"/>'
        '<mxCell id="g1" value="G1" style="container=1;rounded=1;" vertex="1" parent="1"><mxGeometry x="20" y="20" width="300" height="200" as="geometry"/></mxCell>'
        '<mxCell id="n1" value="Svc A" style="rounded=1;" vertex="1" parent="g1"><mxGeometry x="160" y="60" width="120" height="60" as="geometry"/></mxCell>'
        '<mxCell id="g2" value="G2" style="container=1;rounded=1;" vertex="1" parent="1"><mxGeometry x="140" y="40" width="300" height="200" as="geometry"/></mxCell>'
        '</root></mxGraphModel></diagram></mxfile>',
        encoding="utf-8",
    )
    bad_aud = run_cmd([sys.executable, str(SCRIPTS / "audit_drawio.py"), str(bad_drawio), "--strict"], expect_rc=2)
    bad_kinds = {e["kind"] for e in json.loads(bad_aud.stdout)["errors"]}
    assert "container-overlap" in bad_kinds and "container-occludes-node" in bad_kinds, bad_kinds
    print("[PASS] Mode 4: K8s YAML parser + warning propagation + group-aware emit_drawio + container overlap/occlusion audit")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="figstudio-test-") as td:
        tmp = Path(td)
        test_mode1_archetype_and_vector_audit(tmp)
        test_mode1_brand_icons(tmp)
        test_mode2_asset_prep_and_raster_audit(tmp)
        test_mode3_plot_kit_and_audit(tmp)
        test_mode4_k8s_extract_group_emit_and_container_audit(tmp)
    print("\nALL 5 SUITE GROUPS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
