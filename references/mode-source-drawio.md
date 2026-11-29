# Mode 4: Source Topology Extraction, Legacy Diagram Upgrade & On-Demand Draw.io Bridge

Self-contained handbook for two high-value engineering workflows:
1. **SVG Redraw (Default Output: Publication SVG + 2x PNG)**: Parse real local artifacts — SQL DDL, Docker Compose, Kubernetes YAML, OpenAPI specs, Mermaid blocks, or legacy `.drawio` files — into a ground-truth `topology.json`, then redraw cleanly as publication-grade crisp vector SVG with an explicit **Fidelity Ledger**.
2. **Draw.io Export (On-Demand Collaboration)**: Only when the user explicitly requests an editable `.drawio` file (e.g., for teammates who edit with mouse drag-and-drop in diagrams.net), compile the normalized topology into clean `.drawio` XML, validate zero structural/overlap/shared-port defects, and inspect the rendered PNG.

---

## 1. Core Principles (Self-Contained)

1. **Extract First, Never Hallucinate**: When source files exist, every service, database table, foreign key, port, or dependency must come from `extract_topology.py` output (plus targeted code reading where runtime calls live in application code). Distinguish parsed source facts from inferred relationships.
2. **Redraw, Never Blind-Convert**: When upgrading a legacy `.drawio` or Mermaid diagram, discard its ugly coordinates, cramped routing, and harsh theme. Keep **100% of its semantic content** (components, boundaries, relationships, flow direction) and re-author fresh layout geometry using our crisp publication palettes.
3. **Mandatory Fidelity Ledger**: Whenever extracting from source or redrawing an existing diagram, report a concise **Fidelity Ledger** comparing source elements vs rendered diagram elements (listing any intentionally grouped, summarized, or omitted items so nothing disappears silently).
4. **Universal Visual Baseline**:
   - Sans-serif only: `'Inter', 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif` (zero serif).
   - Dual Crisp Palettes (pure `#FFFFFF` canvas, pick one per figure; `emit_drawio.py --theme sapphire|journal`):
     - `Crisp Sapphire` (default for infra/engineering): `#1E5AA8` (`#F0F6FE`), `#177A5A` (`#EFFAF5`), `#C27018` (`#FEF7EC`), `#C2383B` (`#FEF2F2`), `#5E43B3` (`#F5F2FD`), `#52657D` (`#F5F7FA`).
     - `Journal Bright` (lighter academic/doc feel): `#1864A8` (`#F3F8FD`), `#16825B` (`#F2FBF7`), `#CC7712` (`#FFF9EE`), `#CA3E34` (`#FFF3F2`), `#6C46B8` (`#F7F3FD`), `#566578` (`#F7F8FA`).
   - Concise component labels (short name + 2–5 word role tag; zero CLI flags, zero prose paragraphs, zero middle-dot `·` clutter, zero trailing `。` on Chinese titles).

---

## 2. SVG Redraw Workflow: Source Extraction / Legacy Upgrade → Publication SVG (Default)

### Step 1: Parse Source into Ground-Truth `topology.json`
Run `scripts/extract_topology.py` on the supplied file or directory (auto-detects `.sql`, `docker-compose*.yml`, Kubernetes `.yaml`, OpenAPI `.json`/`.yaml`, `.mmd`/`.md` Mermaid fences, and `.drawio`/`.xml`):

```powershell
uv run --no-project python "<SKILL>\scripts\extract_topology.py" "<source_path>" --out "<work_dir>\topology.json"
```

Inspect `<work_dir>\topology.json` (`nodes`, `groups`, `edges`, `source_type`, `warnings`). If parsing a codebase without IaC/SQL manifests, inspect key entrypoints/routers/config files directly and write the same normalized `topology.json` schema with `provenance` pointers (`file:line`).

### Step 2: Decide Abstraction Level & Fidelity Budget
- **`<= 18` nodes**: Render all components faithfully with explicit domain grouping and clean micro-visuals (SQL PK/FK/UK cards for ERD, genuine brand SVG logos for services/datastores via `scripts/brand_icons.py`).
- **`> 18` nodes**: Group low-level helper nodes into clean domain containers or split into `Overview + Detail` rather than creating unreadable spaghetti, and log every grouping in the **Fidelity Ledger**.

### Step 3: Author Publication-Grade SVG (`figure.svg`)
Follow crisp vector engineering rules directly:
- Explicit `viewBox="0 0 W H"` + pure white `#FFFFFF` background `<rect>`.
- Fetch real brand SVG icons via `uv run --no-project python "<SKILL>\scripts\brand_icons.py" --out "<work_dir>\icons" <slugs...>` and inject with `--inject "<work_dir>\figure.svg"` when standard infrastructure/frameworks appear.
- Apply 4px grid alignment, asymmetric hero weight on the core subsystem, connectors layered behind boxes, uniform multi-port spacing (`>= 14px`), white pill backing behind every edge label, and one chosen crisp palette (`Crisp Sapphire` or `Journal Bright`).
- For SQL schemas (ERD), render physical table cards grouped into vertical domain columns with explicit `PK` / `FK` / `UK` badges and clean orthogonal relation edges.

