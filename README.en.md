<p align="center">
  <img src="docs/assets/logo.svg" width="80" height="80" alt="Figure Studio logo" />
</p>

<h1 align="center">Figure Studio</h1>

<p align="center">
  <strong>Publication-grade four-mode diagram &amp; illustration skill for AI coding agents</strong><br/>
  Editable SVGs, 3D hybrid paper figures, 300 DPI Matplotlib data plots, and source-to-diagram extraction with strict XML 1.0 &amp; Chromium DOM auditing.
</p>

<p align="center">
  <a href="README.md">简体中文</a> |
  <a href="#quick-install">Quick Install</a> |
  <a href="#showcase">Showcase</a> |
  <a href="#without-skill-vs-figure-studio">Before / After</a> |
  <a href="#four-modes">Four Modes</a> |
  <a href="#toolchain--verification">Toolchain</a>
</p>

---

## Quick Install

> **Let your AI Agent install it (recommended)**: Hand [docs/ai-install.md](docs/ai-install.md) or `whiteboxlab/figure-studio` to **Claude Code, Codex, Antigravity, Cursor, or WorkBuddy** and ask it to install and verify `figure-studio`.

Manual installation needs zero `npm install` and no local GPU segmentation models:

```bash
# macOS / Linux
git clone https://github.com/whiteboxlab/figure-studio.git /tmp/figure-studio
mkdir -p ~/.agents/skills/figure-studio   # Claude Code: ~/.claude/skills/figure-studio
cp -r /tmp/figure-studio/{SKILL.md,LICENSE,data,references,scripts} ~/.agents/skills/figure-studio/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/whiteboxlab/figure-studio.git "$env:TEMP\figure-studio"
$dst = "$env:USERPROFILE\.agents\skills\figure-studio"   # Claude Code: .claude\skills\figure-studio
New-Item -ItemType Directory -Force -Path $dst | Out-Null
Copy-Item "$env:TEMP\figure-studio\SKILL.md","$env:TEMP\figure-studio\LICENSE","$env:TEMP\figure-studio\data","$env:TEMP\figure-studio\references","$env:TEMP\figure-studio\scripts" $dst -Recurse -Force
```

After installation, just ask naturally: *"draw an Apache Kafka architecture diagram"*, *"map `examples/medvision-k8s` into an architecture SVG and editable `.drawio`"*, or *"build a 2×2 journal plot from this dataset"*. The router picks the single matching mode on its own.

---

## Why Figure Studio

Asking an LLM to draw engineering diagrams or paper figures out of the box usually breaks in five familiar ways:

- **Full-figure image diffusion** looks polished at thumbnail size, then falls apart up close with garbled labels (especially CJK text and equations), hallucinated numbers, and flat bitmaps you cannot edit in Figma or PowerPoint.
- **Unassisted raw SVG** defaults to harsh electric UI blue, hand-drawn fake circles for brand logos, `9px` captions, arrows cutting through labels, and invalid XML (such as `--` inside comments) that crashes browsers and vector editors on direct open.
- **Rigid box templates** force distributed clusters, cyclic agent loops, and layered platforms into the exact same Left → Center → Right three-column grid.
- **Unbalanced contrast** swings between loud red sticker walls and washed-out pale grey wireframes with no visual anchor.
- **Guessed codebase diagrams** improvise dependencies from memory instead of parsing actual Kubernetes manifests, SQL DDL, OpenAPI specs, or Mermaid definitions.

**Figure Studio** splits diagramming into **4 progressively loaded modes** behind a 68-line router (`SKILL.md`), so each run loads only one focused manual. Under the hood, a zero-npm-dep local toolchain fetches genuine official brand SVGs, flood-fills white-backdrop 3D assets cleanly into editable vector skeletons, runs strict XML 1.0 and real headless Chromium DOM geometry checks, extracts multi-source topologies with cross-source diagnostics, and enforces at least 2 rounds of 1:1 visual inspection before delivery.

---

## Showcase

All 7 figures below were generated end-to-end by AI agents following `figure-studio`, verified with `0 errors / 0 warnings`, and polished across 2–3 rounds of 1:1 visual inspection.

### Mode 1 · Engineering & Agent Architectures

#### 1. Apache Kafka Distributed Streaming Cluster (Top-Down Horizontal Planes · `Crisp Sapphire`)
Upstream write pipeline and diamond `Partitioner` at top, wide horizontal 3-broker data plane with solid `HW/LEO` offset slots in the center, and split `KRaft` control quorum plus consumers and `DLQ` isolation below (9 genuine brand and tinted icons).

![Apache Kafka Core Architecture](docs/showcase/01_kafka_cluster_zh.png)

