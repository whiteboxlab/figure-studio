# Mode 1: Publication-Grade Pure Vector SVG Engine (Primary Default)

Self-contained handbook for producing publication-quality editable vector diagrams (`.svg` + 2x `.png`) across academic method figures, open-source README architectures, engineering RFCs, and analytical diagrams. Read this file end-to-end when Mode 1 is selected; all aesthetic rules, geometry constraints, micro-visual blueprints, and verification gates needed for execution live right here.

---

## 1. Visual Design System (Self-Contained Ground Truth)

### 1.1 Sans-Serif Typography (Strict Rule)
Every `<text>` element must inherit or explicitly declare:
```
'Inter', 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif
```
- **Forbidden**: Any serif typeface (`Times New Roman`, `Georgia`, `Cambria`, `SimSun`, `Songti`, generic `serif`).
- **Role Type Scale** (for `1600×900–980` canvas):
  - Main figure title: `23–26px`, weight `700`, color `#0F172A` (never end Chinese titles with `。`)
  - Subtitle / scope line: `13–13.5px`, weight `400`, color `#334155`
  - Outer panel header: `15.5–17px`, weight `700`, color `#0F172A`
  - Inner module title: `13.5–14.5px`, weight `700`, color `#0F172A`
  - Body / role line: `12–12.5px`, weight `400–500`, color `#334155`
  - Edge labels / compact pills: `11.5–12px`, weight `600` (hard floor `11px`; prefer `>= 12px` for GitHub READMEs)
- **No middle-dot `·` concatenation** in labels (use clean spacing, line breaks, or `/` when pairing two concepts).
- **Zero prose paragraphs** inside boxes: restrict module titles to 2–6 English words (3–10 Chinese characters) and optional role captions to one concise line.

### 1.2 Dual Crisp Publication Palettes (Choose One Per Figure)
Pure white canvas (`#FFFFFF` explicit first `<rect>`). Both official palettes wash out muddy grey haze while avoiding harsh electric UI blue. Choose **one** palette per figure according to subject matter and visual intent, and lock all hex values strictly to that single palette:

#### Palette A: `Crisp Sapphire` (Balanced & Grounded — Best for Engineering RFCs, OSS READMEs, Complex Multi-Zone Systems)
| Semantic Role | Panel Surface | Stepped Emphasis Fill | Crisp Border & Arrow | Deep Text Ink | Tiny Badge Fill (`<=24px`, white text) |
|---|---|---|---|---|---|
| **Sapphire Blue** (Core compute / orchestration / primary path) | `#F0F6FE` | `#D8E8FC` | `#1E5AA8` | `#153E75` | `#1E5AA8` |
| **Pine Emerald** (Storage / verified / durable / fast bypass) | `#EFFAF5` | `#CEEFE0` | `#177A5A` | `#0F543D` | `#177A5A` |
| **Warm Amber** (Cache / queue / ingress guard / fast return) | `#FEF7EC` | `#FBE7C6` | `#C27018` | `#874A0B` | `#C27018` |
| **Garnet Red** (Error / failure mode / rollback / reject) | `#FEF2F2` | `#FAD5D6` | `#C2383B` | `#8A2225` | `#C2383B` |
| **Indigo Violet** (Evaluation / policy / security / semantics) | `#F5F2FD` | `#E3DAF9` | `#5E43B3` | `#3E2A7A` | `#5E43B3` |
| **Cool Slate** (Neutral infra / clients / foundation rail) | `#F5F7FA` | `#E8EEF5` | `#52657D` | `#1E293B` | `#3B4B61` |

