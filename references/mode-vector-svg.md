# Mode 1: Publication-Grade Pure Vector SVG Engine (Primary Default)

Self-contained handbook for producing publication-quality editable vector diagrams (`.svg` + 2x `.png`) across academic method figures, open-source README architectures, engineering RFCs, and analytical diagrams. Read this file end-to-end when Mode 1 is selected; all aesthetic rules, color hierarchy, geometry constraints, micro-visual blueprints, and verification gates live here.

---

## 1. Visual Design System (Self-Contained Ground Truth)

### 1.1 Sans-Serif Typography (Strict Rule)
Every `<text>` element must inherit or explicitly declare:
```
'Inter', 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif
```
- **Forbidden**: Any serif typeface (`Times New Roman`, `Georgia`, `Cambria`, `SimSun`, `Songti`, Computer Modern, generic `serif`).
- **Role Type Scale & Viewport Presets**:
  - **Canvas Presets**: Double-column academic paper `1600×780–940` (`>= 11.5px` floor), single-column academic paper `840×540–680` (`>= 13px` floor), GitHub README / RFC `1600×880–960` (`>= 12px` floor), 16:9 slide `1600×900` (`>= 13px` floor).
  - Main figure title: `23–26px`, weight `700`, `#0F172A` (never end Chinese titles with `。`)
  - Optional subtitle: `13px`, weight `400`, `#475569` — **omit if the title is already self-explanatory**; otherwise cap at 1 terse scope phrase (`<= 22` ZH chars / `<= 12` EN words; never leak palette names, mode labels, or raw ASCII `->`)
  - Outer panel header: `15.5–17px`, weight `700`, `#0F172A` (set directly on the clean panel surface — never draw heavy `36px` colored header bands across outer zone columns)
  - Inner module title: `13.5–14.5px`, weight `700`, `#0F172A`
  - Optional caption line: `12px`, weight `400–500`, `#475569`
  - Edge labels / soft pills: `11.5–12px`, weight `600` (hard floor `11px`; for math subscripts use `13–13.5px` base + `11px` subscript)
- **Strict Copy Budget (Visual-First, Zero Grey Filler)**:
  - **1-Caption Rule**: Inside each module card, use **Module Name + at most 1 ultra-short role/tech phrase** (`<= 12` ZH chars or `<= 6` EN words). Never stack `2–3` grey descriptive lines, never write explanatory full sentences inside boxes, never tack repetitive slogan footers onto cards, and never list env vars/routes/dependencies as grey text inside a card when outgoing arrows already show them.
  - **Whole-Figure Density Cap**: Keep total copy lean (`<= 900–1000` CJK-equivalent chars on a `1600×920` canvas). Replace explanatory sentences with visual glyphs (cylinders, embedding bars, waveforms, gates) and move long audit notes out of the canvas into the text summary.
  - **Clean Punctuation**: No middle-dot `·` concatenation in prose/labels (SI compound units like `Ω·cm²` or `Ω cm²` are exempt).

### 1.2 Neutral-First Dual Crisp Palettes (3-Tier Hierarchy)
Pure white canvas (`#FFFFFF` explicit first `<rect>`). Both palettes follow a strict **60–70% Neutral Base / 20–30% Structural Accent / ≤10% Signal Accent** distribution so the viewer's eye locks effortlessly onto the core architecture instead of fighting patchwork color blocks. Choose **one** palette per figure and lock all hex values strictly to it.

