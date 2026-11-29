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

### 1.2 Grounded 3-Step Dual Crisp Palettes (Publication Contrast, Zero Red-Brick Slop)
Pure white canvas (`#FFFFFF` explicit first `<rect>`). Great technical diagrams need **3 unmistakable tonal steps** so structure reads clearly from across a room: **(1) crisp `#FFFFFF` card interiors & clean light zone tints**, **(2) grounded medium-dark structural borders (`1.5–1.8px`) & stepped micro-surfaces**, and **(3) selective solid focal anchors** (Sapphire/Emerald mechanism pills and rich solid micro-visual bars). Choose **one** palette per figure and lock all hex values strictly to it.

#### Palette A: `Crisp Sapphire` (Engineering RFCs, OSS READMEs, Cloud & Distributed Systems)
| Semantic Role | Zone / Card Tint | Stepped Accent / Pill Fill | Grounded Border & Arrow | Deep Ink | Earned Solid Focal Anchor *(cool/warm bars & <=4 hero headers)* |
|---|---|---|---|---|---|
| **Neutral Slate** *(framing rails, clients, control/infra)* | `#F5F7FA` / `#FFFFFF` | `#E8EEF5` | `#52657D` *(inner `#94A3B8`)* | `#1E293B` | `#3B4B61` *(step circles only)* |
| **Sapphire Blue** *(Primary hero core & main path)* | `#F0F6FE` | `#D8E8FC` | `#1E5AA8` | `#153E75` | `#1E5AA8` *(hero pill, codec/router bars)* |
| **Pine Emerald** *(Secondary: storage, fast path, consumers)* | `#EFFAF5` | `#CEEFE0` | `#177A5A` | `#0F543D` | `#177A5A` *(fast-path pill, verified bars)* |
| **Warm Amber** *(Functional: quota, queue, cache, async bus)* | `#FEF7EC` | `#FBE7C6` | `#C27018` | `#874A0B` | `#C27018` *(micro-visual slots/bars only)* |
| **Rose Garnet** *(Signal ONLY: failover, fault, security gate)* | `#FEF2F2` *(small card only)* | `#FDE2E2` | `#C2383B` | `#8A2225` | **FORBIDDEN** *(outline, text & dashed arrow only)* |
| **Indigo Violet** *(Optional: policy/analytics if Green unused)* | `#F5F2FD` | `#E3DAF9` | `#5E43B3` | `#3E2A7A` | `#5E43B3` *(micro-visual bars only)* |

#### Palette B: `Journal Bright` (Academic Figure 1s, Conceptual Comparisons, Slides)
| Semantic Role | Zone / Card Tint | Stepped Accent / Pill Fill | Grounded Border & Arrow | Deep Ink | Earned Solid Focal Anchor *(cool/warm bars & <=4 hero headers)* |
|---|---|---|---|---|---|
| **Light Slate** *(framing panels, inputs, neutral rails)* | `#F7F8FA` / `#FFFFFF` | `#ECEFF4` | `#566578` *(inner `#94A3B8`)* | `#1E293B` | `#3D4C5E` *(step circles only)* |
| **Cerulean Cobalt** *(Primary hero method & main path)* | `#F3F8FD` | `#D9ECFA` | `#1864A8` | `#104575` | `#1864A8` *(hero pill, method bars)* |
| **Botanical Green** *(Secondary: output, positive, retrieval)* | `#F2FBF7` | `#D1F0E3` | `#16825B` | `#0E593E` | `#16825B` *(output/verified bars)* |
| **Golden Marigold** *(Functional: trainable, attention, queue)* | `#FFF9EE` | `#FDEAC7` | `#CC7712` | `#8F5008` | `#CC7712` *(micro-visual bars/slots only)* |
| **Soft Coral** *(Signal ONLY: defect, error, rejection, HITL)* | `#FFF3F2` *(small card only)* | `#FDE2E0` | `#CA3E34` | `#8F261E` | **FORBIDDEN** *(outline, text & dashed arrow only)* |
| **Orchid Purple** *(Optional: fusion/semantics if Green unused)* | `#F7F3FD` | `#E6D9FA` | `#6C46B8` | `#4A2D82` | `#6C46B8` *(micro-visual bars only)* |

