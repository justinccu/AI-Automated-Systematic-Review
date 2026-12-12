// Build the T11 progress-update slides (meeting of Dec 9, 2026). Numbers come from outputs/t11_*.md and PROTOCOL_T11.md;
// palette and helpers are copied from build_t10_deck.js so the course decks read as one document.
// Usage: NODE_PATH=<dir with pptxgenjs> PPTX_SKILL=<pptx skill dir> node scripts/build_t11_update.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ROOT = path.join(__dirname, "..");
const OUT = path.join(ROOT, "..", "HW11", "T11_progress_1209.pptx");
// Python writes NaN for undefined rates; read it as null
const R = (f) => JSON.parse(require("fs").readFileSync(path.join(ROOT, "outputs", f), "utf8").replace(/\bNaN\b/g, "null"));
// Same palette as the T7 deck, so the course deck reads as one document.
const HEX = { ink: "1F1F1F", muted: "5C5C5C", faint: "9A9A9A", rule: "DADAD6", panel: "F3F3F1", accent: "B4441B", accent2: "3A3A3A" };
const THEME = {
  name: "T10 Technical Minimal",
  headFontFace: "Arial",
  bodyFontFace: "Arial",
  colors: {
    dk1: HEX.ink, lt1: "FFFFFF", dk2: HEX.muted, lt2: HEX.panel,
    accent1: HEX.accent, accent2: HEX.accent2, accent3: HEX.faint, accent4: HEX.rule,
    accent5: "7A2E12", accent6: "EFE3DC", hlink: HEX.accent, folHlink: "7A2E12",
  },
};
const MONO = "Courier New";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Task T11 progress update: testing the certifier, and what unlabeled data can tell us";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "Title",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "tag", type: "body", x: 0.6, y: 0.9, w: 8.8, h: 0.4, fontFace: MONO, fontSize: 14,
      bold: true, color: C.accent1, align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.35, w: 8.8, h: 1.7, fontSize: 32, bold: true,
      color: C.background1, align: "left", valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.25, w: 8.8, h: 1.5, fontSize: 14,
      color: C.accent4, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Content",
  background: { color: C.background1 },
  slideNumber: { x: 9.0, y: 5.25, w: 0.6, h: 0.22, fontFace: MONO, fontSize: 9, color: C.accent3, align: "right" },
  objects: [
    { placeholder: { options: { name: "tag", type: "body", x: 0.5, y: 0.28, w: 9, h: 0.25, fontFace: MONO, fontSize: 11,
      bold: true, color: C.accent1, align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.55, w: 9, h: 0.6, fontSize: 24, bold: true,
      color: C.text1, align: "left", valign: "top", margin: 0 }, text: "" } },
  ],
});

let uid = 0;
const oid = (p) => `${p}-${++uid}`;
function slide(tag, title) {
  const s = pres.addSlide({ masterName: "Content" });
  s.addText(tag, { placeholder: "tag" });
  s.addText(title, { placeholder: "title" });
  return s;
}
function text(s, runs, x, y, w, h, o = {}) {
  s.addText(runs, { x, y, w, h, margin: 0, valign: "top", isTextBox: true, fontSize: 12, color: C.text2, paraSpaceAfter: 3,
    objectName: oid("txt"), ...o });
}
function panel(s, x, y, w, h, fill) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill || C.background2 }, line: { type: "none" }, objectName: oid("panel") });
}
// card: tinted panel with a bold head line and body runs (string or list of bullet strings)
function card(s, x, y, w, h, head, body, o = {}) {
  panel(s, x, y, w, h, o.fill);
  const runs = [{ text: head, options: { bold: true, fontSize: o.headSize || 13, color: o.headColor || C.text1, breakLine: true } }];
  const items = Array.isArray(body) ? body : [body];
  items.forEach((t, i) => runs.push({ text: t, options: { fontSize: o.bodySize || 11, color: C.text2,
    bullet: Array.isArray(body) ? { indent: 10 } : false, breakLine: i < items.length - 1 } }));
  text(s, runs, x + 0.14, y + 0.1, w - 0.28, h - 0.2, { paraSpaceAfter: o.space || 3 });
}
function table(s, rows, x, y, w, colW, fontSize = 10, o = {}) {
  const head = rows[0].map((t) => ({ text: t, options: { bold: true, color: C.text1, fill: { color: C.background2 } } }));
  const body = rows.slice(1).map((r, ri) => r.map((t, i) => ({ text: t, options: {
    bold: (i === 0 && !o.plainFirst) || (o.boldRow === ri),
    color: i === 0 || o.boldRow === ri ? C.text1 : C.text2,
    fill: o.boldRow === ri ? { color: C.accent6 } : undefined } })));
  s.addTable([head, ...body], { x, y, w, colW, fontSize, fontFace: THEME.bodyFontFace, valign: "middle",
    border: { type: "solid", pt: 0.5, color: HEX.rule }, margin: o.margin || [3, 5, 3, 5], objectName: oid("table") });
}
function note(s, t, y = 5.05) {
  text(s, t, 0.5, y, 8.3, 0.3, { fontSize: 9, color: C.accent3 });
}
// numbered step box used in flow diagrams
function step(s, x, y, w, h, num, head, body, o = {}) {
  panel(s, x, y, w, h, o.fill);
  text(s, [
    { text: num, options: { fontFace: MONO, bold: true, fontSize: 11, color: C.accent1, breakLine: true } },
    { text: head, options: { bold: true, fontSize: o.headSize || 12, color: C.text1, breakLine: true } },
    { text: body, options: { fontSize: o.bodySize || 10, color: C.text2 } },
  ], x + 0.1, y + 0.08, w - 0.2, h - 0.16, { paraSpaceAfter: 4 });
}
function arrow(s, x, y, w, h, ch = "›") {
  text(s, ch, x, y, w, h, { fontSize: 18, color: C.accent3, align: "center", valign: "middle" });
}

