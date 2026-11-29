---
name: figure-studio
description: Unified publication-grade diagram and illustration studio with progressive four-mode routing. Mode 1 (primary default) authors pure editable vector SVG + 2x PNG figures with dual crisp palettes (Crisp Sapphire & Journal Bright), genuine official brand marks, micro-visuals, and headless Chromium DOM geometry auditing for academic papers, open-source READMEs, and engineering RFCs. Mode 2 handles generative-image hybrid composites (vector skeleton + transparent AI-generated focal illustrations) and multi-stage conceptual raster illustrations. Mode 3 produces publication-ready statistical charts from real data via Python Matplotlib. Mode 4 extracts ground-truth topologies from source code, SQL, K8s/Compose, OpenAPI, Mermaid, or legacy .drawio files to redraw as publication SVG or optionally emit editable .drawio files.
---

# Figure Studio

Unified four-mode visual engineering skill. **Mode 1 (Pure Vector SVG)** is the primary default engine covering ~75% of all technical and academic diagram needs. Load **only** the single mode manual matched by the router below so context stays focused and rules never collide.

Resolve this skill root as `<SKILL>` (typically `~/.agents/skills/figure-studio` or your host's installed skills directory).

---

## 1. Mode Router (Pick Exactly One Primary Mode)

Evaluate the user's request top-to-bottom and commit to **one** mode before reading its manual:

| Priority | User Intent / Signal | Mode | Manual to Read (Load ONLY This One) |
|---|---|---|---|
| **Default (Primary)** | System/software architecture, open-source README hero diagram, company technical RFC, algorithm pipeline, multi-agent framework, conceptual comparison, capability taxonomy, sequence/state/ERD/layer/flow diagrams where text accuracy and crisp layout matter | **Mode 1: Publication Vector SVG** | `references/mode-vector-svg.md` |
| **Conditional A** | Figure explicitly requires photorealistic/3D/organic/physical subjects SVG cannot draw well (robots, 3D point clouds, molecules, hardware scenes, physical environments) **OR** user explicitly requests an AI image-model conceptual poster / artistic hero teaser | **Mode 2: Generative Hybrid & Concept** | `references/mode-hybrid-image.md` |
| **Conditional B** | Quantitative data plots driven by real datasets or experimental tables (multi-series line/ablation curves, heatmaps, box/violin/scatter plots, load-test latency percentiles, >10 data points) | **Mode 3: Publication Data Plots** | `references/mode-data-plots.md` |
| **Conditional C** | User supplies a local codebase, SQL schema, Docker Compose, Kubernetes YAML, OpenAPI spec, Mermaid block, or legacy `.drawio` file to map/redraw **OR** explicitly asks for an editable `.drawio` deliverable for teammates to drag-edit | **Mode 4: Source Extract & Draw.io Bridge** | `references/mode-source-drawio.md` |

### Routing Reinforcement Rules
- **When in doubt between Mode 1 and Mode 2**: Default to **Mode 1**. Never route text-heavy architectures, Chinese engineering RFCs, or exact protocol topologies to full raster image generation. If a technical figure needs 1–2 concrete 3D/physical visuals alongside crisp text and arrows, choose **Mode 2 (Hybrid Composite: vector skeleton + cutout assets)** rather than Full Concept raster generation.
- **When Mode 4 extracts a topology**: Default output is still a **Mode 1 publication SVG + 2x PNG** (clean redraw, never ugly auto-layout pass-through). Emit `.drawio` **only** when the user explicitly asks for `.drawio`.
- **When a figure is primarily an architecture or method diagram with only a small result inset** (e.g., 2–6 user-supplied comparison numbers/bars in a corner): stay in **Mode 1** and draw the inset inline in SVG. Route to **Mode 3** only when plotting quantitative data is the main subject.

---

## 2. Universal Non-Negotiable Guardrails (All Modes)

1. **Sans-Serif Typography Only**: Use `'Inter', 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif` across all diagrams and plots. Never use serif faces (`Times`, `Georgia`, `SimSun`, `Songti`, generic `serif`).
2. **Dual Crisp Publication Palettes (De-Hazed, Zero Electric Slop)**: Pure `#FFFFFF` canvas with clean, non-muddy light panel tints and crisp 55–68% borders. Select **one** of the two official palettes per figure based on context (never mix both inside one diagram):
   - **Crisp Sapphire** (*default for engineering architectures, open-source READMEs, technical RFCs*): Sapphire `#1E5AA8` (`#F0F6FE`), Pine Emerald `#177A5A` (`#EFFAF5`), Warm Amber `#C27018` (`#FEF7EC`), Garnet Red `#C2383B` (`#FEF2F2`), Indigo Violet `#5E43B3` (`#F5F2FD`), Cool Slate `#52657D` (`#F5F7FA`).
   - **Journal Bright** (*default for academic Figure 1s, conceptual comparisons, data plots, slides*): Cerulean Cobalt `#1864A8` (`#F3F8FD`), Botanical Green `#16825B` (`#F2FBF7`), Marigold `#CC7712` (`#FFF9EE`), Vermilion Coral `#CA3E34` (`#FFF3F2`), Orchid `#6C46B8` (`#F7F3FD`), Light Slate `#566578` (`#F7F8FA`).
   Never use muddy grey-haze backgrounds, electric neon UI blue (`#2563EB`/`#1D4ED8`/`#0000FF`), rainbow gradients, heavy drop shadows, pitch-black slabs, or isolated jarring dark bricks inside light layouts.
3. **Zero Fabrication & Zero Leakage**: Every component, metric, formula, and connection must faithfully represent the user's specification or parsed source files. Never invent experimental numbers, never add placeholder filler prose, and never leak internal debug coordinates or prompt meta-labels onto the canvas.
4. **Typography Restraint**: No Chinese full stop `。` on big titles, no middle-dot `·` concatenation in labels, no prose paragraphs inside boxes, and minimum legible text size `>= 11.5px` (prefer `>= 12px` for READMEs).
5. **Mandatory Dual Verification & Refinement Discipline**: Never deliver an unaudited file. Every mode enforces both a **deterministic script audit** and **1:1 multimodal visual inspection** of the rendered image:
   - **Vector & Code Modes (Mode 1, Mode 2 Hybrid Composite SVG, Mode 3, Mode 4)**: Execute **at least 2 targeted polish rounds** driven by 1:1 visual inspection (re-running the strict audit script each round). Hard defects (`errorCount > 0`, typos, wrong arrow directions, missing source nodes) have zero tolerance — keep refining up to **6 rounds**; only if hard defects persist after 6 rounds should you restructure the layout or report a blocker.
   - **Full Raster Concept Generation (Mode 2 Full Concept)**: Do not re-roll a genuinely clean, defect-free image; if spelling errors, meta-label leaks, or structural flaws appear, refine up to **3 attempts**, then fall back to Hybrid Composite (zero-text artwork + crisp SVG labels) if text garbling persists.

---

## 3. Quick Script Index (Invoked Inside Mode Workflows)

| Script | Mode | Purpose |
|---|---|---|
| `scripts/select_archetype.py` | 1, 2 | Offline lookup across 24 built-in academic, engineering & analytical layout archetypes |
| `scripts/brand_icons.py` | 1, 4 | Fetch genuine official brand & cloud SVG marks (cached locally, never recolored, `--inject` support) |
| `scripts/audit_vector.mjs` | 1, 2 | Isolated headless Chrome 2x PNG render + real DOM geometry, overlap, connector, font & palette audit |
| `scripts/prepare_asset.py` | 2 | Strip solid light backdrop to clean transparent PNG (preserving inner highlights), tight-crop & `--inject` |
| `scripts/audit_raster.py` | 2 | Check raster image dimensions, aspect ratio, border margin safety, and luminance contrast |
| `scripts/plot_kit.py` & `scripts/audit_plot.py` | 3 | Shared Crisp Sapphire / Journal Bright sans-serif Matplotlib styling + provenance, DPI & SVG/PNG verification |
| `scripts/extract_topology.py` | 4 | Parse SQL, K8s/Compose, OpenAPI, Mermaid, or legacy `.drawio` into normalized `topology.json` |
| `scripts/emit_drawio.py` & `scripts/audit_drawio.py` | 4 | Compile normalized topology to styled `.drawio` XML + structural/overlap/shared-port verification & PNG export |

---

## 4. Standard Deliverable Contract

Report concisely at completion:
- Primary deliverable paths (e.g., `<name>.svg` + `<name>.png`, or `<name>.drawio` when explicitly requested)
- Mode and palette (`Crisp Sapphire` or `Journal Bright`) chosen (1 line)
- Verification summary: automated audit result (`0 errors`, warning count) + polish rounds completed and concrete visual fixes applied
- For Mode 3/4: explicit data provenance or source-to-diagram fidelity ledger noting any intentional simplifications