#### Palette B: `Journal Bright` (Airy & Crisp — Best for Academic Paper Figure 1s, Conceptual Comparisons, Slides & Web Docs)
| Semantic Role | Panel Surface | Stepped Emphasis Fill | Crisp Border & Arrow | Deep Text Ink | Tiny Badge Fill (`<=24px`, white text) |
|---|---|---|---|---|---|
| **Cerulean Cobalt** (Core compute / orchestration / primary path) | `#F3F8FD` | `#D9ECFA` | `#1864A8` | `#104575` | `#1864A8` |
| **Botanical Green** (Storage / verified / durable / fast bypass) | `#F2FBF7` | `#D1F0E3` | `#16825B` | `#0E593E` | `#16825B` |
| **Golden Marigold** (Cache / queue / ingress guard / trainable) | `#FFF9EE` | `#FDEAC7` | `#CC7712` | `#8F5008` | `#CC7712` |
| **Vermilion Coral** (Error / failure mode / rollback / reject) | `#FFF3F2` | `#FCD6D2` | `#CA3E34` | `#8F261E` | `#CA3E34` |
| **Orchid Purple** (Evaluation / policy / security / semantics) | `#F7F3FD` | `#E6D9FA` | `#6C46B8` | `#4A2D82` | `#6C46B8` |
| **Light Slate** (Neutral infra / clients / foundation rail) | `#F7F8FA` | `#ECEFF4` | `#566578` | `#1E293B` | `#3D4C5E` |

**Palette Discipline**:
- Primary headings `#0F172A` / `#111827`; secondary body `#334155` / `#475569`.
- Use **at most 3–4 chromatic hues** per figure (plus neutral slate and crisp `#FFFFFF` inner cards).
- **Forbidden**: Muddy grey-haze panel fills, electric UI blues (`#2563EB`, `#1D4ED8`, `#0000FF`), neon cyan/magenta, rainbow gradients, heavy blurry drop shadows, thick decorative left-edge color bars, and isolated dark solid-fill cards dropped abruptly inside a light diagram (keep solid fills strictly to compact step circles or `<= 24px` stage pills; emphasize key inner cards with stepped emphasis fill + `1.6px` border + deep ink).

---

## 2. Structural Composition & Editing Principles

### 2.1 Deletion & Signal-First Rule
Before placing boxes, challenge every element:
- Does each node carry a distinct responsibility? Merge redundant pass-through wrappers.
- If layout proximity already communicates grouping, drop unnecessary extra arrows.
- Give the single **core mechanism** dominant hero real estate (**40–55%** of panel area) instead of mechanical equal-width columns.

### 2.2 Six Hard Connector & Geometry Laws
1. **4px Spatial Grid**: Align panel origins, card widths/heights, gutters (`20–28px`), and inner paddings (`12–16px`) cleanly on multiples of 4px.
2. **Layer Order (Connectors Behind Cards)**: Paint background canvas → outer zone panels → connector lines/curves → inner module cards → pill-backed edge labels → text, so strokes never bleed over box borders.
3. **Deliberate Routing**: Use straight horizontal/vertical spines for primary backbones, rounded orthogonal elbows (`Q` radius `8px`) for multi-tier engineering topologies, and smooth cubic Beziers (`C`) for fan-in/fan-out or feedback arcs. Never draw accidental slight-slant diagonal lines between near-aligned nodes.
4. **Uniform Multi-Port Spacing**: When `N` edges enter or leave the same box face of length `L`, space attachment points cleanly at `L * k / (N + 1)` with `>= 14px` separation and `>= 16px` straight entry before every arrowhead.
5. **Zero Unbacked Text Crossings**: Never route any connector across a box it does not attach to, and never let a stroke slice bare text. Every label placed near or on a connector must sit on an opaque white/panel-tinted pill `<rect rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.9"/>`.
6. **Conservative Text Width Budgeting**: Reserve generous internal card padding (`>= 14px` per side). Estimate text span conservatively before writing SVG: `fontSize * 1.08` per CJK character and `fontSize * 0.62` per Latin character.

### 2.3 Domain & Audience Adaptation
- **Academic Paper (`academic-paper`)**: Use numbered panel headers `(a)(b)(c)`, Macro-Micro zoom callouts where one critical block expands into internal mechanics, distinction between trainable (warm amber/coral) vs frozen/static (cool blue/slate) modules, inline math symbols (`⊕`, `⊗`), and exact user-supplied quantitative mini-charts only (never invent metrics).
- **Open-Source README (`open-source-readme`)**: Keep font sizes `>= 12px` for 900px GitHub viewport legibility, map every node 1:1 to real components, fetch **genuine official brand SVG logos** for named technologies via `scripts/brand_icons.py`, and include zero academic filler.
- **Company Engineering RFC (`engineering-rfc`)**: Prioritize unambiguous state transitions, failure/rollback/compensation swimlanes, explicit keys/locks/protocols (`requestId`, `FOR UPDATE`, `TTL`), and zero decorative cartoons.