const pct = (x) => (x === null || x === undefined || Number.isNaN(x) ? "n/a" : `${(100 * x).toFixed(1)}%`);

// ---------- data and drawing helpers for this deck
const SCORES = R("scores_t10.json");
const SPLITS = JSON.parse(require("fs").readFileSync(path.join(ROOT, "data", "splits_t10.json"), "utf8"));
const rOf = (t) => SCORES[t].pairs.C2.r;
function upper(v, alpha = 0.1) {
  const s = [...v].sort((a, b) => a - b);
  return s[Math.ceil((s.length + 1) * (1 - alpha)) - 1];
}
// dots sorted left to right, height = r; dashed line at U, optional accent line at tau
function strip(s, vals, x0, y0, w, h, maxR, U, o = {}) {
  const items = [...vals].sort((a, b) => a - b);
  s.addShape(pres.shapes.LINE, { x: x0, y: y0 + h, w, h: 0, line: { color: HEX.rule, width: 1 }, objectName: oid("axis") });
  const lineAt = (v, color, dash, label, lw) => {
    const y = y0 + h - (v / maxR) * h;
    s.addShape(pres.shapes.LINE, { x: x0, y, w, h: 0, line: { color, width: lw || 0.75, dashType: dash }, objectName: oid("ref") });
    if (label) text(s, label, x0 + w + 0.04, y - 0.1, 0.9, 0.2, { fontSize: 8, color: color === HEX.ink ? C.text1 : C.accent1, bold: true });
  };
  if (U !== undefined && U !== null) lineAt(U, HEX.ink, "dash", o.uLabel === undefined ? `U ${(100 * U).toFixed(1)}%` : o.uLabel);
  if (o.tau) lineAt(o.tau, HEX.accent, "solid", "τ 5%", 0.75);
  items.forEach((r, i) => {
    const cx = x0 + (i + 0.5) * (w / items.length), cy = y0 + h - (Math.min(r, maxR) / maxR) * h;
    const hi = o.mark ? o.mark(r) : false;
    const d = o.dot || 0.08;
    s.addShape(pres.shapes.OVAL, { x: cx - d / 2, y: cy - d / 2, w: d, h: d, fill: { color: hi ? HEX.accent : "8C8C8C" },
      line: { color: "FFFFFF", width: 0.5 }, objectName: oid("dot") });
  });
}
// horizontal bar with a label on the left and the value on the right
function hbar(s, label, val, max, x, y, wLab, wBar, color, fmt) {
  text(s, label, x, y, wLab, 0.22, { fontSize: 9, valign: "middle" });
  s.addShape(pres.shapes.RECTANGLE, { x: x + wLab, y: y + 0.03, w: Math.max(0.02, (val / max) * wBar), h: 0.16,
    fill: { color }, line: { type: "none" }, objectName: oid("bar") });
  text(s, fmt(val), x + wLab + (val / max) * wBar + 0.05, y, 0.7, 0.22, { fontSize: 9, bold: true, color: C.text1, valign: "middle" });
}
function chip(s, x, y, w, h, t, on) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: on ? HEX.accent : HEX.panel }, line: { color: on ? HEX.accent : HEX.rule, width: 0.75 },
    objectName: oid("chip") });
  text(s, t, x + 0.05, y + 0.03, w - 0.1, h - 0.06, { fontSize: 9, align: "center", valign: "middle", color: on ? "FFFFFF" : C.text2, bold: on });
}