### 1.3 Contrast & Restraint Laws (Grounded, Never Washed-Out, Never Patchwork)
- **Grounded Borders, Never Pale Fog**: Outer zone panels use crisp `1.5–1.8px` grounded borders (`#52657D`, `#1E5AA8`, `#177A5A`, `#C27018`), and inner module cards use clear `1.2–1.5px` strokes (`#94A3B8` or zone border hue) so hierarchy reads crisply at thumbnail size — never wash the whole canvas into faint `#CBD5E1` pastel wireframes.
- **Earned 3-Step Visual Anchors**: Give the hero engine and micro-visuals real tonal weight — allow `2–4` crisp solid Sapphire/Emerald focal headers (`<= 24px` tall, e.g., `Active Pod`, `Zero-Copy Fast Path`, `Canonical IR Codec`) plus rich solid stepped fills inside micro-visuals (token buckets, health bars, partition logs, waterfall spans). Keep routine metadata pills (`Deploy ×4`, `POST/GET`, `Follower P1`) in soft **Stepped Accent Pill Fill + Deep Ink** so stickers never swarm the diagram.
- **Surgical Ban on Real Offenders Only**:
  - **Zero wide solid Red or Amber bricks**: Never draw wide solid white-text bars in Red (`> 56px`) or full-width solid Amber (`> 110px`), and never paint large panels in heavy pink or muddy peach. Keep Red strictly to crisp outlines, text ink, dashed failover arrows, and small subtle cards (`Auto Failover Chain`).
  - **No 4–5 Color Rainbow Columns & No Cross-Hue Nesting**: Outer zones use Neutral Slate + Primary Blue + at most `1–2` functional hues (e.g., Green + small Warm Amber accent). Never assign 4–5 different chromatic hues to outer columns, never nest a vividly different chromatic card inside another chromatic zone, and never draw thick `36px` solid colored outer-column header banners.
  - **Zero Electric Slop**: Never use electric UI blues (`#2563EB`, `#1D4ED8`, `#0000FF`), neon hues, rainbow gradients, heavy blurry shadows, or thick decorative left-edge bars.

---

## 2. Spatial Topology Diversity & Structural Composition

### 2.1 Pick Topology by Physical System Nature (Break the "Left-Center-Right-Bottom" Rut!)
Never force every architecture into the same Left → Center → Right + Bottom cookie-cutter grid. Match the canvas geometry to how the system **actually works**:

| System Nature | Spatial Topology to Choose | Concrete Example |
|---|---|---|
| **Iterative Cognitive / Control Feedback Loop** | **Central Cyclic Loop + Peripheral Satellites** (`agent-cognitive-loop`) — dominant central `Plan → Gate → Act → Reflect` closed ring (`~50%` area) with top task entry, flanking tool/guardrail docks, and bottom memory strip | AI Agent / ReAct workflow, RL policy iteration, closed-loop control |
| **Distributed Cluster with Separate Control & Data Planes** | **Top-Down Horizontal Planes** (`eng-cluster-control-data`) — Row 1: upstream writers / ingress; Row 2 (wide hero): horizontal multi-node cluster (`Broker 1 | Broker 2 | Broker 3`) with cross-node replication arcs; Row 3: split Control Quorum & Downstream Consumers | Apache Kafka KRaft cluster, K8s cluster, Raft/distributed DB |
| **Multi-Tier Enterprise Platform / Defense-in-Depth** | **Top-Down Layered Stack** (`eng-layered-platform`) — clean horizontal bands from edge access through compute/orchestration down to shared storage & observability | SaaS backend platform, OS/sandbox security stack |
| **Macro Mechanism + Internal Breakout** | **Macro-Micro Zoom** (`acad-macro-micro-zoom`) — compact overview on one side expanding via dashed zoom callouts into a detailed internal cutaway | Transformer block, attention/gating architecture |
| **Before/After or Hot/Cold Split** | **Parallel Dual-Track / Delta** (`eng-architecture-delta`, `acad-conceptual-contrast`) — stacked or side-by-side synchronized tracks highlighting deltas | Migration RFC, CQRS, conceptual paradigm comparison |
| **Strict Unidirectional Request / Streaming Pipeline** | **Asymmetric Left-to-Right Pipeline** (`eng-gateway-tiered`, `eng-event-streaming`) — **use ONLY when the system truly flows strictly left-to-right** | LLM API gateway, CDC ETL medallion lakehouse |

