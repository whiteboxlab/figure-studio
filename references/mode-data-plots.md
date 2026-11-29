# Mode 3: Publication-Grade Statistical & Benchmark Data Plots

Self-contained handbook for turning **real numerical datasets** (experimental benchmarks, ablation studies, load-test latency percentiles, training curves, heatmaps, distributions) into crisp, honest, publication-ready vector `.svg` + 300 DPI `.png` plots via Python Matplotlib.

---

## 1. Strict Data Integrity & Provenance Rules (Non-Negotiable)

1. **Zero Fabricated Numbers**: Every plotted data point, error bar, and annotation must trace directly to a user-provided file (CSV / JSON / log) or explicit numbers stated in the user's request. If data is missing, stop and ask — never invent plausible benchmark numbers.
2. **Mandatory Provenance Manifest (`provenance.json`)**: Every Mode 3 run writes `<work_dir>\provenance.json` recording:
   - `source`: input file path or `"user-supplied-table"`
   - `script`: exact Python script path that produced the chart
   - `series`: exact series names, point counts, and summary min/max values plotted
   - `claims`: 1–3 concise factual statements the chart supports (plus any caveats, e.g., `n=3 seeds`, `log-scale y-axis`)
3. **Honest Axes & Scales**: Bar charts must start at `0` unless explicitly marked as a broken/delta axis. Clearly label units (`ms`, `RPS`, `%`, `GB`) on every axis and distinguish `SD` vs `SE` vs `95% CI` whenever error bars appear.

---

## 2. Shared Sans-Serif Visual System (Self-Contained)

### 2.1 Typography & Restraint
- **Sans-Serif Only**: `['Inter', 'PingFang SC', 'Microsoft YaHei', 'DejaVu Sans', 'Arial']` (never Times/Computer Modern/SimSun/serif).
- **Readable Publication Type Sizes** (at final export inches):
  - Figure title: `13–14pt` bold (`#0F172A`), no trailing `。` in Chinese titles
  - Panel subtitle / axis titles: `10.5–11.5pt` bold (`#1E293B`)
  - Tick labels & legend: `9.5–10.5pt` (`#334155`)
  - Direct data annotations: `9–10pt` bold
- **High Data-Ink Ratio**:
  - Remove top and right spines (`despine`)
  - Light horizontal/vertical reference grid (`#E2E8F0`, `0.8pt`, behind data `zorder=0`)
  - Zero 3D bars/pies, zero heavy boxes around legends, zero redundant rainbow color fills.

### 2.2 Dual Crisp Colorblind-Safe Series Palettes (Choose One Per Figure)
Pass `theme="sapphire"` (engineering/benchmark reports) or `theme="journal"` (academic papers/slides) into `apply_style(theme=...)` in `plot_kit.py`:

| Slot | Role | `Crisp Sapphire` (`sapphire`) | `Journal Bright` (`journal`) | Typical Use |
|---|---|---|---|---|
| `0` | **Primary / Ours** | `#1E5AA8` | `#1864A8` | Proposed method / primary production curve |
| `1` | **Contrast** | `#C27018` | `#CC7712` | Strongest competitor / secondary baseline |
| `2` | **Positive / Target** | `#177A5A` | `#16825B` | Optimized variant / throughput / pass rate |
| `3` | **Alert / Tail** | `#C2383B` | `#CA3E34` | P99 tail / failure rate / legacy bottleneck |
| `4` | **Extra Series** | `#5E43B3` | `#6C46B8` | Additional ablation variant |
| `5` | **Neutral Baseline** | `#64748B` | `#6B7280` | Reference / naive baseline / muted context |

Pair distinct **line styles** (`-`, `--`, `-.`, `:`) and **marker shapes** (`o`, `s`, `^`, `D`) alongside hue so multi-series lines remain distinguishable even in grayscale print.

---

## 3. Chart Type Selection Guide