function buildDeck() {
  const all = Object.keys(SCORES).map(rOf);
  const maxR = Math.ceil(Math.max(...all) * 10) / 10;

  // ---------- 1. What we compute
  {
    const s = slide("1 · WHAT WE COMPUTE", "The two agents miss mostly the same studies, so U stays high");
    // left: who misses what (pooled over 1,896 included studies)
    panel(s, 0.5, 1.25, 4.35, 3.2);
    text(s, [{ text: "Who misses what", options: { bold: true, fontSize: 11, color: C.text1, breakLine: true } },
      { text: "1,896 finally included studies in 80 reviews", options: { fontSize: 9 } }], 0.62, 1.32, 4.1, 0.45);
    s.addShape(pres.shapes.OVAL, { x: 0.85, y: 1.95, w: 2.1, h: 1.45, fill: { color: "8C8C8C", transparency: 70 }, line: { color: "5C5C5C", width: 1 }, objectName: oid("venn") });
    s.addShape(pres.shapes.OVAL, { x: 2.1, y: 1.95, w: 2.4, h: 1.45, fill: { color: HEX.accent, transparency: 75 }, line: { color: HEX.accent, width: 1 }, objectName: oid("venn") });
    text(s, "e₁ DeepSeek 7.4%", 0.85, 1.75, 1.8, 0.2, { fontSize: 9, bold: true, color: C.text1 });
    text(s, "e₂ Kimi 9.1%", 3.2, 1.75, 1.3, 0.2, { fontSize: 9, bold: true, color: C.accent1, align: "right" });
    text(s, [{ text: "1.9%", options: { bold: true, fontSize: 12, color: C.text1, breakLine: true } }, { text: "36", options: { fontSize: 9 } }], 1.05, 2.4, 0.9, 0.5, { align: "center" });
    text(s, [{ text: "5.5%", options: { bold: true, fontSize: 15, color: C.accent1, breakLine: true } }, { text: "105 = r", options: { fontSize: 9, bold: true } }], 2.1, 2.35, 0.85, 0.55, { align: "center" });
    text(s, [{ text: "3.6%", options: { bold: true, fontSize: 12, color: C.text1, breakLine: true } }, { text: "68", options: { fontSize: 9 } }], 3.25, 2.4, 1.0, 0.5, { align: "center" });
    text(s, [{ text: "Overlap = combined escape r: ", options: { bold: true, color: C.text1 } },
      { text: "both exclude, never reaches full text.", options: { breakLine: true } },
      { text: "If independent: 7.4% × 9.1% = 0.68%  →  lift 8.16", options: { bold: true, color: C.accent1, breakLine: true } },
      { text: "Kimi rescues 36 of DeepSeek's 141 misses: R = 0.32 of an independent agent" }],
      0.62, 3.5, 4.1, 0.9, { fontSize: 9.5 });
    // right: bank -> U -> decision
    panel(s, 5.05, 1.25, 4.45, 3.2);
    text(s, [{ text: "① Bank: r of each of 80 reviews", options: { bold: true, fontSize: 11, color: C.text1, breakLine: true } },
      { text: `${all.filter((x) => x === 0).length} reviews at r = 0; a few hard ones miss a lot`, options: { fontSize: 9 } }], 5.17, 1.32, 4.2, 0.45);
    const U80 = upper(all);
    strip(s, all, 5.25, 1.85, 3.3, 1.05, maxR, U80, { tau: 0.05, dot: 0.06, mark: (r) => r > U80 });
    text(s, [{ text: "② U = ⌈(K+1)(1 − α)⌉-th smallest r", options: { bold: true, fontSize: 10.5, color: C.text1, breakLine: true } },
      { text: `K = 80, α = 0.1 → 73rd → U = ${(100 * U80).toFixed(1)}%: a new review's r ≤ U with prob. ≥ 90%`, options: { fontSize: 9 } }],
      5.17, 3.0, 4.2, 0.5);
    text(s, "③ Decision", 5.17, 3.55, 1.0, 0.25, { fontSize: 10.5, bold: true, color: C.text1 });
    chip(s, 5.17, 3.85, 1.35, 0.45, "Pair safe\nU ≤ 5%", false);
    chip(s, 6.6, 3.85, 1.35, 0.45, "One agent\nU₁ or U₂ ≤ 5%", false);
    chip(s, 8.03, 3.85, 1.35, 0.45, "No certificate\n← C2", true);
    panel(s, 0.5, 4.55, 9.0, 0.45);
    text(s, [{ text: "C2: U 17.3%, U₁ 24.3%, U₂ 37.5% (all 80 reviews).  ", options: { bold: true, color: C.text1 } },
      { text: "Held-out check: U from the 37 earlier reviews (23.5%) holds on 42 of 43 later ones (98%). Mean escape (CRC): bound 7.8% vs 4.4% observed." }],
      0.65, 4.6, 8.7, 0.36, { fontSize: 9.5, valign: "middle" });
  }

  // ---------- 2. Professor's requests
  {
    const s = slide("2 · YOUR REQUESTS", "The certifier decides correctly; the bottleneck is the pair");
    const cards = [
      ["12/02", "✗", "Pick the bank by agent behaviour", "Pre-registered round 1: 14 label-free features, 3 blind agents",
        "Profile distance vs escape ρ −0.06 (p 0.33); no gain over the full bank"],
      ["T10 FEEDBACK", "✓", "Does the certifier decide correctly?", "13 real and simulated pairs; time, type, 50 random splits",
        "89.9% correct; every real, dependent and echo pair rejected"],
      ["T10 FEEDBACK", "✓", "Measure independence properly", "Rescue ratio R = rescues ÷ rescues if independent; shuffled control",
        "Independent sims 1.01, echo 0, shuffled 1.00; C2 0.32"],
      ["T10 FEEDBACK", "~", "Test exchangeability directly", "KS / rank-sum on r; classifier two-sample test on profiles",
        "Type is visible (AUC 0.97); r distributions not distinguishable (KS p ≥ 0.38, low power)"],
      ["T10 FEEDBACK", "✓", "How much is lost, not how often", "Conformal risk control on mean escape",
        "Bound 7.8% vs 4.4% observed; holds on every split"]];
    const w = 1.7, gap = 0.125;
    cards.forEach(([tag, mark, head, did, res], i) => {
      const x = 0.5 + i * (w + gap);
      panel(s, x, 1.3, w, 2.95);
      text(s, tag, x + 0.1, 1.38, w - 0.5, 0.22, { fontFace: MONO, fontSize: 9, bold: true, color: C.accent1 });
      text(s, mark, x + w - 0.42, 1.33, 0.35, 0.32, { fontSize: 16, bold: true, align: "right", color: mark === "✗" ? C.accent1 : C.text1 });
      text(s, head, x + 0.1, 1.65, w - 0.2, 0.55, { fontSize: 11, bold: true, color: C.text1 });
      text(s, [{ text: "Did", options: { bold: true, fontSize: 8.5, color: C.accent3, breakLine: true } }, { text: did, options: { fontSize: 9 } }],
        x + 0.1, 2.25, w - 0.2, 0.85);
      text(s, [{ text: "Result", options: { bold: true, fontSize: 8.5, color: C.accent3, breakLine: true } }, { text: res, options: { fontSize: 9.5, bold: true, color: C.text1 } }],
        x + 0.1, 3.1, w - 0.2, 1.1);
    });
    panel(s, 0.5, 4.35, 9.0, 0.5, "EFE3DC");
    text(s, [{ text: "Main finding.  ", options: { bold: true, color: C.text1 } },
      { text: "More reviews tighten U (23.5% with 37 → 17.3% with 80), but U levels off near 17% because 25% of reviews have r > 5%. The bottleneck is the pair, not the bank." }],
      0.65, 4.4, 8.7, 0.4, { fontSize: 10, valign: "middle" });
    note(s, "Correction to T10: with tie-aware ranks, C2 disagreement vs r is +0.14 (p 0.22), not +0.27; no conclusion changes.", 4.95);
  }

  // ---------- 3. Bank: large, not similar
  {
    const s = slide("3 · CHOOSING THE BANK", "A bank should be large, not similar");
    const sides = [
      ["Other type, large bank", "DTA bank (45) → Intervention reviews (35)", SPLITS.type],
      ["Same type, small bank", "Earlier Intervention (10) → later Intervention (25)", SPLITS.time_intervention]];
    sides.forEach(([head, sub, sp], i) => {
      const x = 0.5 + i * 4.6, bank = sp.calibration.map(rOf), test = sp.test.map(rOf), U = upper(bank);
      const held = test.filter((r) => r <= U).length, cov = held / test.length, ok = cov >= 0.9;
      panel(s, x, 1.25, 4.4, 2.55);
      text(s, [{ text: head, options: { bold: true, fontSize: 11.5, color: C.text1, breakLine: true } }, { text: sub, options: { fontSize: 9 } }],
        x + 0.12, 1.32, 4.1, 0.45);
      text(s, `bank (${bank.length})`, x + 0.15, 1.8, 1.5, 0.2, { fontSize: 8, color: C.accent3 });
      strip(s, bank, x + 0.15, 2.0, 1.55, 1.0, maxR, U, { uLabel: "", dot: 0.07 });
      text(s, `new reviews (${test.length})`, x + 2.0, 1.8, 1.8, 0.2, { fontSize: 8, color: C.accent3 });
      strip(s, test, x + 2.0, 2.0, 1.75, 1.0, maxR, U, { dot: 0.07, mark: (r) => r > U });
      text(s, [{ text: `U ${(100 * U).toFixed(1)}%  ·  coverage ${held}/${test.length} = ${(100 * cov).toFixed(0)}% `, options: { bold: true, color: C.text1 } },
        { text: ok ? "✓" : "✗", options: { bold: true, fontSize: 13, color: ok ? C.text1 : C.accent1 } }],
        x + 0.12, 3.25, 4.1, 0.4, { fontSize: 11, valign: "middle" });
    });
    // bottom left: chance of low coverage by bank size
    panel(s, 0.5, 3.95, 4.4, 1.05);
    text(s, "Chance a given bank's coverage falls below 80%", 0.62, 3.99, 4.1, 0.22, { fontSize: 9.5, bold: true, color: C.text1 });
    [["K = 10", 0.107], ["K = 19", 0.083], ["K = 37", 0.013], ["K = 79", 0.006]].forEach(([k, v], i) =>
      hbar(s, k, v, 0.12, 0.62 + (i % 2) * 2.1, 4.25 + Math.floor(i / 2) * 0.33, 0.55, 1.0, i < 2 ? HEX.accent : "8C8C8C", (x) => `${(100 * x).toFixed(1)}%`));
    card(s, 5.1, 3.95, 4.4, 1.05, "Rule for using a bank", [
      "Same agents, prompts and label definition",
      "Then the largest such bank (K ≥ 30); add completed reviews and monitor"], { bodySize: 9.5, headSize: 11 });
  }

  // ---------- 4. Three references
  {
    const s = slide("4 · YOUR THREE REFERENCES", "None estimates our escape, but each explains one finding");
    const cols = [
      ["Garg et al., ICLR 2022 · ATC", "Can we estimate a new review's escape without labels?"],
      ["Jiang et al., ICLR 2022 · GDE", "Is a second agent a second check?"],
      ["Baek et al., NeurIPS 2022 · ALine", "Does the bank apply to a new review?"]];
    cols.forEach(([h, q], i) => {
      const x = 0.5 + i * 3.05;
      panel(s, x, 1.25, 2.9, 3.1);
      text(s, [{ text: h, options: { bold: true, fontSize: 10.5, color: C.text1, breakLine: true } }, { text: q, options: { fontSize: 9, italic: true } }],
        x + 0.12, 1.3, 2.7, 0.55);
    });
    // ATC: two worlds
    s.addTable([
      [{ text: "", options: { fill: { color: HEX.panel } } }, { text: "A", options: { bold: true, fill: { color: "FFFFFF" } } }, { text: "B", options: { bold: true, fill: { color: "FFFFFF" } } }],
      [{ text: "criteria + abstract", options: { fill: { color: "FFFFFF" } } }, { text: "same", options: { fill: { color: "FFFFFF" } } }, { text: "same", options: { fill: { color: "FFFFFF" } } }],
      [{ text: "both agents", options: { fill: { color: "FFFFFF" } } }, { text: "exclude", options: { fill: { color: "FFFFFF" } } }, { text: "exclude", options: { fill: { color: "FFFFFF" } } }],
      [{ text: "Cochrane", options: { fill: { color: "FFFFFF" } } }, { text: "include", options: { bold: true, color: C.accent1, fill: { color: "FFFFFF" } } }, { text: "exclude", options: { fill: { color: "FFFFFF" } } }]],
      { x: 0.62, y: 1.95, w: 2.66, colW: [1.16, 0.75, 0.75], fontSize: 8.5, fontFace: THEME.bodyFontFace, border: { type: "solid", pt: 0.5, color: HEX.rule },
        margin: [2, 4, 2, 4], objectName: oid("table") });
    text(s, [{ text: "Not runnable: no confidence scores. ", options: { bold: true, color: C.text1 } },
      { text: "Prop. 1: without labels, error is identifiable only if p(y|x) is; here y also depends on the team.", options: { breakLine: true } },
      { text: "Use: explains the blind spot (unanimity 95.5% hard vs 95.6% safe)", options: { bold: true, color: C.accent1 } }],
      0.62, 3.05, 2.66, 1.25, { fontSize: 9 });
    // GDE: bars
    text(s, "Two DeepSeek runs, random candidates", 3.67, 1.92, 2.7, 0.2, { fontSize: 8.5, color: C.accent3 });
    hbar(s, "disagree", 0.022, 0.1, 3.67, 2.13, 0.75, 1.5, HEX.accent, (x) => `${(100 * x).toFixed(1)}%`);
    hbar(s, "error", 0.094, 0.1, 3.67, 2.4, 0.75, 1.5, "8C8C8C", (x) => `${(100 * x).toFixed(1)}%`);
    text(s, [{ text: "GDE ✗ ", options: { bold: true, color: C.accent1 } }, { text: "ratio 0.24 (paper: 0.7–1.3)", options: { breakLine: true } },
      { text: "Identity ✓ ", options: { bold: true, color: C.text1 } }, { text: "(e₁ + e₂ − D)/2 = 5.54% = observed both-miss", options: { breakLine: true } },
      { text: "Use: lift 8.16, so high agreement means shared misses", options: { bold: true, color: C.accent1 } }],
      3.67, 2.75, 2.66, 1.55, { fontSize: 9 });
    // ALine: two bar pairs
    text(s, "Mean error (pts): ALine vs assume no shift", 6.72, 1.92, 2.7, 0.2, { fontSize: 8.5, color: C.accent3 });
    text(s, "Later reviews pooled", 6.72, 2.12, 2.6, 0.2, { fontSize: 8.5, bold: true, color: C.text1 });
    hbar(s, "ALine", 0.43, 1.3, 6.72, 2.32, 0.7, 1.4, HEX.accent, (x) => x.toFixed(2));
    hbar(s, "no shift", 1.17, 1.3, 6.72, 2.55, 0.7, 1.4, "8C8C8C", (x) => x.toFixed(2));
    text(s, "One review at a time", 6.72, 2.82, 2.6, 0.2, { fontSize: 8.5, bold: true, color: C.text1 });
    hbar(s, "ALine", 8.59, 9.5, 6.72, 3.02, 0.7, 1.4, HEX.accent, (x) => x.toFixed(2));
    hbar(s, "no shift", 6.98, 9.5, 6.72, 3.25, 0.7, 1.4, "8C8C8C", (x) => x.toFixed(2));
    text(s, [{ text: "Pooled ✓ · per review ✗ · excluded records ✗ (1.15 vs 1.04)", options: { bold: true, color: C.text1, breakLine: true } },
      { text: "Use: future applicability check with many diverse agents", options: { bold: true, color: C.accent1 } }],
      6.72, 3.55, 2.66, 0.75, { fontSize: 9 });
    panel(s, 0.5, 4.45, 9.0, 0.5, "EFE3DC");
    text(s, [{ text: "Common obstacle.  ", options: { bold: true, color: C.text1 } },
      { text: "All three estimate overall accuracy, but escape is rare (367 false includes vs 9 escapes on random candidates), and the agents agree 96–98% while right 89–93%: their errors are shared." }],
      0.65, 4.5, 8.7, 0.4, { fontSize: 9.5, valign: "middle" });
  }
}

(async () => {
  buildDeck();
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
