# Mode 4: Source Topology Extraction, Legacy Diagram Upgrade & On-Demand Draw.io Bridge

Self-contained handbook for two high-value engineering workflows:
1. **SVG Redraw (Default Output: Publication SVG + 2x PNG)**: Parse real local artifacts — SQL DDL, Kubernetes YAML, Docker Compose, OpenAPI JSON/YAML, Mermaid blocks (`.mmd`/`.md`), or legacy `.drawio` files — into a ground-truth `topology.json`, then redraw cleanly as a neutral-first publication SVG with an explicit **Fidelity Ledger**.
2. **Draw.io Export (On-Demand Collaboration)**: Only when the user explicitly requests an editable `.drawio` file (e.g., for teammates who drag-edit in diagrams.net), compile the normalized topology into clean group-aware `.drawio` XML, validate zero structural/container-overlap/node-occlusion/shared-port defects, and inspect the blocking PNG export.

---

## 1. Core Principles (Self-Contained)

1. **Extract First, Never Hallucinate**: Every service, database table, Kubernetes workload, OpenAPI route, or dependency must come from `extract_topology.py` (plus targeted code reading where runtime calls live in application code). Whenever cross-source gaps exist (e.g., an OpenAPI endpoint missing an Ingress rule), annotate the discrepancy transparently rather than inventing fake edges.
2. **Redraw, Never Blind-Convert**: When upgrading a legacy `.drawio` or Mermaid diagram, discard its ugly coordinates, cramped routing, and harsh theme. Keep **100% of its semantic content** and re-author crisp layout geometry using our neutral-first palettes.
3. **Mandatory Fidelity Ledger**: Report a concise **Fidelity Ledger** comparing source elements vs rendered diagram elements (listing any intentionally grouped, summarized, or cross-source-divergent items).
4. **Universal Neutral-First Visual Baseline**:
   - Sans-serif only: `'Inter', 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif` (zero serif).
   - Pure `#FFFFFF` canvas with **60–70% Neutral Slate base** (`#F8FAFC`, soft border `#CBD5E1`, `#FFFFFF` inner cards) + **1 Primary Blue accent** + **at most 1 Secondary hue** + restricted Amber/Red signal accents only (`emit_drawio.py --theme sapphire|journal`):
     - `Crisp Sapphire` (default for infra/engineering): Primary Sapphire `#1E5AA8` (`#F0F6FE`, soft border `#9BBCE3`), Secondary Emerald `#177A5A` (`#EFFAF5`, `#97CCB7`) or Indigo `#5E43B3` (`#F6F3FD`, `#BDB0E6`), Signals Amber `#C27018` & Rose Garnet `#B83B3E`.
     - `Journal Bright` (lighter academic/doc feel): Primary Cerulean `#1864A8` (`#F3F8FD`, `#9BC0E3`), Secondary Botanical Green `#16825B` (`#F2FBF7`, `#96CEB8`) or Orchid `#6C46B8` (`#F7F4FD`, `#C1B1E8`), Signals Marigold `#CC7712` & Soft Coral `#BE4239`.
   - **No Solid Sticker Overload & Clean Card Header Bars**: Use a lightweight `28–30px` top Card Header Bar (`#F4F7FA` neutral / `#EBF3FD` hero + `1px` bottom divider) with soft tinted pills (`Deploy ×N`, `StatefulSet ×N`, `:port`) to separate component metadata cleanly from the service title and body. Reserve solid white-text fills strictly for tiny `<= 48×22px` badges (never wide solid red/amber bars), and never nest vividly cross-colored cards inside another chromatic container.
   - **Zero Redundant Grey Filler**: Show component name + at most 1 ultra-short role/version tag (`<= 12` ZH chars / `<= 6` EN words); never repeat env vars, routes, or CLI flags as grey lines inside cards when arrows already display them, and keep cross-source audit explanations in the Fidelity Ledger rather than stuffing multi-sentence paragraphs onto the canvas.

---

## 2. SVG Redraw Workflow: Source Extraction / Legacy Upgrade → Publication SVG (Default)

### Step 1: Parse Source into Ground-Truth `topology.json`
Run `scripts/extract_topology.py` on the supplied file or directory (auto-detects `.sql`, Kubernetes `.yaml`/`.yml`, `docker-compose*.yml`, OpenAPI `.json`/`.yaml`, `.mmd`/`.md` Mermaid fences, and `.drawio`/`.xml`, reconciles shared service names across multi-file directories, preserves parse warnings, and emits cross-source `diagnostics` such as missing Ingress routes or single-replica stateful workloads):

```powershell
uv run --no-project python "<SKILL>\scripts\extract_topology.py" "<source_path>" --out "<work_dir>\topology.json"
```

Inspect `<work_dir>\topology.json` (`nodes`, `groups`, `edges`, `source_type`, `warnings`). If multiple manifest types exist in one directory (e.g., K8s + OpenAPI + Mermaid), reconcile shared service names and verify any cross-source gaps against the raw files.

### Step 2: Decide Abstraction Level & Fidelity Budget
- **`<= 18` nodes**: Render all components faithfully with explicit domain grouping, clean micro-visuals (SQL PK/FK/UK cards for ERD, cylinders for stateful datastores), and genuine official brand SVG logos (`>= 20–24px`) via `scripts/brand_icons.py`.
- **`> 18` nodes**: Group low-level helper nodes into clean domain containers or split into `Overview + Detail` rather than creating unreadable spaghetti, and log every grouping in the **Fidelity Ledger**.