### Step 4: Headless DOM Audit + 1:1 Visual Review & Polish Loop
```powershell
node "<SKILL>\scripts\audit_vector.mjs" "<work_dir>\figure.svg" --out "<work_dir>\figure.png" --scale 2 --json "<work_dir>\audit.json" --strict
```
Open `<work_dir>\figure.png` with `read_file` and verify:
1. Every node and edge matches `topology.json` (plus documented groupings in Fidelity Ledger) with zero hallucinated services or wrong edge directions.
2. Zero text overflow, zero label overlap, zero connector-through-text, zero serif fonts, zero electric blue pop.
3. Clean visual hierarchy, crisp brand icons/cylinders/table cards, balanced whitespace.

Complete **at least 2 targeted polish rounds** (hard defects zero tolerance, up to **6 rounds** before restructuring).

---

## 3. Draw.io Export Workflow: On-Demand Editable `.drawio` Deliverable

Trigger Draw.io Export **only** when the user explicitly requests a `.drawio` file.

### Step 1: Prepare Normalized `topology.json`
Either parse from source (`extract_topology.py`) or author `<work_dir>\topology.json` directly with explicit semantic `kind` (`service`, `core`, `database`, `cache`, `queue`, `gateway`, `external`, `decision`, `group`), concise `label`, optional short `role` (2–5 words), and `edges` (`from`, `to`, `label`, `style`: `solid|dashed`).

### Step 2: Compile Styled Native `.drawio` XML (`emit_drawio.py`)
```powershell
uv run --no-project python "<SKILL>\scripts\emit_drawio.py" "<work_dir>\topology.json" --out "<work_dir>\diagram.drawio" --title "<Diagram Title>" --theme sapphire
```
`emit_drawio.py` generates clean standard `mxGraphModel` XML with:
- Crisp Sapphire (`--theme sapphire`) or Journal Bright (`--theme journal`) fills and strokes (never harsh black slabs or electric colors)
- Proper `shape=cylinder3` for databases/caches, `rhombus` for decisions, nested parent-child containers (`parent="<group_id>"`)
- Explicit non-overlapping coordinates, distributed `exitX/exitY/entryX/entryY` ports across multi-edge faces, and clean orthogonal routing
- Sans-serif font styling (`fontFamily=Inter, PingFang SC, Microsoft YaHei, Arial`)

Refine coordinates/waypoints directly in `<work_dir>\diagram.drawio` if bespoke asymmetric placement improves clarity.

### Step 3: Deterministic `.drawio` Structural Audit (`audit_drawio.py --strict`)
```powershell
uv run --no-project python "<SKILL>\scripts\audit_drawio.py" "<work_dir>\diagram.drawio" --json-out "<work_dir>\drawio_audit.json" --strict
```
Hard gate (`errorCount === 0`, `warningCount === 0` target):
- Valid XML & unique cell IDs (never reusing reserved `0` or `1`)
- Every edge has `<mxGeometry relative="1" as="geometry"/>` and valid existing source/target IDs
- Zero sibling vertex bounding-box overlaps
- Zero colliding shared `(exitX, exitY)` / `(entryX, entryY)` ports on the same node face
- Zero over-stretched flat horizontal brick ratios (`w/h > 4.5`) and zero prose-bloated node labels (`> 95` chars)
- Zero forbidden serif font declarations

### Step 4: Blocking PNG Render & 6-Point Visual Inspection Loop
Export a draft PNG (without `-e` and **never** `-t` transparent on light diagrams!) using the local draw.io desktop binary via blocking Python execution (avoiding Windows PowerShell async return quirks):

```powershell
uv run --no-project python "<SKILL>\scripts\audit_drawio.py" "<work_dir>\diagram.drawio" --render-png "<work_dir>\diagram.png" --width 2000 --strict
```

Open `<work_dir>\diagram.png` with `read_file` and verify the 6-point checklist:
1. Straight lines & zero micro-jogs / crooked ports
2. Arrowheads have `>= 20px` straight entry & separated multi-edge ports
3. Edge labels never touch borders, bends, or neighbor boxes
4. Balanced card aspect ratios (`~1.5:1` to `3.2:1`, no giant flat ribbons)
5. Concise component names + short role tags only (zero prose / CLI flags)
6. Clean `Crisp Sapphire` / `Journal Bright` palette & 100% topology fidelity

Complete **at least 2 targeted polish rounds** on `diagram.drawio` (re-running `audit_drawio.py --render-png --strict` each round; zero tolerance for hard defects up to **6 rounds** before restructuring).