| Data Question | Recommended Chart | Key Guardrail |
|---|---|---|
| Comparing 2–8 discrete methods across metrics | **Grouped / Horizontal Bar Chart** (or **Lollipop / Dumbbell**) | Direct value labels at bar tips; sort by value unless natural order exists; highlight "Ours" in the chosen palette primary (`#1E5AA8` or `#1864A8`) and mute baselines in clean slate |
| Performance / latency over load, epochs, or scale | **Multi-Series Line Chart with Shaded CI Band** | Direct end-of-line labels when `<= 4` series; when multi-series values span `>10×` dynamic range (e.g., `14 ms` vs `1420 ms`), evaluate a **log-scale Y-axis** with explicit unit annotation `(log scale / 对数坐标)` and integer tick labels so the fast curve's slope and error band stay clearly legible; optionally annotate the peak-load speedup/reduction (`-92.6% / 13.5×`) with a crisp vertical double-headed bracket |
| Latency distribution / stability across runs | **Box + Strip / Violin / ECDF Curve** | Show individual sample points when `n <= 30`; annotate median or P95/P99 explicitly |
| Two-dimensional parameter sweep / confusion / correlation | **Annotated Heatmap** | Use perceptually uniform sequential (`Blues`/`YlGnBu` muted) or diverging colormap; auto-flip cell text white/dark by luminance |
| Multi-panel paper figure (e.g., `(a)` Throughput + `(b)` P99 + `(c)` Ablation) | **Unified `GridSpec` Multi-Panel Layout** | Share a single clean top legend across panels; align panel `(a)(b)(c)` headers flush left; keep uniform spine/tick weights |

---

## 4. Mandatory 4-Step Execution Workflow

### Step 1: Structure Data & Write `provenance.json`
Confirm all exact values from user input or local CSV/JSON. Write `<work_dir>\provenance.json` before plotting.

### Step 2: Author Reproducible Plot Script (`plot_figure.py`)
Import the skill's built-in helper `scripts/plot_kit.py` (add `<SKILL>\scripts` to `sys.path`) so typography, chosen color cycle, CJK font fallback, crisp spines, and dual `.svg` + 300 DPI `.png` saving are guaranteed automatically:

```python
import sys
sys.path.insert(0, r"<SKILL>\scripts")
from plot_kit import apply_style, save_publication_figure, add_panel_badge
pal = apply_style("journal")  # or "sapphire" for engineering/RFC benchmarks
```

Run via `uv`:
```powershell
uv run --no-project --with matplotlib --with numpy python "<work_dir>\plot_figure.py"
```
(Add `--with pandas` or `--with seaborn` only when needed.)

Always emit **both** `<work_dir>\figure.svg` (editable vector with `svg.fonttype = 'none'` so text stays editable text, not outlined paths) and `<work_dir>\figure.png` (`dpi=300`, tight bounding box with generous `pad_inches=0.18`, explicit `#FFFFFF` facecolor).

### Step 3: Run Deterministic Plot Audit (`audit_plot.py --strict`)
```powershell
uv run --no-project --with pillow python "<SKILL>\scripts\audit_plot.py" --svg "<work_dir>\figure.svg" --png "<work_dir>\figure.png" --provenance "<work_dir>\provenance.json" --json-out "<work_dir>\audit.json" --strict
```

Verifies:
- PNG exists, `>= 300 DPI` metadata or high pixel width (`>= 1500px`), opaque light canvas (zero dark/transparent background surprise)
- SVG parses cleanly, contains real editable `<text>` (not accidentally converted to unreadable outlines), zero forbidden serif font declarations inside `font-family` attributes, zero severe edge clipping
- `provenance.json` exists with non-empty `source`, `script`, `series`, and `claims`

### Step 4: Mandatory 6-Point Statistical Visual Audit & Iterative Polish Loop
Open `<work_dir>\figure.png` with `read_file` and verify every item:
1. **Numerical Honesty**: Visually verify bar heights, curve coordinates, and direct numeric annotations match `provenance.json` values exactly.
2. **Zero Overlap & Clipping**: No tick labels colliding, no legend overlapping plotted data lines/bars, no clipped Chinese/English titles or rotated x-labels, and no reference lines slicing through annotations.
3. **Axis Clarity & Units**: Every axis has a clear title + unit; gridlines stay subtle behind data; zero misleading baseline truncation.
4. **Series Separability**: Colors, markers, and dash patterns clearly distinguish every series even at thumbnail scale.
5. **Typography & CJK Rendering**: Zero missing-glyph tofu boxes (`□□□`), sans-serif only, crisp hierarchy between panel titles, axis labels, and tick values.
6. **Multi-Panel Alignment**: Shared legends, aligned baselines, and balanced whitespace across subplots.

**Refinement Loop Policy**: Complete **at least 2 targeted visual polish rounds** on `plot_figure.py` (re-running Step 2–3 and re-inspecting `figure.png` each round). Hard defects (`errorCount > 0`, wrong plotted values, overlapping text) have zero tolerance up to **6 rounds** before rethinking chart type or panel split.