### Step 3: Author Publication-Grade SVG (`figure.svg`)
Follow crisp pure-XML SVG engineering rules:
- Valid XML 1.0 (never put `--` inside comments; escape `&`/`<`/`>`), explicit `viewBox="0 0 W H"` + pure white `#FFFFFF` background `<rect>`.
- Fetch real brand SVG icons via `uv run --no-project python "<SKILL>\scripts\brand_icons.py" --out "<work_dir>\icons" <slugs...>` and inject with `--inject "<work_dir>\figure.svg"` (add `--no-global-cache` when isolating outputs).
- Apply 4px grid alignment, asymmetric hero weight on the core hub/service, neutral-first containers (max 2 nesting levels), connectors layered behind boxes and routed directly to target cards, uniform multi-port spacing (`>= 14px`), and white pill backing behind every edge label.

### Step 4: Strict XML + Headless DOM Audit + 1:1 Visual Polish Loop
```powershell
node "<SKILL>\scripts\audit_vector.mjs" "<work_dir>\figure.svg" --out "<work_dir>\figure.png" --scale 2 --json "<work_dir>\audit.json" --strict
```

Open `<work_dir>\figure.png` with `read_file` and verify:
1. Every node, replica count, port, endpoint, and edge matches `topology.json` (plus documented groupings/gaps in the Fidelity Ledger) with zero hallucinated services or wrong directions.
2. Zero XML errors, zero text overflow, zero label overlap, zero connector-through-text, zero serif fonts, zero disconnected islands.
3. Calm neutral-first palette hierarchy (zero solid sticker wall, zero cross-hue nested boxes), crisp `>= 20px` brand logos, and balanced whitespace.

Complete **at least 2 targeted polish rounds** (hard defects zero tolerance, up to **6 rounds** before restructuring).

---

## 3. Draw.io Export Workflow: On-Demand Editable `.drawio` Deliverable

Trigger Draw.io Export **only** when the user explicitly requests an editable `.drawio` file.

### Step 1: Prepare Normalized `topology.json`
Use the verified `<work_dir>\topology.json` with explicit semantic `kind` (`service`, `core`, `database`, `cache`, `queue`, `gateway`, `external`, `decision`), `group` assignment, concise `label`, optional short `role` (2–5 words), and `edges` (`from`, `to`, `label`, `style`: `solid|dashed`).

### Step 2: Compile Group-Aware Native `.drawio` XML (`emit_drawio.py`)
```powershell
uv run --no-project python "<SKILL>\scripts\emit_drawio.py" "<work_dir>\topology.json" --out "<work_dir>\diagram.drawio" --title "<Diagram Title>" --theme sapphire
```

`emit_drawio.py` compiles standard `mxGraphModel` XML with:
- Group-aware super-graph layering so sibling containers never overlap or swallow member nodes, and compact internal sub-grids keeping balanced aspect ratios
- Calm neutral-first `Crisp Sapphire` (`--theme sapphire`) or `Journal Bright` (`--theme journal`) styling
- Native `shape=cylinder3` for databases/caches, `rhombus` for decisions, nested parent-child containers (`parent="grp_<id>"`)
- Distributed `exitX/exitY/entryX/entryY` ports across multi-edge faces and crisp sans-serif typography (`fontFamily=Inter, PingFang SC, Microsoft YaHei, Arial`)

Refine coordinates or explicit `<Array as="points">` waypoints directly in `<work_dir>\diagram.drawio` whenever bespoke asymmetric placement improves clarity.

### Step 3: Deterministic `.drawio` Structural Audit (`audit_drawio.py --strict`)
```powershell
uv run --no-project python "<SKILL>\scripts\audit_drawio.py" "<work_dir>\diagram.drawio" --json-out "<work_dir>\drawio_audit.json" --strict
```

Hard gate (`errorCount === 0`, `warningCount === 0` target):
- Valid XML & unique cell IDs (never reusing reserved `0` or `1`)
- Every edge has `<mxGeometry relative="1" as="geometry"/>` and valid existing source/target IDs
- Zero leaf vertex overlaps, **zero sibling container overlaps**, and **zero non-ancestor container occlusion of member nodes**
- Zero colliding shared `(exitX, exitY)` / `(entryX, entryY)` ports on the same node face
- Zero over-stretched flat brick ratios (`w/h > 4.5`), zero prose-bloated labels (`> 95` chars), and zero serif fonts

### Step 4: Blocking PNG Render & 6-Point Visual Inspection Loop
Export a draft PNG (without `-e` and **never** `-t` transparent on light diagrams!) using the local draw.io binary (set `DRAWIO_BIN` if installed in a non-default location):

```powershell
uv run --no-project python "<SKILL>\scripts\audit_drawio.py" "<work_dir>\diagram.drawio" --render-png "<work_dir>\diagram.png" --width 2000 --strict
```

Open `<work_dir>\diagram.png` with `read_file` and verify the 6-point checklist:
1. Straight lines & zero micro-jogs / crooked ports
2. Arrowheads have `>= 20px` straight entry & separated multi-edge ports
3. Edge labels never touch borders, bends, or neighbor boxes
4. Balanced card and canvas aspect ratios (no giant 5:1 flat ribbons)
5. Concise component names + short role tags only (zero prose / CLI flags)
6. Calm neutral-first `Crisp Sapphire` / `Journal Bright` palette & 100% topology fidelity

Complete **at least 2 targeted polish rounds** on `diagram.drawio` (re-running `audit_drawio.py --render-png --strict` each round; zero tolerance for hard defects up to **6 rounds** before restructuring).