#### 2. Autonomous AI Agent Workflow (Central Cyclic Loop + Peripheral Docks · `Crisp Sapphire`)
Clockwise 4-stage `ReAct` ring centered around the LLM core, flanked by `Context Window` assembly on top, layered memory on the left, `HITL` governance on the right, and `MCP` sandbox plus `OpenTelemetry` trace waterfall below, with zero edge crossings.

![AI Agent Autonomous Workflow](docs/showcase/02_agent_loop_zh.png)

#### 3. AetherGate Cloud-Native Multi-LLM Router (Open-Source README Hero · `Crisp Sapphire`)
Embeds 8 authentic official SVG marks (Kubernetes, OpenAI, Anthropic, Gemini, Redis, MySQL, Kafka, OpenTelemetry) alongside token-bucket, health-rank, partition, and waterfall micro-visuals.

![AetherGate OSS Architecture](docs/showcase/03_oss_gateway_en.png)

---

### Mode 1 & Mode 2 · Academic Paper Figures

#### 4. NeuroQEC Surface-Code Quantum Stabilizer Decoder (Mode 1 Pure Vector · `Journal Bright`)
2D stabilizer lattice, 3D spatio-temporal defect slices, dual-stream frozen/trainable decoder, `<1.1 μs` cryogenic FPGA feedback loop, and compact log-scale threshold inset, fully editable in Figma or Illustrator.

![NeuroQEC Quantum Paper Figure 1](docs/showcase/04_quantum_paper_en.png)

#### 5. HydroVLM Deep-Sea Hydrothermal Vent Mapping (Mode 2 Hybrid Composite · `Journal Bright`)
Image generation renders only the zero-text white-backdrop 3D AUV and chimney vent; `prepare_asset.py` strips the backdrop via border flood-fill (keeping specular hull highlights intact) and embeds the transparent PNG into a pure-vector SVG with crisp equations and factor graph.

![HydroVLM Deep-Sea 3D Hybrid Figure](docs/showcase/05_deepsea_hybrid_zh.png)

---

### Mode 3 · Quantitative Journal Data Plots (300 DPI + Editable SVG)

#### 6. Solid-State Lithium Cathode Screening 2×2 Study (Mode 3 Matplotlib · `Journal Bright`)
Cycling error bands, cost-scaled Pareto frontier, 3-decade log ionic conductivity replicates, and 6×6 Pearson correlation heatmap, backed by a verified `provenance.json` manifest.

![Solid-State Battery 2x2 Quantitative Figure](docs/showcase/06_battery_plots_en.png)

---

### Mode 4 · Source-to-Diagram Extraction (`examples/medvision-k8s/`)

#### 7. MedVision-K8s Radiology Triage Cluster (K8s YAML + OpenAPI 3.0 + Mermaid)
`extract_topology.py` parses all 3 manifests in [`examples/medvision-k8s/`](examples/medvision-k8s/), reconciles duplicate service names, and surfaces real cross-source gaps (missing Ingress path for `POST /v1/alerts/ack`, `http://` vs `gRPC` mismatch, single-replica Redis). Redraws to a publication SVG by default, plus an optional drag-editable `.drawio`.

![MedVision-K8s Source-Extracted Publication SVG](docs/showcase/07_medvision_k8s_svg.png)

<details>
<summary>Expand: On-demand drag-editable <code>.drawio</code> render from the same source</summary>

![MedVision-K8s Editable Draw.io Render](docs/showcase/07_medvision_k8s_drawio.png)

</details>

---

## Without Skill vs `figure-studio`

Same model, same exact prompt (AetherGate Multi-LLM Router):

| Without Skill (Raw SVG) | With `figure-studio` (Mode 1) |
| :---: | :---: |
| ![Raw SVG Baseline](docs/showcase/03_baseline_no_skill.png) | ![Figure Studio Output](docs/showcase/03_oss_gateway_en.png) |
| Electric UI blue, `9px` captions, fake hand-drawn circles for logos, prose bullet lists, and invented `SLA 99.8% / TTFT 310ms` metrics | 8/8 genuine official brand SVGs, grounded 3-step Crisp Sapphire contrast, solid micro-visual gauges and waterfalls, zero fabricated claims, `0 errors / 0 warnings` |

---

## Four Modes

[SKILL.md](SKILL.md) routes each request into a single handbook so rules stay lean and never collide:

