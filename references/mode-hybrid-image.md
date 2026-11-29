# Mode 2: Generative-Image Hybrid & Conceptual Raster Engine

Self-contained handbook for diagrams and illustrations that legitimately need an AI image-generation model — either **Hybrid Composite (Vector Skeleton + Transparent Cutout Assets)** for technical figures requiring 3D/physical/organic visual subjects alongside 100% crisp editable text, or **Full Concept (Four-Stage Conceptual Raster)** for pure visual hero teasers and artistic scientific posters.

---

## 1. Choosing Hybrid Composite vs Full Concept (Critical Decision Gate)

| Requirement | Choose | Why |
|---|---|---|
| Paper Figure 1 or technical overview that combines **exact technical text/equations/arrows/Chinese labels** with **1–3 concrete physical or 3D subjects** (robot arm, 3D point cloud, microscope, cell/molecule, hardware rig, camera frustum, real-world scene) | **Hybrid Composite: Vector Skeleton + Cutout Assets (Default in Mode 2)** | Eliminates diffusion text garbling completely while delivering visual richness pure SVG cannot draw. Every text box, formula, and arrow remains 100% crisp and editable in Figma/Illustrator/PPT. |
| Pure visual narrative teaser, conceptual metaphor cover, 3D architectural render, or low-text artistic poster where **at most 3–6 short English labels** (or zero text) appear and visual atmosphere is the primary goal | **Full Concept: Four-Stage Conceptual Raster** | Unlocks full holistic scene lighting, 3D composition, and organic visual storytelling via image generation + strict VLM Critic refinement. |

**Hard Guardrail**: Never use Full Concept raster generation for text-dense engineering architectures, Chinese technical RFCs, or exact multi-hop protocol diagrams. Route those to Mode 1 or Mode 2 Hybrid Composite.

---

## 2. Shared Visual & Aesthetic Discipline (Self-Contained)

### 2.1 Typography & Dual Crisp Palette Rules
- **Sans-Serif Only**: `'Inter', 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif` (never serif).
- **Choose One Official Crisp Palette Per Figure** (pure `#FFFFFF` canvas, clean non-muddy light panel tints, zero electric UI blue):
  - **Crisp Sapphire** (*engineering / robotics systems*): Sapphire `#1E5AA8` (`#F0F6FE`), Pine Emerald `#177A5A` (`#EFFAF5`), Warm Amber `#C27018` (`#FEF7EC`), Garnet `#C2383B` (`#FEF2F2`), Indigo `#5E43B3` (`#F5F2FD`), Cool Slate `#52657D` (`#F5F7FA`).
  - **Journal Bright** (*academic Figure 1 / bright conceptual teasers*): Cerulean `#1864A8` (`#F3F8FD`), Botanical Green `#16825B` (`#F2FBF7`), Marigold `#CC7712` (`#FFF9EE`), Vermilion Coral `#CA3E34` (`#FFF3F2`), Orchid `#6C46B8` (`#F7F3FD`), Light Slate `#566578` (`#F7F8FA`).
- **Domain Style Alignment (For Generated Visual Subjects)**:
  - *Robotics / Embodied / CV / 3D*: Clean isometric or 3/4 studio-lit geometric renders, crisp depth cues, soft neutral shadows only on the isolated object itself, pure white studio sweep backdrop, harmonizing with the chosen `Crisp Sapphire` or `Journal Bright` tones.
  - *Biology / Chemistry / Materials*: Clean flat-shaded scientific journal illustration (editorial infographic clarity), restrained matte tones, zero glossy stock-photo clutter.
  - *Agent / Conceptual Metaphor*: Crisp modern editorial vector-style matte illustration (never cheap cartoon clip-art or neon cyber glow).
- **Zero Fabrication**: Never invent quantitative performance numbers, fake benchmark bars, or hallucinated module names.

---

## 3. Hybrid Composite Workflow: Vector Skeleton + Cutout Assets (Recommended)

Instead of generating a whole garbled raster figure and attempting brittle reverse segmentation afterward, construct the figure **forward**:

### Step 1: Plan Layout & Reserve Explicit Asset Slots
Run `select_archetype.py` (e.g. `--query "<topic>" --domain academic`) and write `<work_dir>\contract.json` defining:
- Pure-SVG zones for all structural containers, text labels, equations, micro-charts, and arrows.
- **1 to 3 reserved rectangular `<assetSlot>` regions** with exact `(x, y, w, h)` coordinates and target aspect ratios (e.g. `1:1` or `4:3`) where generated focal visuals will sit.