#### Palette A: `Crisp Sapphire` (Engineering RFCs, OSS READMEs, Multi-Service Systems)
| Tier & Semantic Role | Panel / Card Surface | Soft Container Border | Crisp Accent & Arrow | Soft Pill Fill | Deep Ink |
|---|---|---|---|---|---|
| **Tier 1 · Neutral Slate** *(60–70%: outer zones, infra, clients, secondary rails)* | `#F8FAFC` / `#FFFFFF` | `#CBD5E1` | `#52657D` | `#F1F5F9` | `#1E293B` |
| **Tier 2 · Sapphire Blue** *(Primary hero engine & main data path)* | `#F0F6FE` | `#9BBCE3` | `#1E5AA8` | `#E4EFFC` | `#153E75` |
| **Tier 2 · Pine Emerald** *(Optional secondary zone: durable storage / verified path)* | `#EFFAF5` | `#97CCB7` | `#177A5A` | `#DFF4EA` | `#0F543D` |
| **Tier 2 · Indigo Violet** *(Optional secondary zone: sandbox / policy / analytics)* | `#F6F3FD` | `#BDB0E6` | `#5E43B3` | `#EAE4FA` | `#3E2A7A` |
| **Tier 3 · Warm Amber** *(Signal only: queue / cache / retry / trainable accent)* | *Use `#FFFFFF` card* | `#E2BA86` | `#C27018` | `#FDF2E1` | `#874A0B` |
| **Tier 3 · Rose Garnet** *(Signal only: fault / reject / security fence / alert)* | *Use `#FFFFFF` card* | `#E5A9AC` | `#B83B3E` | `#FDF0F0` | `#8A2225` |

#### Palette B: `Journal Bright` (Academic Figure 1s, Conceptual Comparisons, Slides)
| Tier & Semantic Role | Panel / Card Surface | Soft Container Border | Crisp Accent & Arrow | Soft Pill Fill | Deep Ink |
|---|---|---|---|---|---|
| **Tier 1 · Light Slate** *(60–70%: framing panels, inputs, neutral rails)* | `#F8FAFC` / `#FFFFFF` | `#CBD5E1` | `#566578` | `#F1F5F9` | `#1E293B` |
| **Tier 2 · Cerulean Cobalt** *(Primary hero method & main path)* | `#F3F8FD` | `#9BC0E3` | `#1864A8` | `#E5F1FB` | `#104575` |
| **Tier 2 · Botanical Green** *(Optional secondary zone: output / positive / verified)* | `#F2FBF7` | `#96CEB8` | `#16825B` | `#E0F5EC` | `#0E593E` |
| **Tier 2 · Orchid Purple** *(Optional secondary zone: fusion / semantics / auxiliary)* | `#F7F4FD` | `#C1B1E8` | `#6C46B8` | `#ECE5FB` | `#4A2D82` |
| **Tier 3 · Golden Marigold** *(Signal only: trainable / queue / attention highlight)* | *Use `#FFFFFF` card* | `#E4BE86` | `#CC7712` | `#FEF3DF` | `#8F5008` |
| **Tier 3 · Soft Coral** *(Signal only: error / ablation loss / defect / rejection)* | *Use `#FFFFFF` card* | `#E8ADA8` | `#BE4239` | `#FDF1F0` | `#8F261E` |

### 1.3 Visual Restraint Laws (Preventing Patchwork & Jarring Color Blocks)
- **Neutral-First Allocation**: Keep surrounding zones and supporting rails in Tier 1 Neutral (`#F8FAFC` surface, `#CBD5E1` soft border, `#FFFFFF` inner cards). Highlight the **hero core** in Tier 2 Primary Blue, and introduce at most **1** additional Tier 2 hue across the rest of the figure. Never assign every column a different chromatic hue.
- **No Cross-Hue Nesting**: Inside a chromatic outer zone (e.g., Blue or Violet), inner cards stay crisp `#FFFFFF` with neutral or same-family soft borders. Never drop a brightly bordered red/green/purple card inside a differently colored outer container.
- **Soft Pills Over Solid Bricks**: Use **Soft Pill Fill + Deep Ink** (with a subtle matching border) for all status tags, HTTP methods, deployment counts, stage pills, and conclusions (`Deploy ×4`, `HOT PATH`, `VERIFIED`, `REFUTED`, `FROZEN PRIOR`, `POST`). Reserve saturated solid white-text fills strictly for tiny micro-markers (`<= 48×22px`, e.g., step circles `1/2/3` or 2–4 char keys `PK`/`FK`/`P0`) — and never render wide solid bars in Amber or Red.
- **Soft Borders, Sharp Arrows**: Outer zones and routine cards use the **Soft Container Border** column (`1.2–1.5px`); reserve **Crisp Accent & Arrow** (`1.6–2.0px`) for directed connectors, the single hero card emphasis border, and data lines.
- **Zero Slop Surfaces**: Never use electric UI blues (`#2563EB`, `#1D4ED8`, `#0000FF`), neon hues, rainbow gradients, heavy blurry shadows, thick decorative left-edge accent strips, or heavy `36px` solid-colored panel header bands.