| Mode | Best For | Handbook | Primary Deliverables |
|---|---|---|---|
| **Mode 1 (Primary Default)** | System architectures, OSS READMEs, engineering RFCs, paper method diagrams, pipelines, state/sequence/ERD | [mode-vector-svg.md](references/mode-vector-svg.md) | Editable `.svg` + 2× `.png` |
| **Mode 2 (Hybrid / Concept)** | Technical figures needing 3D/physical subjects alongside crisp text (**Hybrid Composite**) or low-text conceptual posters (**Full Concept**) | [mode-hybrid-image.md](references/mode-hybrid-image.md) | Transparent cutout in `.svg` + 2× `.png` / raster poster |
| **Mode 3 (Data Plots)** | Experimental curves, load-test percentiles, Pareto scatters, heatmaps, multi-panel journal plots | [mode-data-plots.md](references/mode-data-plots.md) | 300 DPI `.png` + editable `.svg` + `provenance.json` |
| **Mode 4 (Source & Draw.io)** | Extracting ground truth from SQL, Kubernetes YAML, Docker Compose, OpenAPI, Mermaid, or legacy `.drawio` files | [mode-source-drawio.md](references/mode-source-drawio.md) | `topology.json` + publication `.svg` / optional `.drawio` + Fidelity Ledger |

---

## Design Decisions

- **28 Diverse Spatial Archetypes**: Matches layout geometry to the real system. Agent workflows use a central cyclic cognitive ring (`agent-cognitive-loop`), Kafka/K8s clusters use top-down horizontal data/control planes (`eng-cluster-control-data`), platforms use layered vertical stacks (`eng-layered-platform`), and Left-Center-Right pipelines stay reserved for genuinely unidirectional flows.
- **Grounded 3-Step Dual Crisp Palettes**: Pure `#FFFFFF` canvas, sans-serif typography only, medium-dark borders, and selective Sapphire/Emerald focal anchors plus solid micro-visual bars, while blocking alarm-red solid bricks, heavy pink/peach slabs, 4–5 color rainbow columns, and electric UI blue.
  - `Crisp Sapphire` (engineering / RFCs / READMEs): Sapphire `#1E5AA8`, Pine Emerald `#177A5A`, Warm Amber `#C27018`, Neutral Slate `#52657D`, Signal Garnet `#C2383B`
  - `Journal Bright` (papers / plots / slides): Cerulean `#1864A8`, Botanical Green `#16825B`, Marigold `#CC7712`, Light Slate `#566578`, Signal Coral `#CA3E34`
- **Strict XML 1.0 + Headless Chromium DOM Audit**: `audit_vector.mjs` runs `DOMParser('image/svg+xml')` alongside real `getBoundingClientRect()` checks for overflows, text collisions, line-on-text hits, geometric edge crossings, copy density, and palette restraint, paired with 2–6 rounds of mandatory 1:1 visual polishing.

---

## Toolchain & Verification

Zero `npm install` dependencies (requires Node.js 18+, local Chrome/Edge, and Python 3.10+ or `uv`):

```text
figure-studio/
├── SKILL.md                     # 68-line four-mode progressive router & universal guardrails
├── data/archetypes.json         # 28 bilingual-indexed diverse spatial archetypes
├── references/                  # 4 self-contained single-mode handbooks
├── scripts/
│   ├── select_archetype.py      # Offline BM25 bilingual archetype selector
│   ├── brand_icons.py           # Official SVG logo fetcher, auto viewBox fix, Lucide tinting & --inject
│   ├── browser_driver.mjs       # Zero-dep headless Chrome/Edge CDP driver
│   ├── audit_vector.mjs         # Strict XML 1.0 + 2x PNG render + DOM geometry & restraint audit
│   ├── prepare_asset.py         # Border flood-fill cutout (preserving inner highlights) + halo score + --inject
│   ├── audit_raster.py          # Raster dimension, margin & luminance auditor
│   ├── plot_kit.py              # Crisp Sapphire / Journal Bright Matplotlib theme & EN/ZH sans-serif stack
│   ├── audit_plot.py            # 300 DPI, editable <text> SVG, sans-serif, glyph & provenance auditor
│   ├── extract_topology.py      # SQL / K8s YAML / Compose / OpenAPI / Mermaid / Drawio extractor + diagnostics
│   ├── emit_drawio.py           # Group-aware non-overlapping native .drawio compiler
│   └── audit_drawio.py          # Container-overlap, node-occlusion & shared-port auditor + blocking PNG export
├── examples/medvision-k8s/      # Runnable 3-source K8s + OpenAPI + Mermaid sample project
└── tests/test_suite.py          # 5 end-to-end automated test groups covering all 4 modes
```

Try both commands right after cloning:

```bash
# Run all 5 end-to-end test groups
uv run --no-project --with pillow --with matplotlib --with numpy python tests/test_suite.py

# Run multi-source topology extraction + cross-source diagnostics on the bundled sample
uv run --no-project python scripts/extract_topology.py examples/medvision-k8s
```

---

## License

MIT © [WhiteBox](https://github.com/whiteboxlab)
