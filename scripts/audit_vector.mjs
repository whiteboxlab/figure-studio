#!/usr/bin/env node
/**
 * Render pure-SVG (Mode 1) or hybrid-asset SVG (Mode 2 Hybrid Composite) in
 * isolated headless Chromium at 2x DPI and execute strict XML 1.0 validation
 * plus deterministic DOM geometry, typography, connector-routing, and visual
 * restraint checks in viewBox coordinates.
 *
 * Usage:
 *   node audit_vector.mjs figure.svg --out figure.png --scale 2 --json audit.json [--allow-assets] [--strict]
 */

import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { withHeadlessPage } from './browser_driver.mjs';

function parseArgs(argv) {
  const opts = { input: null, out: null, scale: 2, json: null, strict: false, allowAssets: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--out' || a === '-o') opts.out = argv[++i];
    else if (a === '--scale' || a === '-s') opts.scale = Number(argv[++i]) || 2;
    else if (a === '--json') opts.json = argv[++i];
    else if (a === '--strict') opts.strict = true;
    else if (a === '--allow-assets') opts.allowAssets = true;
    else if (!a.startsWith('-') && !opts.input) opts.input = a;
  }
  return opts;
}

function buildAuditExpression(svgRaw, allowAssets) {
  const rawJson = JSON.stringify(svgRaw);
  return `(() => {
    const RAW_SVG = ${rawJson};
    const ALLOW_ASSETS = ${allowAssets ? 'true' : 'false'};
    const errors = [];
    const warnings = [];

    // 0. Strict XML 1.0 validation (catches illegal '--' in comments, unescaped '&'/'<', broken tags)
    try {
      const xmlDoc = new DOMParser().parseFromString(RAW_SVG, 'image/svg+xml');
      const xmlErr = xmlDoc.querySelector('parsererror');
      if (xmlErr) {
        const msg = (xmlErr.textContent || 'XML parse error').replace(/\\s+/g, ' ').trim().slice(0, 220);
        errors.push({ kind: 'xml-syntax', detail: \`Strict XML 1.0 parse error (fails in Figma/Illustrator/direct browser open): \${msg}\` });
      }
    } catch (e) {
      errors.push({ kind: 'xml-syntax', detail: \`XML validation threw: \${String(e).slice(0, 180)}\` });
    }

    const svg = document.querySelector('#canvas-root > svg');
    if (!svg) {
      errors.push({ kind: 'parse', detail: 'Missing root <svg> element or XML parse failure' });
      return { ok: false, errors, warnings, stats: { errorCount: errors.length, warningCount: warnings.length } };
    }

    const vbNums = (svg.getAttribute('viewBox') || '').trim().split(/[\\s,]+/).map(Number);
    if (vbNums.length !== 4 || !vbNums.every(Number.isFinite) || vbNums[2] <= 0 || vbNums[3] <= 0) {
      errors.push({ kind: 'viewbox', detail: 'Root <svg> requires a valid positive viewBox="x y w h"' });
    }
    const vb = (vbNums.length === 4 && vbNums.every(Number.isFinite))
      ? { x: vbNums[0], y: vbNums[1], w: vbNums[2], h: vbNums[3] }
      : { x: 0, y: 0, w: svg.clientWidth || 1600, h: svg.clientHeight || 900 };

    const hostRect = svg.getBoundingClientRect();
    const scaleX = vb.w / Math.max(1, hostRect.width);
    const scaleY = vb.h / Math.max(1, hostRect.height);
    const toVB = (r) => ({
      x: vb.x + (r.left - hostRect.left) * scaleX,
      y: vb.y + (r.top - hostRect.top) * scaleY,
      w: r.width * scaleX,
      h: r.height * scaleY,
    });

    // Color helpers for electric blue, solid-brick, and chromatic-overload checks
    const ELECTRIC_HEX = new Set(['#2563eb', '#1d4ed8', '#0000ff', '#0055ff', '#3b82f6', '#00ffff', '#ff00ff']);
    function parseRgb(rgbStr) {
      const m = (rgbStr || '').match(/^rgba?\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)/i);
      return m ? [Number(m[1]), Number(m[2]), Number(m[3])] : null;
    }
    function rgbToHex(rgb) {
      if (!rgb) return '';
      return '#' + rgb.map((n) => n.toString(16).padStart(2, '0')).join('');
    }
    function rgbToHsl(rgb) {
      if (!rgb) return null;
      const r = rgb[0] / 255, g = rgb[1] / 255, b = rgb[2] / 255;
      const max = Math.max(r, g, b), min = Math.min(r, g, b);
      const l = (max + min) / 2;
      if (max === min) return { h: 0, s: 0, l };
      const d = max - min;
      const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
      let h = 0;
      if (max === r) h = ((g - b) / d + (g < b ? 6 : 0)) * 60;
      else if (max === g) h = ((b - r) / d + 2) * 60;
      else h = ((r - g) / d + 4) * 60;
      return { h, s, l };
    }
    function hueFamily(hsl) {
      if (!hsl || hsl.s < 0.20 || hsl.l > 0.985 || hsl.l < 0.10) return 'neutral';
      const h = hsl.h;
      if (h < 18 || h >= 340) return 'red';
      if (h < 52) return 'amber';
      if (h < 172) return 'green';
      if (h < 248) return 'blue';
      return 'purple';
    }

    // 1. Forbidden <foreignObject> & embedded image ratio gate
    const foreignCount = svg.querySelectorAll('foreignObject').length;
    if (foreignCount > 0) {
      errors.push({ kind: 'foreignObject', detail: \`Found \${foreignCount} <foreignObject> tags; use pure native SVG <text> for vector editability.\` });
    }

    let embeddedAssetArea = 0;
    const imgEls = [...svg.querySelectorAll('image')];
    for (const img of imgEls) {
      const b = toVB(img.getBoundingClientRect());
      const area = b.w * b.h;
      const pct = (area / Math.max(1, vb.w * vb.h)) * 100;
      const role = (img.getAttribute('data-role') || '').toLowerCase();
      if (pct > 4) {
        embeddedAssetArea += area;
        if (!ALLOW_ASSETS && pct > 20) {
          errors.push({ kind: 'raster-cheat', detail: \`Large <image> covers \${pct.toFixed(1)}% of canvas in Mode 1 pure-vector mode.\` });
        } else if (ALLOW_ASSETS && role !== 'focal-asset' && pct > 20) {
          warnings.push({ kind: 'unmarked-asset', detail: \`Large <image> (\${pct.toFixed(1)}%) should carry data-role="focal-asset".\` });
        }
      }
    }
    const totalAssetPct = (embeddedAssetArea / Math.max(1, vb.w * vb.h)) * 100;
    if (ALLOW_ASSETS && totalAssetPct > 38) {
      errors.push({ kind: 'asset-area-excess', detail: \`Embedded raster assets cover \${totalAssetPct.toFixed(1)}% of canvas (>38% hybrid vector budget).\` });
    }

    // 2. Collect painted rectangles, opaque backdrop, electric-color & visual-restraint gates
    let hasCanvasBg = false;
    const electricHits = new Set();
    const paintedRects = [];
    const jarringRedBricks = [];
    const jarringAmberBricks = [];
    const heavyDarkSlabs = [];
    const coolSolidPills = [];
    const largeZoneHueFamilies = new Set();

    for (const rect of svg.querySelectorAll('rect')) {
      if (rect.closest('defs, clipPath, mask, marker')) continue;
      const st = getComputedStyle(rect);
      if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) continue;
      const b = toVB(rect.getBoundingClientRect());
      if (b.w <= 3 || b.h <= 3) continue;

      const fillRgb = parseRgb(st.fill);
      const strokeRgb = parseRgb(st.stroke);
      const fillHex = rgbToHex(fillRgb);
      const strokeHex = rgbToHex(strokeRgb);
      if (ELECTRIC_HEX.has(fillHex)) electricHits.add(fillHex);
      if (ELECTRIC_HEX.has(strokeHex)) electricHits.add(strokeHex);

      const hasFill = st.fill && st.fill !== 'none' && st.fill !== 'rgba(0, 0, 0, 0)' && st.fill !== 'transparent';
      const hasStroke = st.stroke && st.stroke !== 'none' && parseFloat(st.strokeWidth || '0') > 0;
      const isBg = b.w >= vb.w * 0.96 && b.h >= vb.h * 0.96;
      if (isBg && hasFill) {
        hasCanvasBg = true;
        continue;
      }

      const role = (rect.getAttribute('data-role') || '').toLowerCase();
      const inMicro = Boolean(rect.closest('[data-role="micro-visual"]'));
      const exemptRect = inMicro || role === 'bar' || role === 'decorative' || role === 'silhouette' || role === 'micro-visual';

      if (!exemptRect && hasFill) {
        const fhsl = rgbToHsl(fillRgb);
        const fFam = hueFamily(fhsl);
        const tag = \`\${Math.round(b.w)}x\${Math.round(b.h)} (\${fillHex})\`;
        // Surgical solid-brick gates: ban red/wide-amber text bricks (>=18px tall) & thick dark slabs, allow up to 5 earned cool focal pills
        if (fhsl && b.w > 56 && b.h >= 18) {
          if (fFam === 'red' && fhsl.l < 0.58 && fhsl.s > 0.30) {
            jarringRedBricks.push(tag);
          } else if (fFam === 'amber' && b.w > 110 && fhsl.l < 0.56 && fhsl.s > 0.35) {
            jarringAmberBricks.push(tag);
          } else if (b.h > 28 && b.w > 64 && fhsl.l < 0.52 && (fhsl.s > 0.28 || fhsl.l < 0.35)) {
            heavyDarkSlabs.push(tag);
          } else if (b.h <= 28 && ((fhsl.l < 0.56 && fhsl.s > 0.30) || (fhsl.l < 0.38 && b.w > 64))) {
            coolSolidPills.push(tag);
          }
        }
        // Track chromatic hue families on outer-zone scale containers
        if (b.w >= 200 && b.h >= 140 && fFam !== 'neutral') {
          largeZoneHueFamilies.add(fFam);
        }
        // Catch heavy muddy-peach or saturated pink large cards
        if (b.w >= 200 && b.h >= 64 && (fFam === 'red' || fFam === 'amber') && fhsl && fhsl.s >= 0.40 && fhsl.l <= 0.90) {
          warnings.push({
            kind: 'jarring-panel-fill',
            detail: \`Large container (\${Math.round(b.w)}x\${Math.round(b.h)}px) uses heavy \${fFam} fill (\${fillHex}); keep large red/amber panels light or white-backed.\`,
          });
        }
      }
      if (!exemptRect && hasStroke && b.w >= 200 && b.h >= 140) {
        const shsl = rgbToHsl(strokeRgb);
        const sFam = hueFamily(shsl);
        if (sFam !== 'neutral' && shsl && shsl.s >= 0.28 && shsl.l <= 0.72) {
          largeZoneHueFamilies.add(sFam);
        }
      }

      if (!isBg && (hasFill || hasStroke) && !exemptRect) {
        paintedRects.push({ el: rect, box: b, area: b.w * b.h, hasFill, hasStroke, role });
      }
    }

    if (!hasCanvasBg) {
      errors.push({ kind: 'transparent-bg', detail: 'Missing full-canvas opaque white/light background <rect>.' });
    }
    if (electricHits.size > 0) {
      warnings.push({ kind: 'electric-color', detail: \`Detected high-saturation electric UI color(s) [\${[...electricHits].join(', ')}]; use Crisp Sapphire (#1E5AA8) or Journal Bright (#1864A8).\` });
    }
    if (jarringRedBricks.length > 0) {
      warnings.push({
        kind: 'jarring-red-brick',
        detail: \`Found \${jarringRedBricks.length} wide solid alarm-red brick(s) [\${jarringRedBricks.slice(0, 4).join(', ')}]; reserve red for crisp outlines, text ink, and dashed failover arrows.\`,
      });
    }
    if (jarringAmberBricks.length > 0) {
      warnings.push({
        kind: 'jarring-amber-brick',
        detail: \`Found \${jarringAmberBricks.length} wide solid amber bar(s) [\${jarringAmberBricks.slice(0, 4).join(', ')}]; use soft tinted pills or restrict solid amber to micro-visual bars.\`,
      });
    }
    if (heavyDarkSlabs.length > 0) {
      warnings.push({
        kind: 'wide-solid-brick',
        detail: \`Found \${heavyDarkSlabs.length} thick dark solid slab(s) (>28px tall) [\${heavyDarkSlabs.slice(0, 4).join(', ')}]; use light card interior + crisp border instead.\`,
      });
    }
    if (coolSolidPills.length > 5) {
      warnings.push({
        kind: 'solid-sticker-overload',
        detail: \`Found \${coolSolidPills.length} solid dark/saturated pills (>5 budget) [\${coolSolidPills.slice(0, 4).join(', ')}]; keep solid fills to 2-4 focal anchors and use soft tinted pills for routine metadata.\`,
      });
    }
    if (largeZoneHueFamilies.size >= 4) {
      warnings.push({
        kind: 'palette-overload',
        detail: \`Outer zones span \${largeZoneHueFamilies.size} chromatic hue families [\${[...largeZoneHueFamilies].join(', ')}]; keep outer zones to Neutral Slate + 1 primary hue + at most 1-2 functional hues.\`,
      });
    }

    // 3. Measure all visible <text> elements
    const textEls = [...svg.querySelectorAll('text')].filter((el) => {
      if (el.closest('defs, clipPath, mask, marker')) return false;
      const st = getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) return false;
      return (el.textContent || '').trim().length > 0;
    });

    const textItems = [];
    const fontSizes = [];
    const serifViolations = [];
    const midDotViolations = [];
    const longBodyLines = [];
    let totalCjkEq = 0;
    const META_LEAK_RE = /\\b(crisp\\s+sapphire|journal\\s+bright|mode\\s+[1-4]|track\\s+[1-4])\\b/i;
    const SI_UNIT_DOT_RE = /[ΩωA-Za-zµμ°]\\s*·\\s*[A-Za-zΩωµμ0-9⁻¹²³⁻]+/;
    const CODE_OR_MATH_RE = /^(SELECT|GET|POST|PUT|DELETE|PATCH|http|https|min\\s|max\\s|Contract:|\\w+\\s*=)/i;
    function cjkEqLen(str) {
      let n = 0;
      for (const ch of str) n += ch.charCodeAt(0) > 127 ? 1 : 0.5;
      return n;
    }

    for (const el of textEls) {
      const st = getComputedStyle(el);
      const tokens = (st.fontFamily || '').toLowerCase().split(',').map((t) => t.trim().replace(/^["']|["']$/g, ''));
      const serif = tokens.find((t) => t === 'serif' || /times|georgia|garamond|cambria|palatino|simsun|songti|mingliu|kaiti|fangsong|computer modern|instrument serif/i.test(t));
      const label = (el.textContent || '').trim().replace(/\\s+/g, ' ');
      if (serif && serifViolations.length < 5) serifViolations.push(\`"\${label.slice(0, 28)}" (\${serif})\`);

      const fz = parseFloat(st.fontSize || '0');
      if (fz > 0) fontSizes.push(fz);

      const r = el.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) continue;
      const box = toVB(r);
      textItems.push({ el, label: label.slice(0, 50), box, fz });

      const eq = cjkEqLen(label);
      totalCjkEq += eq;
      if (box.y <= vb.y + 92 && fz >= 12 && fz < 17 && eq > 38) {
        warnings.push({ kind: 'verbose-subtitle', label: label.slice(0, 40), detail: \`Subtitle is overly long (\${Math.round(eq)} CJK-eq chars); keep to <=22 ZH chars / <=12 EN words or omit.\` });
      } else if (fz < 15 && box.y > vb.y + 92 && eq > 26 && !CODE_OR_MATH_RE.test(label)) {
        longBodyLines.push(\`"\${label.slice(0, 32)}..." (\${Math.round(eq)})\`);
      }

      // Canvas boundary check
      const tol = 2;
      if (box.x < vb.x - tol || box.y < vb.y - tol || box.x + box.w > vb.x + vb.w + tol || box.y + box.h > vb.y + vb.h + tol) {
        errors.push({
          kind: 'canvas-overflow',
          label: label.slice(0, 40),
          detail: \`Text "\${label.slice(0, 40)}" crosses canvas boundary (x=\${Math.round(box.x)}, y=\${Math.round(box.y)}, w=\${Math.round(box.w)}, h=\${Math.round(box.h)})\`,
        });
      }

      // Enclosing container box overflow check (escalate negative side clip < -1px to hard error)
      const cx = box.x + box.w / 2;
      const cy = box.y + box.h / 2;
      let parentRect = null;
      for (const pr of paintedRects) {
        const pb = pr.box;
        if (pb.w < 24 || pb.h < 14) continue;
        if (cx >= pb.x && cx <= pb.x + pb.w && cy >= pb.y && cy <= pb.y + pb.h) {
          if (!parentRect || pr.area < parentRect.area) parentRect = pr;
        }
      }
      if (parentRect) {
        const pb = parentRect.box;
        const ovL = pb.x - box.x;
        const ovR = (box.x + box.w) - (pb.x + pb.w);
        const ovT = pb.y - box.y;
        const ovB = (box.y + box.h) - (pb.y + pb.h);
        if (ovL > 1.2 || ovR > 1.2 || ovT > 2.5 || ovB > 2.5) {
          errors.push({
            kind: 'box-overflow',
            label: label.slice(0, 40),
            detail: \`Text "\${label.slice(0, 40)}" overflows box (\${Math.round(pb.w)}x\${Math.round(pb.h)} at \${Math.round(pb.x)},\${Math.round(pb.y)}) by L:\${Math.max(0,Math.round(ovL))} R:\${Math.max(0,Math.round(ovR))} T:\${Math.max(0,Math.round(ovT))} B:\${Math.max(0,Math.round(ovB))}px\`,
          });
        } else {
          const minPad = Math.min(box.x - pb.x, (pb.x + pb.w) - (box.x + box.w));
          if (minPad < 4 && pb.w < vb.w * 0.45) {
            warnings.push({ kind: 'tight-padding', label: label.slice(0, 40), detail: \`Text "\${label.slice(0, 40)}" sits within \${Math.round(minPad)}px of box side border\` });
          }
        }
      }

      if (fz > 0 && fz < 11) {
        warnings.push({ kind: 'tiny-font', label: label.slice(0, 40), detail: \`Tiny font \${fz.toFixed(1)}px (<11px) on "\${label.slice(0, 36)}"\` });
      }
      if (label.includes('·') && label.length > 3 && !SI_UNIT_DOT_RE.test(label)) {
        midDotViolations.push(label.slice(0, 32));
      }
      if (fz >= 18 && label.endsWith('。')) {
        warnings.push({ kind: 'title-fullstop', label: label.slice(0, 40), detail: \`Heading "\${label.slice(0, 36)}" ends with Chinese full stop '。'\` });
      }
      if (META_LEAK_RE.test(label)) {
        warnings.push({ kind: 'meta-label-leak', label: label.slice(0, 40), detail: \`Internal palette/mode meta-label leaked into visible text: "\${label.slice(0, 48)}"\` });
      }
      if (fz >= 12.5 && label.includes('->')) {
        warnings.push({ kind: 'ascii-arrow', label: label.slice(0, 40), detail: \`Raw ASCII '->' in visible label "\${label.slice(0, 48)}"; replace with Unicode '→'.\` });
      }
    }

    if (serifViolations.length > 0) {
      errors.push({ kind: 'serif-font', detail: \`Forbidden serif font found: \${serifViolations.join(', ')}\` });
    }
    if (midDotViolations.length > 0) {
      warnings.push({ kind: 'middle-dot', detail: \`Middle-dot '·' concatenation found in \${midDotViolations.length} label(s): \${midDotViolations.slice(0, 3).join(', ')}\` });
    }
    if (longBodyLines.length > 0) {
      warnings.push({ kind: 'long-body-text', detail: \`Found \${longBodyLines.length} verbose body/grey text line(s) (>26 CJK-eq chars): \${longBodyLines.slice(0, 3).join(', ')}; tighten to concise noun phrases.\` });
    }
    const densityCap = Math.round(1050 * Math.max(0.75, (vb.w * vb.h) / (1600 * 920)));
    if (totalCjkEq > densityCap) {
      warnings.push({ kind: 'text-density-high', detail: \`Total copy density is high (\${Math.round(totalCjkEq)} > \${densityCap} CJK-eq chars); trim redundant grey subtext, repeated env vars, or explanatory sentences.\` });
    }

    // 4. Pairwise text collision check
    for (let i = 0; i < textItems.length; i++) {
      for (let j = i + 1; j < textItems.length; j++) {
        const a = textItems[i].box;
        const b = textItems[j].box;
        const ix = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
        const iy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
        if (ix > 4 && iy > 4) {
          errors.push({
            kind: 'text-overlap',
            detail: \`Labels "\${textItems[i].label}" and "\${textItems[j].label}" overlap (\${Math.round(ix)}x\${Math.round(iy)}px)\`,
          });
        }
      }
    }

    // 5. Full connector audit (<path>, <line>, <polyline>) including slant & text-crossing detection
    const backedText = new Set();
    for (let ti = 0; ti < textItems.length; ti++) {
      const tb = textItems[ti].box;
      const ta = tb.w * tb.h;
      for (const pr of paintedRects) {
        if (!pr.hasFill) continue;
        const pb = pr.box;
        if (pb.x <= tb.x + 2 && pb.y <= tb.y + 2 && pb.x + pb.w >= tb.x + tb.w - 2 && pb.y + pb.h >= tb.y + tb.h - 2) {
          if (pr.area <= Math.max(ta * 6, 4800)) { backedText.add(ti); break; }
        }
      }
    }

    const EXEMPT_CONN_ROLES = new Set(['chart-grid', 'axis', 'decorative', 'zoom-callout', 'micro-visual']);
    const connectors = [...svg.querySelectorAll('path, line, polyline')].filter((el) => {
      if (el.closest('defs, marker, clipPath, mask, [data-role="micro-visual"]')) return false;
      const role = (el.getAttribute('data-role') || '').toLowerCase();
      if (EXEMPT_CONN_ROLES.has(role)) return false;
      const st = getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden') return false;
      const tag = el.tagName.toLowerCase();
      const fill = (st.fill || '').toLowerCase();
      const noFill = tag === 'line' || !fill || fill === 'none' || fill === 'rgba(0, 0, 0, 0)' || fill === 'transparent';
      const sw = parseFloat(st.strokeWidth || '0');
      if (!noFill || sw <= 0 || st.stroke === 'none') return false;
      if (typeof el.getTotalLength === 'function') {
        try { return el.getTotalLength() >= 22; } catch { return false; }
      }
      return true;
    });

    let connectorTextHits = 0;
    let slantCount = 0;
    const svgCtm = svg.getScreenCTM();
    const connPolylines = [];

    for (const conn of connectors) {
      let len = 0;
      try { len = conn.getTotalLength(); } catch { continue; }
      const ctm = conn.getScreenCTM();
      if (!ctm || !svgCtm) continue;

      if (conn.tagName.toLowerCase() === 'line' && len >= 40) {
        const p0 = conn.getPointAtLength(0).matrixTransform(ctm);
        const p1 = conn.getPointAtLength(len).matrixTransform(ctm);
        const dx = Math.abs(p1.x - p0.x) * scaleX;
        const dy = Math.abs(p1.y - p0.y) * scaleY;
        const angleDeg = Math.atan2(Math.min(dx, dy), Math.max(dx, dy)) * (180 / Math.PI);
        if (angleDeg >= 1.5 && angleDeg <= 14) {
          slantCount++;
          if (slantCount <= 5) {
            warnings.push({ kind: 'near-axis-slant', detail: \`Straight <line> has an accidental \${angleDeg.toFixed(1)}° drift from horizontal/vertical.\` });
          }
        }
      }

      const samples = Math.min(80, Math.max(12, Math.ceil(len / 10)));
      const hitSet = new Set();
      const polyPts = [];
      const polyStep = Math.max(1, Math.floor(samples / 24));
      for (let s = 0; s <= samples; s++) {
        let pt;
        try { pt = conn.getPointAtLength((len * s) / samples); } catch { continue; }
        const sp = pt.matrixTransform(ctm);
        const vx = vb.x + (sp.x - hostRect.left) * scaleX;
        const vy = vb.y + (sp.y - hostRect.top) * scaleY;
        if (s === 0 || s === samples || s % polyStep === 0) polyPts.push([vx, vy]);
        if (s === 0 || s === samples) continue;
        for (let ti = 0; ti < textItems.length; ti++) {
          if (backedText.has(ti) || hitSet.has(ti)) continue;
          const tb = textItems[ti].box;
          if (vx >= tb.x + 1 && vx <= tb.x + tb.w - 1 && vy >= tb.y + 1 && vy <= tb.y + tb.h - 1) {
            hitSet.add(ti);
            connectorTextHits++;
            if (connectorTextHits <= 10) {
              errors.push({
                kind: 'connector-hits-text',
                label: textItems[ti].label,
                detail: \`Connector stroke slices unbacked text "\${textItems[ti].label}" near (\${Math.round(vx)},\${Math.round(vy)}). Add white pill backing or reroute.\`,
              });
            }
          }
        }
      }
      if (polyPts.length >= 2) connPolylines.push(polyPts);
    }

    // True geometric line-on-line connector crossing count (ignores shared-endpoint T-junctions within 6px)
    function segCross(a, b, c, d) {
      const ccw = (p, q, r) => (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0]);
      const d1 = ccw(c, d, a), d2 = ccw(c, d, b), d3 = ccw(a, b, c), d4 = ccw(a, b, d);
      return ((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) && ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0));
    }
    function nearEnd(pt, ends) {
      return ends.some((e) => Math.hypot(pt[0] - e[0], pt[1] - e[1]) < 6);
    }
    let connectorLineCrossings = 0;
    for (let i = 0; i < connPolylines.length; i++) {
      const pi = connPolylines[i];
      const endsI = [pi[0], pi[pi.length - 1]];
      for (let j = i + 1; j < connPolylines.length; j++) {
        const pj = connPolylines[j];
        const endsJ = [pj[0], pj[pj.length - 1]];
        let crossed = false;
        for (let si = 0; si < pi.length - 1 && !crossed; si++) {
          for (let sj = 0; sj < pj.length - 1 && !crossed; sj++) {
            if (segCross(pi[si], pi[si + 1], pj[sj], pj[sj + 1])) {
              if (!nearEnd(pi[si], endsJ) && !nearEnd(pi[si + 1], endsJ) && !nearEnd(pj[sj], endsI) && !nearEnd(pj[sj + 1], endsI)) {
                connectorLineCrossings++;
                crossed = true;
              }
            }
          }
        }
      }
    }

    // 6. Canvas span coverage stats
    let minX = vb.x + vb.w, minY = vb.y + vb.h, maxX = vb.x, maxY = vb.y;
    for (const pr of paintedRects) {
      minX = Math.min(minX, pr.box.x); minY = Math.min(minY, pr.box.y);
      maxX = Math.max(maxX, pr.box.x + pr.box.w); maxY = Math.max(maxY, pr.box.y + pr.box.h);
    }
    for (const ti of textItems) {
      minX = Math.min(minX, ti.box.x); minY = Math.min(minY, ti.box.y);
      maxX = Math.max(maxX, ti.box.x + ti.box.w); maxY = Math.max(maxY, ti.box.y + ti.box.h);
    }
    const spanCoveragePct = Number((Math.max(0, maxX - minX) * Math.max(0, maxY - minY) / Math.max(1, vb.w * vb.h) * 100).toFixed(1));
    if (spanCoveragePct < 45) {
      warnings.push({ kind: 'sparse-canvas', detail: \`Visual span covers only \${spanCoveragePct}% of viewBox; tighten canvas bounds.\` });
    }

    const sortedFz = fontSizes.slice().sort((a, b) => a - b);
    return {
      ok: errors.length === 0,
      errors,
      warnings,
      stats: {
        viewBox: vb,
        textCount: textItems.length,
        containerRectCount: paintedRects.length,
        connectorCount: connectors.length,
        connectorTextHits,
        connectorLineCrossings,
        embeddedImageCount: imgEls.length,
        embeddedAssetPct: Number(totalAssetPct.toFixed(1)),
        chromaticZoneHueCount: largeZoneHueFamilies.size,
        totalCjkEq: Math.round(totalCjkEq),
        minFontSize: sortedFz.length ? Number(sortedFz[0].toFixed(1)) : 0,
        medianFontSize: sortedFz.length ? Number(sortedFz[Math.floor(sortedFz.length / 2)].toFixed(1)) : 0,
        maxFontSize: sortedFz.length ? Number(sortedFz[sortedFz.length - 1].toFixed(1)) : 0,
        spanCoveragePct,
        errorCount: errors.length,
        warningCount: warnings.length,
      },
    };
  })()`;
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (!opts.input) {
    console.error('Usage: node audit_vector.mjs <input.svg> [--out preview.png] [--scale 2] [--json audit.json] [--allow-assets] [--strict]');
    process.exit(1);
  }
  const inputPath = resolve(opts.input);
  if (!existsSync(inputPath)) {
    console.error(`Input SVG not found: ${inputPath}`);
    process.exit(1);
  }
  const svgRaw = readFileSync(inputPath, 'utf8');
  const m = svgRaw.match(/viewBox\s*=\s*["']\s*([\d.\-]+)[\s,]+([\d.\-]+)[\s,]+([\d.\-]+)[\s,]+([\d.\-]+)\s*["']/i);
  const vbW = m ? Math.max(200, Math.round(Number(m[3]))) : 1600;
  const vbH = m ? Math.max(200, Math.round(Number(m[4]))) : 900;

  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: ${vbW}px; height: ${vbH}px; background: #ffffff; overflow: hidden; }
    #canvas-root { width: ${vbW}px; height: ${vbH}px; }
    #canvas-root > svg { display: block; width: ${vbW}px; height: ${vbH}px; font-family: 'Inter', 'PingFang SC', 'Microsoft YaHei', Arial, sans-serif; }
  </style></head><body><div id="canvas-root">${svgRaw}</div></body></html>`;

  const report = await withHeadlessPage(async (cdp, sid) => {
    await cdp.call('Emulation.setDeviceMetricsOverride', {
      width: vbW, height: vbH, deviceScaleFactor: opts.scale, mobile: false,
    }, sid);
    const { frameTree } = await cdp.call('Page.getFrameTree', {}, sid);
    await cdp.call('Page.setDocumentContent', { frameId: frameTree.frame.id, html }, sid);
    await cdp.call('Runtime.evaluate', {
      expression: 'document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))',
      awaitPromise: true,
    }, sid);

    const evalRes = await cdp.call('Runtime.evaluate', {
      expression: buildAuditExpression(svgRaw, opts.allowAssets),
      returnByValue: true,
    }, sid);
    if (evalRes.exceptionDetails) throw new Error(`Audit eval failed: ${evalRes.exceptionDetails.text}`);
    const out = evalRes.result.value;
    out.input = inputPath;
    out.outputPng = null;

    if (opts.out) {
      const outPng = resolve(opts.out);
      mkdirSync(dirname(outPng), { recursive: true });
      const shot = await cdp.call('Page.captureScreenshot', {
        format: 'png',
        fromSurface: true,
        clip: { x: 0, y: 0, width: vbW, height: vbH, scale: opts.scale },
      }, sid);
      writeFileSync(outPng, Buffer.from(shot.data, 'base64'));
      out.outputPng = outPng;
    }
    return out;
  });

  if (opts.json) {
    const jp = resolve(opts.json);
    mkdirSync(dirname(jp), { recursive: true });
    writeFileSync(jp, JSON.stringify(report, null, 2), 'utf8');
  }
  console.log(JSON.stringify(report, null, 2));
  if (opts.strict && !report.ok) process.exit(2);
}

main().catch((err) => {
  console.error(`audit_vector error: ${err.stack || err.message}`);
  process.exit(1);
});