---

## 2. Structural Composition & Topology Principles

### 2.1 Deletion, Nesting Cap & Signal-First Layout
Before placing boxes, challenge every element:
- **Max 2 Nesting Levels**: Outer Zone → Inner Module Card (never 3-level box-in-box-in-box Russian dolls; flatten sub-items into clean inline rows or a compact micro-visual).
- **Avoid Vertical Spreadsheets**: Never stack `> 4` narrow boxes inside a single vertical column; use asymmetric hero proportions (`40–55%` area for the core mechanism) and balanced breathing room.
- **Zero Disconnected Islands**: Every architectural component must connect via real data/control flow or sit inside an explicitly connected group — never leave floating unattached boxes or terminate an arrow lazily on an outer zone frame instead of its real target card.

### 2.2 Six Hard Connector & Geometry Laws
1. **4px Spatial Grid**: Align panel origins, card dimensions, gutters (`20–28px`), and inner paddings (`12–16px`) on multiples of `4px`.
2. **Layer Order (Connectors Behind Cards)**: Paint background canvas → outer zone panels → connector strokes → inner module cards → pill-backed edge labels → text.
3. **Deliberate Routing**: Straight horizontal/vertical spines for primary backbones, rounded orthogonal elbows (`Q` radius `8px`) for multi-tier topologies, and smooth cubic Beziers (`C`) for fan-in/fan-out or feedback loops. Never draw accidental near-axis slants (`1.5°–14°`) or glue parallel tracks within `< 8px`.
4. **Uniform Multi-Port Spacing**: When `N` edges enter or leave one face of length `L`, space ports evenly at `L * k / (N + 1)` with `>= 14px` separation and `>= 16px` straight entry before arrowheads.
5. **Zero Unbacked Text Crossings**: Never route a connector across an unrelated box or bare text. Every edge label sits on an opaque pill (`<rect rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.9"/>`).
6. **Conservative Text Width Budgeting**: Reserve `>= 14px` horizontal padding inside cards. Estimate width conservatively: `fontSize * 1.08` per CJK character and `fontSize * 0.62` per Latin character.

### 2.3 Domain Adaptation
- **Academic Paper (`academic-paper`)**: Numbered headers `(a)(b)(c)`, Macro-Micro zoom callouts, calm Blue (frozen/prior) vs subtle Amber accent (trainable), crisp math typography (`13.5px` base + `11px` subscripts), and user-supplied compact result insets only.
- **Open-Source README (`open-source-readme`)**: `>= 12px` body text for 900px GitHub viewport legibility, 1:1 component fidelity, genuine official brand SVG logos (`>= 20–24px`) via `scripts/brand_icons.py`, zero academic filler.
- **Company Engineering RFC (`engineering-rfc`)**: Unambiguous state transitions, explicit protocols/keys/locks (`FOR UPDATE`, `TTL`, `RPO = 0`), clear failover/rollback paths, and zero decorative clutter.

---

## 3. Card Anatomy, Shape Grammar & High-Signal Micro-Visuals