---

## 3. High-Signal Micro-Visual Vocabulary (Replacing Empty Boxes)

Upgrade meaningful slots with crisp pure-SVG micro-visuals so readers grasp mechanisms in 3 seconds:
- **Official Brand Logo Tile** (OSS / Cloud): Clean `#FFFFFF` tile (`rx="6"`, subtle `#CBD5E1` border) holding an embedded official brand SVG fetched via `scripts/brand_icons.py` (never redraw or recolor official trademarks).
- **Stacked Replicas**: 2 offset silhouette cards (`dx=+6, dy=-6`) behind a stateless service panel to signify horizontal scaling.
- **Database / Ledger Cylinder**: Top ellipse + body + front bottom arc (avoid inner horizontal lines crossing label text).
- **Token / Feature / Shard Matrix**: Compact `3×4` or `4×4` grid of rounded `10px` squares in 2–3 tonal steps of the zone hue.
- **Code Diff / Rule Snippet Card**: Soft tinted rows (`#FEF2F2` minus row, `#EFFAF5` plus row) with crisp short snippets.
- **Trace Waterfall / TTL Progress Bar**: Lightweight horizontal timeline bars with explicit threshold dashed line and fault highlight box.
- **Circuit Breaker / Gate Schematic**: Compact inline vector toggle symbol (`○─/─○`) or funnel decision diamond.
- **Macro-Micro Zoom Breakout**: Dashed callout lines expanding a compact block inside Panel A into an enlarged internal view in Panel B.
- **Inline Stroke Icons**: Crisp `16–18px` monochrome stroke icons (`stroke-width="1.6"`, `stroke-linecap="round"`, `stroke-linejoin="round"`) for shield, lock, clock, document, code brackets, funnel, and pulse.

Mark purely decorative chart axes, gridlines, or angled Macro-Micro zoom callout lines with `data-role="chart-grid"`, `data-role="axis"`, or `data-role="zoom-callout"` so the connector auditor distinguishes them from semantic orthogonal arrows.

---

## 4. Mandatory 5-Step Execution Workflow

### Step 1: Select Layout Archetype & Plan Contract
Run the offline archetype selector to pull matching academic or engineering layout blueprints:

```powershell
uv run --no-project python "<SKILL>\scripts\select_archetype.py" --query "<topic keywords in EN or ZH>" --domain auto --top 3 --json-out "<work_dir>\archetypes.json"
```

Review the matched archetype(s) and write `<work_dir>\contract.json` specifying:
- `canvas`: `[width, height]` (default `[1600, 940]`, adapt to `[1600, 860..1020]` so cards stay balanced)
- `audience`: `academic-paper | open-source-readme | engineering-rfc`
- `palette`: `"crisp-sapphire"` or `"journal-bright"` + exact hexes chosen (max 3–4 chromatic hues)
- `zones`: explicit `(x, y, w, h)` coordinates with hero allocation (`40–55%`)
- `microVisuals`: which concrete domain-faithful visual widgets go inside which zones
- `brandIcons`: list of named real technologies (if any) to fetch official logos for

### Step 2: Fetch Genuine Brand Marks (When Named Tech/Cloud Brands Appear)
If the diagram names concrete technologies (e.g., `redis`, `mysql`, `postgresql`, `kafka`, `kubernetes`, `docker`, `openai`, `anthropic`, `gemini`, `nextjs`, `react`, `fastapi`, `github`, `python`, `rust`, `go`, `aws`, `cloudflare`, `stripe`, `vercel`, `nginx`), fetch official SVG marks rather than inventing fake icons:

```powershell
uv run --no-project python "<SKILL>\scripts\brand_icons.py" --out "<work_dir>\icons" redis mysql openai anthropic gemini kubernetes
```

Embed fetched SVGs cleanly inside `<image x="..." y="..." width="24" height="24" href="{{ICON_redis}}"/>` placeholders and inject automatically via `uv run --no-project python "<SKILL>\scripts\brand_icons.py" --out "<work_dir>\icons" --inject "<work_dir>\figure.svg"` (avoids manually pasting large base64 strings; check `wide_wordmark` in `manifest.json` so wide horizontal logos get wider boxes). Keep each brand mark in its authentic original colors on a white tile (or dark tile if `white_only: true`).

