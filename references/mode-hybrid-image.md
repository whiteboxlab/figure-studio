# Mode 2: Generative-Image Hybrid & Conceptual Raster Engine

Self-contained handbook for diagrams and illustrations that legitimately need an AI image-generation model — either **Hybrid Composite (Vector Skeleton + Transparent Cutout Assets)** for technical figures requiring 3D/physical/organic visual subjects alongside 100% crisp editable text, or **Full Concept (Four-Stage Conceptual Raster)** for pure visual hero teasers and artistic scientific posters.

---

## 1. Choosing Hybrid Composite vs Full Concept (Critical Decision Gate)

| Requirement | Choose | Why |
|---|---|---|
| Paper Figure 1 or technical overview that combines **exact technical text/equations/arrows/Chinese labels** with **1–3 concrete physical or 3D subjects** (robot arm, AUV/drone, 3D point cloud, microscope, cell/molecule, hardware rig, physical environment) | **Hybrid Composite: Vector Skeleton + Cutout Assets (Default in Mode 2)** | Eliminates diffusion text garbling completely while delivering visual richness pure SVG cannot draw. Every text box, formula, and arrow remains 100% crisp and editable in Figma/Illustrator/PPT. |
| Pure visual narrative teaser, conceptual metaphor cover, 3D architectural render, or low-text artistic poster where **at most 3–6 short English labels** (or zero text) appear and visual atmosphere is the primary goal | **Full Concept: Four-Stage Conceptual Raster** | Unlocks full holistic scene lighting, 3D composition, and organic visual storytelling via image generation + strict VLM Critic refinement. |

**Hard Guardrail**: Never use Full Concept raster generation for text-dense engineering architectures, Chinese technical RFCs, or exact multi-hop protocol diagrams. Route those to Mode 1 or Mode 2 Hybrid Composite.

---

## 2. Shared Visual & Aesthetic Discipline (Self-Contained)

### 2.1 Typography & Grounded 3-Step Dual Crisp Palettes
- **Sans-Serif Only**: `'Inter', 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif` (never serif).
- **Grounded 3-Step Contrast**: Pure `#FFFFFF` canvas with crisp medium-dark structural borders (`1.5–1.8px`), clean `#FFFFFF` / light-tinted card interiors, and `1–3` selective cool solid focal anchors + vibrant solid micro-visual bars so the surrounding vector skeleton matches the studio richness of the 3D focal asset. Lock onto **one** official palette per figure:
  - **Crisp Sapphire** (*engineering / robotics systems*): Neutral Slate `#52657D` (`#F5F7FA`), Primary Sapphire `#1E5AA8` (`#F0F6FE` / `#D8E8FC`), Secondary Pine Emerald `#177A5A` (`#EFFAF5` / `#CEEFE0`), Accent Warm Amber `#C27018` (`#FEF7EC`), Restrained Signal Rose Garnet `#C2383B` (outline/arrow only).
  - **Journal Bright** (*academic Figure 1 / bright conceptual teasers*): Light Slate `#566578` (`#F7F8FA`), Primary Cerulean `#1864A8` (`#F3F8FD` / `#D9ECFA`), Secondary Botanical Green `#16825B` (`#F2FBF7` / `#D1F0E3`), Accent Marigold `#CC7712` (`#FFF9EE`), Restrained Signal Soft Coral `#CA3E34` (outline/arrow only).
- **Surgical Restraint**: Never use wide solid alarm-red/orange bricks, heavy pink/peach panels, 4–5 color rainbow walls, or cross-hue nested boxes; keep routine tags in soft stepped fills + deep ink.
- **Domain Style Alignment (For Generated Visual Subjects)**:
  - *Robotics / Embodied / CV / 3D*: Clean isometric or 3/4 studio-lit geometric renders, crisp depth cues, soft neutral shadows only on the isolated object itself, pure white studio sweep backdrop harmonizing with the chosen palette.
  - *Biology / Chemistry / Materials*: Clean flat-shaded scientific journal illustration with restrained matte tones and zero stock-photo clutter.
  - *Agent / Conceptual Metaphor*: Crisp modern editorial vector-style matte illustration (never cheap clip-art or neon cyber glow).
- **Zero Fabrication**: Never invent quantitative performance numbers, fake benchmark bars, or hallucinated module names.

---

## 3. Hybrid Composite Workflow: Vector Skeleton + Cutout Assets (Recommended)

Instead of generating a whole garbled raster figure and attempting brittle reverse segmentation afterward, construct the figure **forward**:

### Step 1: Plan Layout & Reserve Explicit Asset Slots
Run `select_archetype.py` (e.g., `--query "<topic>" --domain academic`) and write `<work_dir>\contract.json` defining:
- Pure-SVG zones (grounded 3-step contrast: Neutral Slate + 1 primary hue + at most 1–2 functional hues) for all structural containers, text labels, equations, micro-visuals, and arrows.
- **1 to 3 reserved rectangular `<assetSlot>` regions** with exact `(x, y, w, h)` coordinates, orientation intent (e.g., facing left-to-right toward the pipeline), and target aspect ratios (`1:1` or `4:3`).

### Step 2: Generate Zero-Text Isolated Focal Assets
For each reserved slot, invoke the available image generation backend (native `generate_image` tool, `image-generator` subagent, or `gemini-api` CLI; copy the generated raw file into `<work_dir>` if saved elsewhere) using this strict **Zero-Text Isolated Asset Brief**:
- **Subject & Orientation**: One concrete physical/3D/scientific subject described with unambiguous geometry and facing direction matching the planned slot.
- **Style**: Clean matte scientific editorial illustration or clean isometric 3D studio render harmonizing with the chosen `Crisp Sapphire` or `Journal Bright` palette.
- **Backdrop**: **Solid pure flat white background (`#FFFFFF`)**, centered with comfortable outer margin (~12–15%), crisp subject silhouette, **no floor gradient, no border frame, no drop shadow bleeding to edges**.
- **Hard Negative Constraint**: **ABSOLUTELY ZERO TEXT, ZERO LETTERS, ZERO NUMBERS, ZERO ARROWS, ZERO LABELS, ZERO WATERMARKS ANYWHERE IN THE IMAGE.**

Inspect each generated raw asset with `read_file` immediately. If subject orientation is wrong, or stray text, frame borders, or backdrop gradients leaked in, regenerate that single asset before proceeding.

### Step 3: Clean Backdrop Cutout & Tight Crop (`prepare_asset.py`)
Run `scripts/prepare_asset.py` on each generated raw asset to strip the white backdrop via border flood-fill matting (preserving interior white specular highlights), tight-crop to the subject bounding box, score edge cleanliness, and save transparent PNG + metadata JSON:

```powershell
uv run --no-project --with pillow python "<SKILL>\scripts\prepare_asset.py" "<work_dir>\raw_subject.png" --out "<work_dir>\asset_subject.png" --json-out "<work_dir>\asset_subject.json" --max-dim 900
```

Inspect `<work_dir>\asset_subject.png` and verify `audit` metrics in `asset_subject.json` (`transparency_ok: true`, `edge_halo_score` is `"clean"` or `"mild"`, `subject_fill_pct` in `25–88%`). For glossy white-bodied 3D renders, pass `--tol 10`–`14` so bright specular bevels stay untouched.

### Step 4: Assemble Hybrid Pure-Vector SVG via Lean Template (`figure_tpl.svg` → `figure.svg`)
Keep a clean, lightweight template `<work_dir>\figure_tpl.svg` (or Python builder script) containing a placeholder token (`{{ASSET_SUBJECT}}`) so multi-round SVG edits stay fast without wrestling with a 400 KB base64 blob:
- All boxes, containers, connectors, equations, badges, and text remain valid XML 1.0 native SVG (`<rect>`, `<path>`, `<text>`; **zero `<foreignObject>`**; wrap schematic micro-visuals in `<g data-role="micro-visual">`).
- Mount each transparent cutout on a `#FFFFFF` card interior using:
  ```xml
  <image data-role="focal-asset" x="..." y="..." width="..." height="..." preserveAspectRatio="xMidYMid meet" href="{{ASSET_SUBJECT}}"/>
  ```
- Copy `figure_tpl.svg` to `figure.svg` and inject the base64 URI automatically (`prepare_asset.py --inject` fails fast with non-zero exit if the file or placeholder is missing):
  ```powershell
  Copy-Item "<work_dir>\figure_tpl.svg" "<work_dir>\figure.svg" -Force
  uv run --no-project --with pillow python "<SKILL>\scripts\prepare_asset.py" "<work_dir>\raw_subject.png" --out "<work_dir>\asset_subject.png" --inject "<work_dir>\figure.svg" --placeholder "{{ASSET_SUBJECT}}" --tol 12 --max-dim 900
  ```
- **Geometry Quick-Check**: Explicit `#FFFFFF` full-canvas `<rect>`, sans-serif fonts `>= 11.5px`, white pill `<rect>` behind every connector label, zero disconnected islands, and total embedded `<image>` area `<= 38%` of canvas.