Let **shape and structure carry semantics** so cards stay uncluttered without grey explanatory prose:
- **Shape Semantics Grammar**: Rounded cards (`rx="8"`) = active processes, models, or services; cylinders or sharp-edged data chips = persistent stores, tensors, or static artifacts; dashed frames = logical/trust/cluster boundaries; solid arrows = primary data flow; dashed arrows = async replication, retry, or feedback loops.
- **Lightweight Card Header Bar (Recommended for Structured Component Cards)**: On engineering services, agents, or multi-attribute modules, dock metadata pills (`Deploy ×4`, `CORE`, `:8081`, `Frozen`) inside a crisp `28–30px` top strip matching the card's upper corner radius with an ultra-light tint (`#F4F7FA` on neutral cards, `#EBF3FD` on the single hero card) and a `1px` bottom hairline divider (`#E2E8F0` / `#C9DDF4`). This keeps metadata neatly separated from the card title and body below — strictly reserved for individual module cards (never thick colored banners on outer zone columns, and never holding wide solid dark bricks).

Wrap decorative schematic/chart groups in `<g data-role="micro-visual">` so `audit_vector.mjs` exempts their internal geometric strokes from architectural connector checks while still auditing all text overlaps inside them. Mark stacked replica backdrop cards with `data-role="silhouette"` and Macro-Micro zoom callouts with `data-role="zoom-callout"`.

- **Official Brand Logo Tile & Tinted UI Glyphs**: Clean `28–32px` `#FFFFFF` tile (`rx="6"`, `#CBD5E1` border) holding an authentic brand SVG (`20–24px` crisp size, never shrunk to unreadable `14px` dots). For monochrome Lucide UI glyphs, pass `#RRGGBB` tinting via `brand_icons.py` (`lucide/shield#1E5AA8`) so icons harmonize with the palette instead of rendering pitch-black.
- **Stacked Replicas**: 1–2 offset silhouette cards (`dx=+6, dy=-6`, `data-role="silhouette"`) behind a stateless service card.
- **Database / Ledger Cylinder**: Top ellipse + body + bottom arc (avoid horizontal strokes crossing label text).
- **Tensor / Embedding / Attention Glyphs**: Vertical vector bar strips for embeddings, stacked translucent planes for feature layers, or compact `3×4` / `4×4` matrices in 2–3 calm tonal steps — draw the mechanism instead of writing grey prose.
- **Code Diff / Rule Snippet Card**: Soft tinted rows (`#FDF0F0` minus, `#EFFAF5` plus) with 1-line rules.
- **Trace Waterfall / Threshold Bar**: Lightweight horizontal timeline bars in calm muted tones with a clean vertical threshold dashed line.
- **Circuit Breaker / Gate Schematic**: Inline vector toggle (`○─/─○`) or compact `σ` / `⊕` operator circle.

---

## 4. Mandatory 5-Step Execution Workflow

### Step 1: Select Layout Archetype & Plan Contract
Run the offline archetype selector (accepts `--domain auto | academic | engineering | analytical` as well as audience aliases like `engineering-rfc` / `academic-paper` / `open-source-readme`):

```powershell
uv run --no-project python "<SKILL>\scripts\select_archetype.py" --query "<topic keywords in EN or ZH>" --domain auto --top 3 --json-out "<work_dir>\archetypes.json"
```

Write `<work_dir>\contract.json` defining `canvas`, `audience`, `palette` (`"crisp-sapphire"` or `"journal-bright"`), `zones` (explicit neutral vs primary/secondary hue allocation), `microVisuals`, and `brandIcons`.

### Step 2: Fetch Genuine Brand Marks (When Named Tech/Cloud Brands Appear)
Fetch official SVG logos via `scripts/brand_icons.py` (automatically normalizes missing `viewBox` attributes and merges cleanly into `manifest.json`; add `--no-global-cache` for isolated runs):

```powershell
uv run --no-project python "<SKILL>\scripts\brand_icons.py" --out "<work_dir>\icons" redis postgresql kafka flink iceberg minio kubernetes
```

Place `<image x="..." y="..." width="24" height="24" href="{{ICON_redis}}"/>` placeholders in a clean template (`figure.src.svg`), copy to `figure.svg`, and run `--inject`:

```powershell
uv run --no-project python "<SKILL>\scripts\brand_icons.py" --out "<work_dir>\icons" --inject "<work_dir>\figure.svg"
```