### Step 3: Author Pure Editable Vector SVG (`figure.svg`)
Write `<work_dir>\figure.svg`:
- Explicit `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 W H" width="W" height="H" role="img" aria-labelledby="fig-title fig-desc">` with `<title id="fig-title">` and `<desc id="fig-desc">`.
- Explicit full-canvas white `<rect x="0" y="0" width="W" height="H" fill="#FFFFFF"/>` immediately after `<defs>`.
- Semantic arrowhead `<marker>` definitions matching the chosen palette (`Crisp Sapphire`: `#1E5AA8`, `#177A5A`, `#C27018`, `#C2383B`, `#5E43B3`, `#52657D`; or `Journal Bright`: `#1864A8`, `#16825B`, `#CC7712`, `#CA3E34`, `#6C46B8`, `#566578`).
- Pure native SVG `<text>` / `<tspan>` only (**zero `<foreignObject>`**, **zero whole-canvas `<image>`**, **zero blurry `<filter>` shadows**).

### Step 4: Run Deterministic Headless DOM Audit (`audit_vector.mjs --strict`)
Render a 2x Retina PNG and execute full real-browser geometry, typography, connector, and palette checks:

```powershell
node "<SKILL>\scripts\audit_vector.mjs" "<work_dir>\figure.svg" --out "<work_dir>\figure.png" --scale 2 --json "<work_dir>\audit.json" --strict
```

**Hard Gate (`errorCount === 0`)** verifies:
- Valid XML, valid `viewBox`, opaque light canvas background, zero `<foreignObject>`, zero raster-cheat large `<image>`
- Zero forbidden serif fonts
- Zero canvas-edge overflows
- Zero container box text overflows (computed via `getBoundingClientRect()` in viewBox space across nested transforms)
- Zero text-to-text collisions
- Zero unbacked connector-through-text hits (checks `<path>`, `<line>`, and `<polyline>`)

**Warning Gate** surfaces (resolve every real issue):
- Tight horizontal card padding (`< 4px`)
- Tiny text (`< 11px`), middle-dot `·` labels, Chinese title trailing `。`
- Electric banned UI colors (`#2563EB`, `#1D4ED8`, `#0000FF`, neon hues)
- Accidental near-axis diagonal connector slants (`2°–14°` drift)
- Unhealthy canvas span coverage (`< 45%` sparse or `> 96%` cramped)

### Step 5: Mandatory 7-Point Multimodal Visual Audit & Iterative Polish Loop
Open `<work_dir>\figure.png` with `read_file` and inspect every detail at 1:1 resolution (never rubber-stamp based on `0 errors` alone):

1. **Text Fit & Kerning**: Every English and Chinese string breathes comfortably inside its card with balanced margins and crisp legibility.
2. **Connector Precision**: Arrows align cleanly to box centers/ports with `>= 16px` straight entry, zero stray diagonal drifts, zero crossings over unrelated boxes, and clean pill backing on every edge label.
3. **Hero Hierarchy**: Core mechanism visibly anchors the diagram; supporting ingress/outputs/foundation frame it cleanly without equal-width grid monotony.
4. **Micro-Visual Craft**: Internal widgets (cylinders, diff cards, trace waterfalls, switches, brand logos) look crisp, aligned, and free of decorative line-on-text collisions.
5. **Palette Harmony**: Colors stay locked to the chosen `Crisp Sapphire` or `Journal Bright` scheme — clean, luminous, and projector-safe with zero muddy haze, zero electric blue pop, and zero jarring dark solid blocks.
6. **Logical & Domain Truth**: Trace every arrow end-to-end; confirm arrow directions, code snippets, protocol states, and brand icons match the specification 100% with zero contradictions or hallucinated components.
7. **Deletion Check**: Confirm no filler text, redundant legend items, or empty dead zones remain.

**Refinement Loop Policy**:
- Complete **at least 2 targeted visual polish rounds** (each round identifying concrete spacing, alignment, micro-visual, or clarity improvements, patching `figure.svg`, re-running `audit_vector.mjs --strict`, and re-inspecting `figure.png`).
- **Zero tolerance for hard defects** (`errorCount > 0`, typos, logic/arrow errors): continue refining up to **6 rounds** if needed. Only if hard defects still remain after 6 rounds should you restructure the overall layout or split the diagram.