### Step 5: Dual Audit & Iterative Polish Loop
Run `audit_vector.mjs` with `--allow-assets --strict`:

```powershell
node "<SKILL>\scripts\audit_vector.mjs" "<work_dir>\figure.svg" --out "<work_dir>\figure.png" --scale 2 --json "<work_dir>\audit.json" --allow-assets --strict
```

Open `<work_dir>\figure.png` with `read_file` and verify the **Hybrid Composite 6-Point Checklist**:
1. **Zero Cutout Halo / Seam**: Embedded assets sit seamlessly on `#FFFFFF` card surfaces with zero jagged white fringe or box seam.
2. **Zero Stray Raster Text**: Generated focal illustrations contain zero accidental garbled letters or phantom arrows.
3. **Color Depth & Cohesion**: Subject tones harmonize with the grounded 3-step `Crisp Sapphire` or `Journal Bright` skeleton; crisp medium-dark borders, zero loud solid red bricks, and zero cross-hue nested boxes.
4. **Vector Text & Connector Perfection**: Valid XML, `0 errors`, zero overlapping labels, clean pill-backed connector labels, crisp sans-serif math and CJK rendering.
5. **Clear Visual Hierarchy**: The focal illustration anchors viewer attention without dwarfing or crowding the technical method flow.
6. **Complete Domain Fidelity**: Every step, equation, and symbol accurately matches the specification.

**Refinement Policy (SVG Assembly)**: Complete **at least 2 targeted visual polish rounds** on `figure_tpl.svg` → re-inject → re-audit (`audit_vector.mjs --allow-assets --strict`); zero tolerance for hard defects up to **6 rounds** before restructuring.

---

## 4. Full Concept Workflow: Four-Stage Conceptual Raster

Use Full Concept **only** when the user explicitly wants a pure visual conceptual teaser, artistic scientific hero poster, or atmospheric 3D scene with minimal or zero text.

### Stage 1: Visual Concept Blueprint (`concept_brief.json`)
Plan the physical scene concretely (never write vague prompt buzzwords):
- **Core Visual Metaphor**: Exact physical objects, spatial depth layers, camera angle (e.g., clean 3/4 isometric studio view), and directional flow (left-to-right or radial).
- **Minimal Text Budget**: Prefer **zero text** (pure visual storytelling) or at most **3–6 short English words** (2–3 words each, bold sans-serif). Never attempt dense Chinese paragraphs or mathematical equations inside a raster diffusion prompt.
- **Lighting & Palette**: Soft diffused studio daylight on pure white `#FFFFFF` sweep; crisp matte surfaces aligned with `Crisp Sapphire` (`#1E5AA8`, `#177A5A`, `#C27018`, `#52657D`) or `Journal Bright` (`#1864A8`, `#16825B`, `#CC7712`, `#566578`) — zero dark cyberpunk glow, zero cluttered stock-photo backgrounds.

### Stage 2: Styled Prompt Synthesis & Generation
Render the full scene using the available image generation tool (`16:9` aspect ratio default unless user specifies `4:3` or `3:4`). Enforce the **Quoted-Text-Only Rule**: explicitly instruct the image generator to *render ONLY strings inside `"double quotes"` as visible labels and treat all structural zone names, staging cues, and material notes outside quotes as invisible director instructions never to be written onto the image*. Pair with explicit negative guards: *no misspelled labels, no floating coordinates, no watermark, no serif fonts, no noisy background clutter, generous pure-white outer margin*.

### Stage 3: Deterministic Raster Audit (`audit_raster.py`)
```powershell
uv run --no-project --with pillow python "<SKILL>\scripts\audit_raster.py" "<work_dir>\concept.png" --min-width 1200 --json-out "<work_dir>\raster_audit.json" --strict
```

Checks resolution (`>= 1200px` wide), aspect ratio sanity, light canvas contrast, and safe outer margins (detects edge-clipped subjects).

### Stage 4: VLM Critic Visual Review & Targeted Refinement
Inspect `<work_dir>\concept.png` with `read_file` at 1:1 resolution:
- Check spelling letter-by-letter on any visible word, verify zero prompt meta-labels leaked in, verify physical plausibility, clean margins, and crisp aesthetic cohesion.
- **Refinement Policy (Full Concept)**: If clean and defect-free on pass 1, deliver immediately without unnecessary re-rolls. If spelling errors, leaked labels, or visual flaws appear, refine up to **3 attempts**; if text garbling persists, automatically switch to **Hybrid Composite** (generate zero-text artwork + crisp editable SVG labels).