### Step 2: Generate Zero-Text Isolated Focal Assets
For each reserved slot, invoke the available image generation tool (`image-generator` subagent, `gemini-api` CLI, or configured image backend) using this strict **Zero-Text Isolated Asset Brief**:
- **Subject**: One single concrete physical/3D/scientific subject described in unambiguous geometric detail.
- **Style**: Clean matte scientific editorial illustration or clean isometric 3D studio render harmonizing with the chosen palette (`Crisp Sapphire`: `#1E5AA8` sapphire blue, `#177A5A` pine emerald, `#C27018` warm amber, `#52657D` slate; or `Journal Bright`: `#1864A8` cerulean, `#16825B` botanical green, `#CC7712` marigold, `#566578` light slate).
- **Backdrop**: **Solid pure flat white background (`#FFFFFF`)**, centered with comfortable outer margin (~12–15%), crisp subject silhouette, **no floor gradient, no border frame, no drop shadow bleeding to edges**.
- **Hard Negative Constraint**: **ABSOLUTELY ZERO TEXT, ZERO LETTERS, ZERO NUMBERS, ZERO ARROWS, ZERO LABELS, ZERO WATERMARKS ANYWHERE IN THE IMAGE.**

Inspect each generated raw asset with `read_file` immediately. If stray text, frame borders, or background gradients leaked in, regenerate that single asset before proceeding.

### Step 3: Clean Backdrop Cutout & Tight Crop (`prepare_asset.py`)
Run `scripts/prepare_asset.py` on each generated raw asset to strip the white backdrop with soft anti-aliased alpha edges, tight-crop to the subject bounding box, verify cutout cleanliness, and emit a ready-to-embed PNG + base64 URI metadata JSON:

```powershell
uv run --no-project --with pillow python "<SKILL>\scripts\prepare_asset.py" "<work_dir>\raw_robot.png" --out "<work_dir>\asset_robot.png" --json-out "<work_dir>\asset_robot.json" --max-dim 900
```

Inspect `<work_dir>\asset_robot.png` (and check `audit` metrics in `asset_robot.json`: confirm `transparency_ok: true`, `edge_halo_score` is `clean`/`mild`, `subject_fill_pct` in `25–88%`). `prepare_asset.py` uses **border flood-fill matting** so interior white highlights remain intact; for glossy white-bodied 3D renders, pass `--tol 10`–`14` so bright specular bevels stay untouched.

### Step 4: Assemble Hybrid Pure-Vector SVG (`figure.svg`)
Author `<work_dir>\figure.svg`:
- All boxes, containers, connectors, equations, badges, and text remain native SVG `<rect>`, `<path>`, `<text>` (**zero `<foreignObject>`**).
- Embed each prepared transparent PNG cleanly inside its planned slot using a placeholder token (`{{ASSET_ROBOT}}`) and let `prepare_asset.py --inject figure.svg --placeholder {{ASSET_ROBOT}}` substitute the base64 URI automatically:
  ```xml
  <image data-role="focal-asset" x="..." y="..." width="..." height="..." preserveAspectRatio="xMidYMid meet" href="{{ASSET_ROBOT}}"/>
  ```
- **Mount soft-shadow cutouts on `#FFFFFF` card interiors** so subtle contact shadows blend seamlessly.
- **Self-Contained Geometry Quick-Check (Enforced by `audit_vector.mjs`)**: Explicit `#FFFFFF` full-canvas `<rect>`, sans-serif fonts `>= 11.5px` (including `<tspan>`), zero `<foreignObject>`, mark chart gridlines/axes with `data-role="chart-grid"` or `data-role="axis"`, put white pill `<rect>` behind every connector label, and keep total embedded `<image>` area `<= 38%` of canvas.

### Step 5: Dual Audit & Iterative Polish Loop
Run `audit_vector.mjs` with `--allow-assets`:

```powershell
node "<SKILL>\scripts\audit_vector.mjs" "<work_dir>\figure.svg" --out "<work_dir>\figure.png" --scale 2 --json "<work_dir>\audit.json" --allow-assets --strict
```

Open `<work_dir>\figure.png` with `read_file` and verify the **Hybrid Composite 6-Point Checklist**:
1. **Zero Cutout Halo / Background Patch**: Embedded assets blend seamlessly onto their `#FFFFFF` or softly tinted card surfaces with zero jagged white fringe or rectangular box seam.
2. **Zero Stray Raster Text**: Generated focal illustrations contain zero accidental garbled letters or phantom arrows.
3. **Style Cohesion**: Illustration line weight, color temperature, and tone harmonize naturally with the surrounding `Crisp Sapphire` or `Journal Bright` SVG cards.
4. **Vector Text & Connector Perfection**: `0 errors`, zero overlapping labels, clean pill-backed connector labels, crisp sans-serif rendering.
5. **Clear Visual Hierarchy**: The focal illustration anchors viewer attention without dwarfing or crowding the technical method flow.
6. **Complete Domain Fidelity**: Every technical step, symbol, and label accurately matches the user's specification.

