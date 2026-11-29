# Mode 3: Publication-Grade Statistical & Benchmark Data Plots

Self-contained handbook for turning **real numerical datasets** (experimental benchmarks, ablation studies, load-test latency percentiles, training curves, heatmaps, distributions, multi-panel journal figures) into crisp, honest, publication-ready editable `.svg` + 300 DPI `.png` plots via Python Matplotlib.

---

## 1. Strict Data Integrity & Provenance Rules (Non-Negotiable)

1. **Zero Fabricated Numbers**: Every plotted data point, error bar, and annotation must trace directly to a user-provided file (CSV / JSON / log) or explicit numbers stated in the user's request. If data is missing, stop and ask — never invent plausible benchmark numbers.
2. **Mandatory Provenance Manifest (`provenance.json`)**: Every Mode 3 run writes `<work_dir>\provenance.json` recording:
   - `source`: input file path or `"user-supplied-table"`
   - `script`: exact Python script path that produced the chart
   - `series`: exact series names, point counts, and summary min/max values plotted
   - `claims`: 1–3 concise factual statements the chart supports (plus any caveats, e.g., `n=5 replicates`, `log-scale y-axis`)
3. **Honest Axes & Scales**: Bar charts must start at `0` unless explicitly marked as a broken/delta axis. Clearly label units (`ms`, `RPS`, `%`, `Wh/kg`, `S/cm`, `Ω cm²`) on every axis and distinguish `SD` vs `SE` vs `95% CI` whenever error bars or bands appear.

---

## 2. Shared Sans-Serif Visual System (Self-Contained)

### 2.1 Typography & Restraint
- **Sans-Serif Only**: `plot_kit.py` configures clean sans-serif typography automatically (`lang="en"` puts `Inter`/`Arial`/`Segoe UI`/`DejaVu Sans` first with CJK fallback; `lang="zh"` puts `PingFang SC`/`Microsoft YaHei`/`Noto Sans CJK SC` first) and locks `mathtext.fontset = "dejavusans"` so exponents, subscripts, and log-scale ticks never fall back to serif Computer Modern.
- **Readable Publication Type Sizes** (at final export inches):
  - Figure title: `13–14pt` bold, no trailing `。` in Chinese titles
  - Panel subtitle / axis titles: `10.5–11.5pt` bold
  - Tick labels & legend: `9.5–10.5pt`
  - Direct data annotations: `9–10pt` bold
- **High Data-Ink Ratio**:
  - Remove top and right spines (`despine`)
  - Light reference grid (`#E2E8F0` / `#E5E7EB`, `0.8pt`, behind data `zorder=0`)
  - Pure `#FFFFFF` canvas, zero 3D bars/pies, zero heavy dark boxes around legends, zero rainbow clutter.

### 2.2 Dual Crisp Colorblind-Safe Series Palettes (Choose One Per Figure)
Pass `theme="sapphire"` (engineering/benchmark reports) or `theme="journal"` (academic papers/slides) into `apply_style(theme=..., lang="en"|"zh")` in `plot_kit.py`:

| Slot | Role | `Crisp Sapphire` (`sapphire`) | `Journal Bright` (`journal`) | Typical Use |
|---|---|---|---|---|
| `0` | **Primary / Ours** | `#1E5AA8` | `#1864A8` | Proposed method / primary production curve |
| `1` | **Contrast** | `#C27018` | `#CC7712` | Strongest competitor / secondary baseline |
| `2` | **Positive / Target** | `#177A5A` | `#16825B` | Optimized variant / throughput / pass rate |
| `3` | **Alert / Tail** | `#B83B3E` | `#BE4239` | P99 tail / failure threshold / legacy bottleneck |
| `4` | **Extra Series** | `#5E43B3` | `#6C46B8` | Additional ablation variant |
| `5` | **Neutral Baseline** | `#64748B` | `#6B7280` | Reference / naive baseline / muted context |

Pair distinct **line styles** (`-`, `--`, `-.`, `:`) and **marker shapes** (`o`, `s`, `^`, `D`) alongside hue so multi-series lines remain distinguishable even in grayscale print.

---

## 3. Chart Type Selection Guide