Check `wide_wordmark` in `manifest.json` so wide horizontal logos get appropriately wider `<image>` boxes. Keep every trademark in its original official colors.

### Step 3: Author Valid Pure-XML Editable SVG (`figure.svg`)
Write strict XML 1.0 `<work_dir>\figure.svg`:
- Explicit `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 W H" width="W" height="H" role="img" aria-labelledby="fig-title fig-desc">` with `<title>` and `<desc>`.
- Never put `--` inside XML comments (`<!-- ... -->`) and always escape `&` (`&amp;`), `<` (`&lt;`), `>` (`&gt;`) inside text/attributes.
- Explicit full-canvas white `<rect x="0" y="0" width="W" height="H" fill="#FFFFFF"/>` right after `<defs>`.
- Pure native `<text>` / `<tspan>` only (**zero `<foreignObject>`**, **zero whole-canvas `<image>`**, **zero blurry `<filter>` shadows**).

### Step 4: Run Strict XML + Headless DOM Audit (`audit_vector.mjs --strict`)
```powershell
node "<SKILL>\scripts\audit_vector.mjs" "<work_dir>\figure.svg" --out "<work_dir>\figure.png" --scale 2 --json "<work_dir>\audit.json" --strict
```

**Hard Gate (`errorCount === 0`)**:
- Strict XML 1.0 parsing (`DOMParser('image/svg+xml')` catches broken comments, unescaped `&`/`<`, invalid markup)
- Valid positive `viewBox`, opaque light canvas `<rect>`, zero `<foreignObject>`, zero Mode 1 raster cheats
- Zero forbidden serif fonts
- Zero canvas-edge overflows and zero box overflows (including negative side padding `< -1px`)
- Zero text-to-text overlaps
- Zero unbacked connector-through-text hits across `<path>`, `<line>`, `<polyline>`

**Quality & Visual-Restraint Warnings** (resolve every real issue):
- Tight horizontal card padding (`-1px` to `4px`), tiny fonts (`< 11px`), prose middle-dot `·`, Chinese title trailing `。`
- Verbose body prose (`> 26` CJK-eq chars on a body line), verbose subtitle, or high whole-figure copy density (`> 1050` CJK-eq chars)
- Electric UI colors, wide saturated solid bricks (`> 56×16px`), heavy amber/red panel fills, chromatic overload (`>= 4` distinct hue families on large containers), meta-label / raw ASCII `->` leaks
- Accidental near-axis connector slants (`1.5°–14°`) and unhealthy canvas span (`< 45%` or `> 96%`)

### Step 5: Mandatory 7-Point Multimodal Visual Audit & Iterative Polish Loop
Open `<work_dir>\figure.png` with `read_file` at 1:1 resolution and audit:
1. **Color Calmness & Hierarchy**: Canvas feels crisp, airy, and neutral-first — zero loud solid red/amber bricks, zero rainbow column walls, zero cross-hue nested boxes, zero thick colored outer-zone bands.
2. **Copy Restraint & Card Craft**: Zero redundant grey prose lines or repeated arrow info; clean Card Header Bars where metadata badges appear; legible even when scaled down to 50% column/README width or printed in grayscale.
3. **Topology & Connector Precision**: Zero floating disconnected cards, arrows terminate directly at actual target cards (not outer zone frames), `>= 16px` straight entry, separated parallel tracks, pill-backed edge labels.
4. **Hero Focus**: Core engine commands `40–55%` visual authority instead of an equal-width vertical spreadsheet.
5. **Micro-Visual & Brand Clarity**: Official brand logos (`>= 20px`) are crisp and unclipped; inline micro-visuals reinforce comprehension without visual clutter.
6. **Domain Truth**: Every protocol, equation, symbol, and data point matches the user's specification with zero fabrication or leaked meta-labels.
7. **Deletion Pass**: Trim redundant boxes, filler subtitles, or empty dead zones.

Complete **at least 2 targeted visual polish rounds** (re-running Step 4 each round). Hard defects have zero tolerance up to **6 rounds** before restructuring.