**Refinement Policy (SVG Assembly)**: Complete **at least 2 targeted visual polish rounds** on the SVG assembly (re-running `audit_vector.mjs --allow-assets --strict` each round); zero tolerance for hard defects, relaxing the retry cap up to **6 rounds** before restructuring.

---

## 4. Full Concept Workflow: Four-Stage Conceptual Raster

Use Full Concept **only** when the user wants a holistic image-model conceptual illustration / artistic visual teaser (low text count, English or zero text).

### Stage 1: Spatial Blueprint Architect
Before generating any pixels, write `<work_dir>\raster_plan.md` locking down concrete physical geometry:
- Select layout archetype (`Linear Pipeline`, `Central Hub`, `Dual-Stream`, `Left-Right Contrast`, or `Three-Stage Teaser`).
- Partition canvas into **2–4 explicit physical zones** describing **visible physical objects** (never abstract buzzwords): e.g., *"left zone shows an isometric glass prism splitting light rays into three colored beams"* instead of *"show representation disentanglement"*.
- Lock an **explicit minimal Text Allowlist** (ideally `0–6` short English labels of 1–3 words each). Never ask an image model to render dense paragraphs, equations with subscripts, or dense Chinese sentences.

### Stage 2: Aesthetic Stylist & Anti-Leakage Prompt Compilation
Compile `<work_dir>\image_prompt.txt` applying strict compilation laws:
- **Positive Style Spec**: Publication-grade scientific editorial illustration on pure `#FFFFFF` background, clean geometric boundaries, luminous non-muddy palette (`Crisp Sapphire`: `#1E5AA8`, `#177A5A`, `#C27018`, `#52657D`; or `Journal Bright`: `#1864A8`, `#16825B`, `#CC7712`, `#566578`), subtle matte shading, crisp bold sans-serif typography, generous whitespace, high-resolution 16:9 aspect ratio.
- **Anti-Meta-Label Constitution (Mandatory)**: Explicitly state:
  - *"Render ONLY the exact short labels listed in double quotes below. Do NOT print section headers, layout instructions, pixel coordinates, 'Zone 1', 'Panel A', 'Input/Output container', or figure captions ('Figure 1: ...') anywhere inside the image."*
- **Anti-Clutter Constraints**: *"No watermarks, no tiny unreadable body text, no busy background textures, no cartoon clip-art faces, no overlapping arrows."*

### Stage 3: Image Generation
Call the available image-generation backend (`image-generator` subagent or `gemini-api` CLI) at high resolution (`16:9` or requested ratio) saving `<work_dir>\draft_v1.png`.

### Stage 4: Automated Raster Inspection + VLM Critic Loop
1. Run deterministic raster audit first:
   ```powershell
   uv run --no-project --with pillow python "<SKILL>\scripts\audit_raster.py" "<work_dir>\draft_v1.png" --min-width 1200 --json-out "<work_dir>\raster_audit.json"
   ```
   Verifies minimum resolution, clean aspect ratio, non-clipped canvas border margins, and healthy luminance contrast.
2. Open `<work_dir>\draft_v1.png` with `read_file` and execute the **Strict 6-Point Critic Audit**:
   - **[C1 Spelling & Garble Audit]**: Inspect EVERY rendered word character-by-character. Even ONE misspelled word or garbled symbol is an automatic FAIL.
   - **[C2 Zero Meta-Label / Coordinate Leak]**: Confirm zero leaked prompt coordinates (`1600x900`, `Zone 1`) or figure captions inside the artwork.
   - **[C3 Structural & Logical Fidelity]**: Verify arrow directions, module count, and causal flow match the blueprint with zero hallucinated extra objects.
   - **[C4 Visual Restraint & Palette Cohesion]**: Confirm clean white background, balanced whitespace, non-garish colors, and crisp readability.
   - **[C5 Edge & Composition Balance]**: Confirm no clipped objects at borders and clear visual reading flow.
   - **[C6 Suitability & Retry Cap]**: If the image passes C1–C5 cleanly, deliver it immediately (do not unnecessarily re-roll a clean raster image). If defects appear, refine the prompt and regenerate up to **3 attempts**; if text garbling persists, automatically switch to **Hybrid Composite** (zero-text artwork + crisp SVG labels).

Save final verified image to `<work_dir>\figure.png` (keeping `raster_audit.json` + critique log).