| Data Question | Recommended Chart | Key Guardrail |
|---|---|---|
| Comparing 2–8 discrete methods across metrics | **Grouped / Horizontal Bar Chart** (or **Lollipop / Dumbbell**) | Direct value labels at bar tips; sort by value unless natural order exists; highlight "Ours" in the active primary blue and mute baselines in clean slate |
| Performance / latency / degradation over load or cycles | **Multi-Series Line Chart with Shaded Error Band** | Direct end-of-line labels when `<= 5` series; when values span `>10×` dynamic range, evaluate a **log-scale Y-axis** with explicit unit annotation and clean tick labels; optionally annotate peak-load speedup/reduction with a crisp bracket |
| Multi-replicate distribution across orders of magnitude | **Log-Safe Range Box + Symmetric Beeswarm Replicates** | Avoid `FancyBboxPatch` corner rounding on log axes (use plain `Rectangle` + capped `±1 SD` whiskers); show individual points when `n <= 30` |
| Multi-objective trade-off (e.g., impedance vs energy vs cost) | **Annotated Pareto Frontier Scatter** | Sort Pareto-optimal points strictly along X; unify legend cards cleanly in empty quadrants; verify zero point/label clipping at 1:1 |
| Two-dimensional parameter sweep / correlation matrix | **Annotated Heatmap** | Use perceptually smooth sequential or diverging colormap aligned to the active palette; auto-flip cell ink white/dark by contrast |
| Multi-panel paper figure `(a)(b)(c)(d)` | **Unified `GridSpec` Multi-Panel Layout** | Align panel `(a)(b)(c)(d)` headers flush left via `add_panel_badge()`; keep uniform spine/tick weights and balanced whitespace |

---

## 4. Mandatory 4-Step Execution Workflow

### Step 1: Structure Data & Write `provenance.json`
Confirm all exact values from user input or local CSV/JSON. Write `<work_dir>\provenance.json` before plotting.

### Step 2: Author Reproducible Plot Script (`plot_figure.py`)
Import `scripts/plot_kit.py` (add `<SKILL>\scripts` to `sys.path`) so typography, theme-locked color cycles, `dejavusans` mathtext, CJK fallback, crisp spines, and dual `.svg` + 300 DPI `.png` export are guaranteed automatically:

```python
import sys
sys.path.insert(0, r"<SKILL>\scripts")
from plot_kit import apply_style, get_series_colors, save_publication_figure, add_panel_badge
pal = apply_style("journal", lang="en")  # use lang="zh" for Chinese labels; theme="sapphire" for engineering RFCs
colors = get_series_colors("journal")
```

Run via `uv`:
```powershell
uv run --no-project --with matplotlib --with numpy python "<work_dir>\plot_figure.py"
```
(Add `--with pandas` or `--with seaborn` only when needed.)

Always emit **both** `<work_dir>\figure.svg` (editable vector with `svg.fonttype = 'none'`) and `<work_dir>\figure.png` (`dpi=300`, tight bounding box with `pad_inches=0.18`, explicit `#FFFFFF` facecolor). Avoid rare Unicode symbols missing from standard Windows sans-serif fonts (e.g., prefer plain English `"Area scales with Cost"` over `∝`).

### Step 3: Run Deterministic Plot Audit (`audit_plot.py --strict`)
```powershell
uv run --no-project --with pillow python "<SKILL>\scripts\audit_plot.py" --svg "<work_dir>\figure.svg" --png "<work_dir>\figure.png" --provenance "<work_dir>\provenance.json" --json-out "<work_dir>\audit.json" --strict
```

Verifies:
- PNG exists, `>= 300 DPI` or `>= 1500px` wide, opaque light canvas
- SVG parses cleanly, contains real editable `<text>` nodes, zero forbidden serif font declarations (including Computer Modern), zero missing-glyph replacement characters
- `provenance.json` exists with non-empty `source`, `script`, `series`, and `claims`

### Step 4: Mandatory 6-Point Statistical Visual Audit & Iterative Polish Loop
Open `<work_dir>\figure.png` with `read_file` at 1:1 resolution (note: Matplotlib geometric overlaps and missing-glyph tofu boxes cannot be caught by XML inspection alone — 1:1 visual review is essential):
1. **Numerical Honesty**: Visually verify bar heights, curve endpoints, Pareto coordinates, and numeric annotations match `provenance.json` verbatim.
2. **Zero Overlap & Clipping**: No colliding tick labels, no legend box clipping nearby point labels, no clipped titles/rotated x-labels, and no threshold lines slicing annotations.
3. **Axis Clarity & Units**: Clear axis titles + units; log-scale boxes/ticks clean without geometric distortion; subtle background gridlines.
4. **Series Separability & Print Check**: Hue + line style + marker shapes distinguish every series clearly even at 50% paper-column width or in grayscale print.
5. **Typography & Glyph Integrity**: Zero tofu boxes (`□□□`), pure sans-serif (including exponents/subscripts), balanced visual hierarchy.
6. **Multi-Panel Alignment**: Consistent margins, flush-left `(a)(b)(c)(d)` badges, harmonious whitespace.

**Refinement Loop Policy**: Complete **at least 2 targeted visual polish rounds** on `plot_figure.py` (re-running Step 2–3 and re-inspecting `figure.png` each round). Hard defects (`errorCount > 0`, wrong plotted values, clipped/overlapping text, tofu glyphs) have zero tolerance up to **6 rounds** before rethinking chart type or panel split.