### 2.2 Deletion, Nesting Cap & Visual Shape Variety
Before placing boxes, challenge every element:
- **Max 2 Nesting Levels**: Outer Zone → Inner Module Card (never 3-level Russian dolls).
- **Shape Contrast Over Cookie-Cutter Card Cloning**: Never stamp the exact same rounded white card + grey top strip onto all 15 items on the canvas! Mix distinct visual silhouettes by role: stacked offset silhouettes for stateless pods, diamond gates for routing decisions, cylinders for persistent stores, horizontal slot strips for buffers/partitions, compact icon lists for clients/tools, and rich solid-bar widgets for metrics/waterfalls.
- **Zero Disconnected Islands**: Every component must connect via real flow or sit inside an explicitly connected group — never leave floating unattached boxes or terminate arrows lazily on outer zone frames instead of real target cards.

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
- **Lightweight Card Header Bar (Selective, Not Stamped Everywhere)**: On multi-attribute service/deployment cards that carry metadata pills (`Deploy ×4`, `CORE`, `:8081`), dock those pills cleanly inside a crisp `28–30px` top strip (`#F1F5F9` neutral / `#E4EFFC` hero + `1px` bottom divider) separated from the card title and body below. Do **not** clone this top strip onto simple inputs, tools, or memory cards (let card silhouettes vary naturally across the diagram!), and never draw heavy `36px` colored banners across outer zone columns.

Wrap decorative schematic/chart groups in `<g data-role="micro-visual">` so `audit_vector.mjs` exempts their internal geometric strokes from architectural connector checks while still auditing all text overlaps inside them. Mark stacked replica backdrop cards with `data-role="silhouette"` and Macro-Micro zoom callouts with `data-role="zoom-callout"`.

- **Official Brand Logo Tile & Tinted UI Glyphs**: Clean `28–32px` `#FFFFFF` tile (`rx="6"`, `#CBD5E1` border) holding an authentic brand SVG (`20–24px` crisp size, never shrunk to unreadable `14px` dots). For monochrome Lucide UI glyphs, pass `#RRGGBB` tinting via `brand_icons.py` (`lucide/shield#1E5AA8`) so icons harmonize with the palette instead of rendering pitch-black.
- **Stacked Replicas**: 1–2 offset silhouette cards (`dx=+6, dy=-6`, `data-role="silhouette"`) behind a stateless service card.
- **Database / Ledger Cylinder**: Top ellipse + body + bottom arc (avoid horizontal strokes crossing label text).
- **Tensor / Embedding / Attention Glyphs**: Vertical vector bar strips for embeddings, stacked translucent planes for feature layers, or compact `3×4` / `4×4` matrices in 2–3 calm tonal steps — draw the mechanism instead of writing grey prose.
- **Code Diff / Rule Snippet Card**: Soft tinted rows (`#FDF0F0` minus, `#EFFAF5` plus) with 1-line rules.
- **Trace Waterfall / Health / Partition Slot Bars (Rich Solid Contrast)**: Use **solid filled bars** in Sapphire (`#1E5AA8`), Emerald (`#177A5A`), and stepped Warm Amber (`#C27018` → `#D99346` → `#E8B87D`) inside `<g data-role="micro-visual">` so gauges, token buckets, partition offset queues, and trace waterfalls look punchy and legible — never faint translucent outlines.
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
- Electric UI colors, jarring red/amber solid bricks, excessive solid sticker sprawl (`> 5` wide solid bars outside micro-visuals), heavy pink/peach large panels, outer-zone chromatic overload (`>= 4` hue families), meta-label / raw ASCII `->` leaks
- Accidental near-axis connector slants (`1.5°–14°`) and unhealthy canvas span (`< 45%` or `> 96%`)

### Step 5: Mandatory 7-Point Multimodal Visual Audit & Iterative Polish Loop
Open `<work_dir>\figure.png` with `read_file` at 1:1 resolution and audit:
1. **3-Step Tonal Depth & Restraint**: Grounded crisp borders, vibrant solid micro-visual bars, and `2–4` earned cool focal anchors give unmistakable depth — zero washed-out pastel fog, zero screaming red bricks, zero 4–5 color rainbow walls, and zero cross-hue nested boxes.
2. **Spatial Variety & Copy Restraint**: Topology genuinely fits the system (not a reflex Left-Center-Right grid), card silhouettes vary naturally by role, zero redundant grey prose lines, legible even at 50% width or in grayscale.
3. **Topology & Connector Precision**: Zero floating disconnected cards, arrows terminate directly at actual target cards (not outer zone frames), `>= 16px` straight entry, separated parallel tracks, pill-backed edge labels.
4. **Hero Focus**: Core engine commands `40–55%` visual authority instead of an equal-width vertical spreadsheet.
5. **Micro-Visual & Brand Clarity**: Official brand logos (`>= 20px`) are crisp and unclipped; inline micro-visuals reinforce comprehension without visual clutter.
6. **Domain Truth**: Every protocol, equation, symbol, and data point matches the user's specification with zero fabrication or leaked meta-labels.
7. **Deletion Pass**: Trim redundant boxes, filler subtitles, or empty dead zones.

Complete **at least 2 targeted visual polish rounds** (re-running Step 4 each round). Hard defects have zero tolerance up to **6 rounds** before restructuring.
