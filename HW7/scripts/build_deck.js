// Build T7_Slides.pptx: the T7 report as slides (course work doc, imported into Google Slides).
// 10 main slides mapped to the T7 criteria C1.1–C2.4, then an appendix (search log, screening decisions, extraction data, references).
// Numbers come from the final report; references are read from report/T7_final_report.md.
// Usage: NODE_PATH=<dir with pptxgenjs> PPTX_SKILL=<pptx skill dir> node scripts/build_deck.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ROOT = path.join(__dirname, "..");
const OUT = path.join(ROOT, "T7_Slides.pptx");
const HEX = { ink: "1F1F1F", muted: "5C5C5C", faint: "9A9A9A", rule: "DADAD6", panel: "F3F3F1", accent: "B4441B", accent2: "3A3A3A" };
const THEME = {
  name: "T7 Technical Minimal",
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
pres.title = "T7: Can We Certify Verifier and Reviewer Agents?";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "Title",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.3, w: 8.8, h: 1.6, fontSize: 34, bold: true,
      color: C.background1, align: "left", valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.1, w: 8.8, h: 1.2, fontSize: 15,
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
  text(s, runs, x + 0.14, y + 0.1, w - 0.28, h - 0.2);
}
function table(s, rows, x, y, w, colW, fontSize = 10, o = {}) {
  const head = rows[0].map((t) => ({ text: t, options: { bold: true, color: C.text1, fill: { color: C.background2 } } }));
  const body = rows.slice(1).map((r) => r.map((t, i) => ({ text: t, options: { bold: i === 0 && !o.plainFirst,
    color: i === 0 ? C.text1 : C.text2 } })));
  s.addTable([head, ...body], { x, y, w, colW, fontSize, fontFace: THEME.bodyFontFace, valign: "middle",
    border: { type: "solid", pt: 0.5, color: HEX.rule }, margin: o.margin || [2, 5, 2, 5], objectName: oid("table") });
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
  ], x + 0.1, y + 0.08, w - 0.2, h - 0.16);
}
function arrow(s, x, y, w, h, ch = "›") {
  text(s, ch, x, y, w, h, { fontSize: 18, color: C.accent3, align: "center", valign: "middle" });
}
// horizontal bars drawn with shapes; rows: [label, [[value, color, labelInside], ...]] (several values = stacked segments)
function hbars(s, x, y, w, title, rows, max, o = {}) {
  const labW = o.labW || 1.6, rowH = o.rowH || 0.42, barH = rowH * 0.62, barW = w - labW - 0.5;
  text(s, title, x, y, w, 0.3, { fontSize: 11, bold: true, color: C.text1 });
  rows.forEach(([lab, segs], i) => {
    const ry = y + 0.4 + i * rowH;
    text(s, lab, x, ry, labW - 0.1, barH, { fontSize: o.labSize || 10.5, valign: "middle" });
    let bx = x + labW;
    segs.forEach(([v, col, inLabel]) => {
      const bw = (barW * v) / max;
      s.addShape(pres.shapes.RECTANGLE, { x: bx, y: ry, w: bw, h: barH, fill: { color: col }, line: { type: "none" }, objectName: oid("bar") });
      if (inLabel && bw > 0.3) text(s, String(v), bx, ry, bw, barH, { fontSize: 10, bold: true, color: C.background1, align: "center", valign: "middle" });
      bx += bw;
    });
    if (segs.length === 1) text(s, String(segs[0][0]), bx + 0.06, ry, 0.5, barH, { fontSize: 10.5, bold: true, color: C.text1, valign: "middle" });
  });
}

// ======================= MAIN (10 slides) =======================

// ---------- 1. Question and answer
{
  const s = slide("T7 · TOPIC 3 · CS 598 · 2026-10-26", "Can we certify the performance and independence of AI checkers?");
  text(s, [
    { text: "Objective", options: { bold: true, fontSize: 13, color: C.text1, breakLine: true } },
    { text: "Measure how reliably a verifier or reviewer agent performs in a systematic review (SR): its error rates against experts, whether its errors are independent of the first agent's, and a confidence level for its outputs.", options: { breakLine: true } },
    { text: " ", options: { breakLine: true } },
    { text: "RQ1", options: { fontFace: MONO, bold: true, color: C.accent1 } },
    { text: "  How is performance measured against experts?", options: { breakLine: true } },
    { text: "RQ2", options: { fontFace: MONO, bold: true, color: C.accent1 } },
    { text: "  How is independence of errors measured?", options: { breakLine: true } },
    { text: "RQ3", options: { fontFace: MONO, bold: true, color: C.accent1 } },
    { text: "  Which calibration or guarantee methods make it a certificate?" },
  ], 0.5, 1.4, 4.6, 3.6, { fontSize: 12.5 });
  panel(s, 5.4, 1.4, 4.1, 3.6, C.accent6);
  text(s, [
    { text: "ANSWER", options: { fontFace: MONO, bold: true, fontSize: 11, color: C.accent1, breakLine: true } },
    { text: "Partially", options: { bold: true, fontSize: 28, color: C.text1, breakLine: true } },
    { text: "Performance: certifiable only under conditions; certificates go stale after model updates", options: { bullet: { indent: 10 }, breakLine: true } },
    { text: "Independence: measurable, violated wherever measured, never corrected for", options: { bullet: { indent: 10 }, breakLine: true } },
    { text: "SR tools: the least statistically developed approach", options: { bullet: { indent: 10 } } },
  ], 5.6, 1.55, 3.7, 3.35, { fontSize: 12.5, paraSpaceAfter: 7 });
}

// ---------- 2. Method
{
  const s = slide("C1.2 · AUDITABILITY", "Method: five sources, explicit criteria, fixed extraction schema");
  table(s, [
    ["Source", "Query (exact strings in search_log.csv)", "Date", "Records"],
    ["S2 · FA1", "LLM × {judge, verifier, annotator} × {expert agreement, correlated errors, calibration, conformal, guarantee}; no SR terms", "10-25", "6,217"],
    ["S2 · FB1", "{systematic review, screening, data extraction, risk of bias} × LLM × {agreement, κ, recall, validation}", "10-25", "2,745"],
    ["Snowballing", "All papers citing Jung et al. 2024 or Kim et al. 2025", "10-25", "199"],
    ["T5 pool", "T5 records passing the T7 keyword filter", "10-25", "1,977"],
    ["Asta", "Deep search with one protocol prompt (verbatim in log)", "10-26", "249"],
  ], 0.5, 1.35, 5.7, [1.05, 3.35, 0.6, 0.7], 9.5);
  text(s, [
    { text: "Filters: ", options: { bold: true, color: C.text1 } },
    { text: "2022 onwards; no venue or citation threshold.  ", options: {} },
    { text: "Recall: ", options: { bold: true, color: C.text1 } },
    { text: "4/9 seed papers reached screening (independent check).", options: {} },
  ], 0.5, 4.45, 5.7, 0.55, { fontSize: 10.5 });
  card(s, 6.45, 1.35, 3.05, 1.75, "Include if all hold", [
    "An LLM judges, verifies, screens or reviews",
    "Reliability measured: vs humans, error correlation, calibration or guarantee",
    "2022+; else exclude with code E1–E7",
  ], { bodySize: 10 });
  card(s, 6.45, 3.25, 3.05, 1.75, "Extract per paper", [
    "Setting, SR step; what is checked; independence; human role",
    "Reference, metrics, results, guarantee, cost, limits, SR transfer",
    "2 quotes each: 66/66 verbatim",
  ], { bodySize: 10 });
}

// ---------- 3. PRISMA and sampling
{
  const s = slide("C1.1 · PRISMA  ·  C1.3 · SAMPLE", "PRISMA flow and sampling: 11,387 records → 32 studies");
  const main = [
    ["Identified", "11,387", "S2 FA1 6,217 · S2 FB1 2,745 · Asta 249 · snowballing 199 · T5 pool 1,977"],
    ["Screened (title/abstract)", "1,544", ""],
    ["Qualified (I 808 + M 241)", "1,049", ""],
    ["Full text assessed", "33", "49 sought · 15 not retrieved, replaced in sampling order"],
    ["Included in synthesis", "32", "2022–24: 6 · 2025: 8 · 2026: 18"],
  ];
  const side = [
    "Removed: 9,754 by keyword filter (automation) · 89 duplicates",
    "Excluded 495: E2 no judge role 282 · E4 secondary literature 143 · E1 not LLM 42 · E5 duplicate 14 · E3 reliability not measured 10 · E7 no content 4",
    "Sampled 32 at random (seed 2026), quotas by period and topic group; Jung and Kim included by design",
    "Excluded at full text: 1 (E3: agreement among LLM judges only)",
  ];
  const h = 0.62, gy = 0.12, y0 = 1.35;
  main.forEach(([lab, num, sub], i) => {
    const y = y0 + i * (h + gy), last = i === main.length - 1;
    panel(s, 0.5, y, 4.6, h, last ? C.accent1 : C.background2);
    text(s, num, 0.6, y, 1.2, h, { fontSize: 20, bold: true, color: last ? C.background1 : C.text1, valign: "middle" });
    text(s, [
      { text: lab, options: { bold: true, fontSize: 11, color: last ? C.background1 : C.text1, breakLine: !!sub } },
      ...(sub ? [{ text: sub, options: { fontSize: 9, color: last ? C.background1 : C.text2 } }] : []),
    ], 1.8, y, 3.2, h, { valign: "middle", paraSpaceAfter: 1 });
    if (i < side.length) {
      const sy = y + h - 0.02, hh = gy + 0.5 + (i === 1 ? 0.15 : 0);
      text(s, "→", 5.1, sy - 0.05, 0.35, gy + 0.3, { fontSize: 12, color: C.accent3, align: "center" });
      s.addShape(pres.shapes.RECTANGLE, { x: 5.45, y: sy - 0.08, w: 4.05, h: hh, fill: { color: i === 2 ? C.accent6 : C.background1 },
        line: { color: HEX.rule, width: 0.75, dashType: "dash" }, objectName: oid("excl") });
      text(s, side[i], 5.55, sy - 0.05, 3.85, hh - 0.05, { fontSize: 9, valign: "middle" });
    }
  });
}

// ---------- 4. Screening audit
{
  const s = slide("C1.2 · SCREENING AUDIT", "We audited our AI screener, and the audit found escapes");
  const stats = [["κ = 0.37", "AI vs blind human check (30 records)"], ["7 / 20", "AI exclusions that were eligible"], ["≤ 0.558", "escape rate, one-sided 95% bound"]];
  stats.forEach(([big, small], i) => text(s, [
    { text: big, options: { bold: true, fontSize: 26, color: i === 1 ? C.accent1 : C.text1, breakLine: true } },
    { text: small, options: { fontSize: 10.5 } },
  ], 0.5 + i * 1.6, 1.4, 1.5, 1.2));
  text(s, [
    { text: "Root cause: ", options: { bold: true, color: C.text1 } },
    { text: "the screener read only the first 700 characters of each abstract; evidence of certification usually comes later.", options: { breakLine: true } },
    { text: "Fix: ", options: { bold: true, color: C.text1 } },
    { text: "re-screened 254 exclusions on the full abstract → 110 changed; qualified pool 925 → 1,049.", options: { breakLine: true } },
    { text: "Lesson: ", options: { bold: true, color: C.accent1 } },
    { text: "the AI was consistent and gave reasons; only an independent human audit revealed the error.", options: {} },
  ], 0.5, 2.85, 4.7, 2.1, { fontSize: 11.5, paraSpaceAfter: 7 });
  panel(s, 5.4, 1.35, 4.1, 3.6);
  hbars(s, 5.6, 1.5, 3.7, "Blind check after adjudication", [
    ["AI included (10)", [[9, C.accent3, true], [1, C.accent1, true]]],
    ["AI excluded (20)", [[13, C.accent3, true], [7, C.accent1, true]]],
  ], 20, { labW: 1.25, rowH: 0.7 });
  text(s, [
    { text: "■ ", options: { color: C.accent3 } }, { text: "confirmed   ", options: {} },
    { text: "■ ", options: { color: C.accent1 } }, { text: "wrong (escape)", options: {} },
  ], 5.6, 3.45, 3.7, 0.3, { fontSize: 10 });
  text(s, "Inclusions were reliable (9/10); exclusions were not. Exclusions are where an SR loses studies.",
    5.6, 3.85, 3.7, 0.9, { fontSize: 10.5 });
}

// ---------- 5. Comparison of approaches
{
  const s = slide("C1.4 · FINDINGS", "Four approaches: method, results, strengths, limitations");
  table(s, [
    ["Approach", "Method", "Key result", "Strengths", "Limitations", "Evidence A/B/C"],
    ["Agreement with experts (9)", "Accuracy, F1, κ, ρ vs raters; system-level τ [P03, P06, P17, P23]",
      "F1 0.908 on citation relevance [P06]; plots ρ > 0.83, essays ≈ 0 [P23]", "Cheap; reuses labels; shows where judges fail",
      "Point estimates; agreement ≠ validity [P16]", "0 / 7 / 2"],
    ["Independence of errors (6)", "Agreement when both wrong vs chance; debate dynamics [P02, P08, P14, P21]",
      "~60% same wrong answer vs 1/3 chance [P02]; unanimity 39.5% → 95.2% after debate [P14]", "Only test of the dual-review assumption",
      "Non-SR settings; measured, never corrected", "1 / 4 / 1"],
    ["Calibration & guarantees (10)", "Selective judging, conformal sets, exact bounds, escalation [P01, P13, P27r, P30]",
      ">80% human agreement at ~80% coverage [P01]; coverage 0.92 → 0.61 after updates [P30]", "Finite-sample guarantees; defines escalation",
      "Assumes calibration = use; certifies agreement, not truth", "6 / 3 / 1"],
    ["SR-native validation (7)", "Recall/specificity vs past reviews; blind expert audit [P20r, P25, P26r]",
      "Recall 1.00 (CI 0.98–1.00), specificity 0.61 [P25]; recall 0.838 → 0.235 by model version [P20r]", "Real SR data; usable as first-pass filter",
      "1–10 reviews; no guarantee for the next review", "0 / 2 / 5"],
  ], 0.5, 1.3, 9, [1.35, 1.95, 2.05, 1.35, 1.5, 0.8], 10.5);
  note(s, "Evidence: A = formal guarantee validated on a reference · B = empirical on > 1 dataset · C = single dataset or no reference. Per-paper data: Appendix C and report PDF.", 4.95);
}

// ---------- 6. Answer to RQs
{
  const s = slide("C1.4 · FINDINGS", "Answer: measured often, certified rarely, independence ignored");
  const rqs = [
    ["RQ1", "Performance: measured well, rarely certified", "Agreement and recall with CIs dominate; equal F1 can hide different false-pass rates [P06]"],
    ["RQ2", "Independence: measurable, usually violated", "Errors correlate across providers [P02, P21]; no study corrects a guarantee for it"],
    ["RQ3", "Certificates: exist, but conditional", "PAC, conformal, exact bounds [P01, P24, P13] assume calibration = use and go stale [P30]"],
  ];
  rqs.forEach(([id, hd, bd], i) => {
    const y = 1.4 + i * 1.2;
    text(s, id, 0.5, y, 0.6, 0.4, { fontFace: MONO, bold: true, fontSize: 14, color: C.accent1 });
    text(s, [
      { text: hd, options: { bold: true, fontSize: 13, color: C.text1, breakLine: true } },
      { text: bd, options: { fontSize: 11 } },
    ], 1.15, y, 3.95, 1.1);
  });
  panel(s, 5.35, 1.35, 4.15, 3.65);
  hbars(s, 5.5, 1.45, 3.9, "Studies (of 32) with each property", [
    ["Human reference", [[20, C.accent2]]],
    ["Formal guarantee", [[7, C.accent2]]],
    ["SR-native setting", [[7, C.accent2]]],
    ["Independence measured", [[6, C.accent1]]],
    ["Drift across updates", [[2, C.accent1]]],
  ], 32, { labW: 1.55, rowH: 0.5, labSize: 10 });
  text(s, "None of the 7 SR studies gives a guarantee or tests independence between AI reviewers.", 5.5, 4.45, 3.9, 0.5, { fontSize: 10 });
}

// ---------- 7. Insights
{
  const s = slide("C1.5 · INSIGHTS", "Four non-obvious insights");
  const ins = [
    ["Agreement is not validity", "More consensus raised systemic exclusion from 5.6% to 17.3% [P08]; after debate every wrong call was unanimous [P14]. Two AIs agreeing is weaker evidence than it looks."],
    ["Certificates expire silently", "Coverage fell 0.92 → 0.61 while accuracy moved < 3 points [P30]; recall 0.838 → 0.235 across model versions [P20r]. A living review must re-check after every update."],
    ["Checkers' own failures escape", "Skipped checks were logged as passes [P13]. Our screener's 700-character truncation was the same kind of failure, caught only by audit."],
    ["Validity depends on the task", "Same judges: ρ > 0.83 on plots, ≈ 0 on essays [P23]. A screening certificate does not carry over to risk-of-bias assessment."],
  ];
  ins.forEach(([hd, bd], i) => {
    const x = 0.5 + (i % 2) * 4.6, y = 1.4 + Math.floor(i / 2) * 1.85;
    panel(s, x, y, 4.4, 1.65);
    text(s, String(i + 1).padStart(2, "0"), x + 0.15, y + 0.12, 0.5, 0.4, { fontFace: MONO, bold: true, fontSize: 16, color: C.accent1 });
    text(s, [
      { text: hd, options: { bold: true, fontSize: 14, color: C.text1, breakLine: true } },
      { text: bd, options: { fontSize: 11 } },
    ], x + 0.65, y + 0.12, 3.6, 1.45, { paraSpaceAfter: 4 });
  });
}

// ---------- 8. Gaps
{
  const s = slide("C2.1 · GAP ANALYSIS", "Gaps between current methods and SR needs, by workflow step");
  table(s, [
    ["SR step", "What exists (sample)", "Gap"],
    ["Search", "Retrieval recall vs one manual NMA [P32r]", "No completeness certificate; AI search tools share corpora, so recall estimates are biased"],
    ["Screening", "Recall CIs on past reviews [P25, P20r, P28r]; blind audit [P26r]", "No per-review guarantee; thresholds tuned on test data; version drift unmonitored"],
    ["Extraction", "Human-verified voting [P15]; false-pass rates [P06]", "No escape bound on natural errors (verbatim quote, wrong claim)"],
    ["Risk of bias", "None of the 32 studies", "No validated verifier; screening certificates do not transfer [P23]"],
    ["Synthesis", "Item vs conclusion agreement [P04, P17]", "Verifier errors never propagated to conclusions"],
    ["All steps", "Dependence measured [P02, P08, P14]; drift [P30]", "No dependence-corrected guarantee; no update protocol for living reviews"],
  ], 0.5, 1.35, 9, [1.3, 3.3, 4.4], 12);
}

// ---------- 9. Proposal
{
  const s = slide("C2.2 · PROPOSED APPROACH", "Dependence-aware, drift-checked escape-rate certificates");
  text(s, "Claim per SR step, verifier and version: P(verifier passes a wrong output) ≤ u with 95% confidence.",
    0.5, 1.28, 9, 0.3, { fontSize: 11.5, color: C.text1, bold: true });
  const steps = [
    ["01", "Audit", "Stratified sample → Clopper–Pearson bound u"],
    ["02", "Correct", "Combine checks as e1·P(e2|e1), not e1·e2"],
    ["03", "Accept / escalate", "Auto-accept only certified items"],
    ["04", "Re-check", "New labelled buffer on every model or prompt update"],
    ["05", "Propagate", "Flag conclusions the escapes could flip"],
  ];
  const w = 1.62, gx = 0.225;
  steps.forEach(([n, hd, bd], i) => {
    const x = 0.5 + i * (w + gx);
    step(s, x, 1.7, w, 1.3, n, hd, bd, { bodySize: 10 });
    if (i < steps.length - 1) arrow(s, x + w, 1.7, gx, 1.3);
  });
  card(s, 0.5, 3.2, 4.4, 1.75, "Why step 02 matters", [
    "First check misses 10%; the second shares its errors, P(e2|e1) = 0.6 [P02]",
    "Assuming independence claims 1%; the true miss rate is 6%",
    "So: second checker decides blind [P14] and verifies by another route [P31]",
  ], { bodySize: 10.5 });
  panel(s, 5.1, 3.2, 4.4, 1.75);
  hbars(s, 5.25, 3.28, 4.1, "Expert hours per monthly update (estimate)", [
    ["Verify every paper (T6)", [[180, C.accent3]]], ["Certificates", [[22, C.accent1]]],
  ], 180, { labW: 1.55, rowH: 0.55 });
}

// ---------- 10. Evaluation and limitations
{
  const s = slide("C2.3 · EVALUATION  ·  C2.4 · LIMITATIONS", "Evaluation plan, and what the certificate cannot guarantee");
  card(s, 0.5, 1.35, 4.5, 3.6, "Evaluation plan", [
    "Data: CLEF TAR 2017–19, SYNERGY, SESR-Eval, Cochrane reviews, our T5/T7 audit labels",
    "Coverage: realised escape rate vs claimed bound on later reviews",
    "Dependence: paired AI checkers, corrected vs naive combined escape",
    "Drift: swap model versions; detection delay and coverage after re-check",
    "Baselines: full human check, κ only, two-model agreement, Trust-or-Escalate [P01]",
    "Success: bound holds after updates at < 20% of full-check hours",
  ], { bodySize: 12, headSize: 14 });
  card(s, 5.2, 1.35, 4.3, 3.6, "Limitations", [
    "Not truth: bounds disagreement with experts, who also err",
    "Sudden shifts between two re-checks go undetected",
    "Rare errors: a 1% bound needs ~300 clean audits",
    "Early in a review, P(e2|e1) rests on few wrong items",
    "This survey: AI screener audited on 30 records; seed recall 4/9; extraction fields not human-verified",
  ], { bodySize: 12, headSize: 14, headColor: C.accent1 });
}

// ======================= APPENDIX =======================
{
  const s = slide("APPENDIX A · SEARCH LOG", "Search log");
  table(s, [
    ["ID", "Date", "Tool", "Returned", "Filters"],
    ["PA1 (pilot)", "2026-10-25", "S2 bulk, Q-A", "6,217 (1,000 read)", "≥ 2022; no field or citation filter"],
    ["PB1 (pilot)", "2026-10-25", "S2 bulk, Q-B", "2,745 (1,000 read)", "≥ 2022; no field or citation filter"],
    ["FA1", "2026-10-25", "S2 bulk, Q-A", "6,217", "≥ 2022; keyword filter v3 → 859 kept"],
    ["FB1", "2026-10-25", "S2 bulk, Q-B", "2,745", "≥ 2022; keyword filter → 308 kept"],
    ["SN1", "2026-10-25", "S2 citations of Jung, Kim", "199", "none (one iteration)"],
    ["T5P", "2026-10-25", "T5 records_dedup.csv", "1,977", "keyword filter v3 → 18 kept"],
    ["A1", "2026-10-26", "Asta deep search", "249", "date in prompt; 53 already found, 196 new"],
  ], 0.5, 1.35, 9, [1.2, 1.15, 2.35, 1.6, 2.7], 12);
  note(s, "Exact query strings and raw exports: search_log.csv, raw_exports/, asta/A1.json. Protocol and deviations: protocol.md (v1.4).", 4.55);
}
{
  const s = slide("APPENDIX B · SCREENING DECISIONS", "Screening decisions");
  table(s, [
    ["Decision", "Records", "Made by"],
    ["Include (I)", "808", "AI screen 1,272 · full-abstract re-screen 262 · adjudication 10"],
    ["Maybe (M)", "241", "Maybe goes to full text, like Include"],
    ["E2 not a judge role", "282", ""],
    ["E4 secondary literature", "143", ""],
    ["E1 not LLM-based", "42", ""],
    ["E5 duplicate", "14", ""],
    ["E3 reliability not measured", "10", ""],
    ["E7 no content", "4", ""],
  ], 0.5, 1.35, 5.2, [2.1, 0.8, 2.3], 11);
  card(s, 6.0, 1.35, 3.5, 3.2, "Where every decision is", [
    "screening_final.csv: final decision for all 1,544 records",
    "screening_ai.csv: AI decision + reason",
    "screening_human_t7.csv: blind check (30)",
    "screening_adjudication.csv · screening_rescreen.csv",
    "Full per-record table: report PDF, Appendix C2",
  ], { bodySize: 11 });
}
{
  const s = slide("APPENDIX C · EXTRACTION DATA", "Extraction data: schema and one example record");
  text(s, [
    { text: "Fields per paper (32 rows): ", options: { bold: true, color: C.text1 } },
    { text: "setting, SR step, object, method, independence, reference, guarantee, human role, evaluation, cost, limitations, transferability, approach, 2 verbatim quotes.", options: { breakLine: true } },
    { text: "Files: ", options: { bold: true, color: C.text1 } },
    { text: "extraction.jsonl (all fields) · quote_checks.csv (66/66 verbatim) · full 32-row table in the report PDF, Appendix E.", options: {} },
  ], 0.5, 1.3, 9, 1.1, { fontSize: 11, paraSpaceAfter: 5 });
  const ex = JSON.parse(fs.readFileSync(path.join(ROOT, "extraction.jsonl"), "utf8").split("\n")[0]);
  const f = ["setting", "method_what", "independence", "reference", "guarantee", "human_role", "evaluation", "limitations", "transferability"];
  table(s, [["Example: P01 (Jung et al. 2024)", ""], ...f.map((k) => [k.replace("_what", "").replace("_", " "), ex[k]])],
    0.5, 2.4, 9, [1.4, 7.6], 8.5, { margin: [1, 4, 1, 4] });
}
{
  const md = fs.readFileSync(path.join(ROOT, "report", "T7_final_report.md"), "utf8");
  const refs = [...md.matchAll(/^- \*\*(P\d+r?)\*\* (.+)$/gm)].map((m) => [m[1], m[2]]);
  [[0, 16], [16, refs.length]].forEach(([a, b], k) => {
    const s = slide("APPENDIX D · REFERENCES", `Included studies (${k + 1}/2)`);
    text(s, refs.slice(a, b).flatMap(([id, ref], i, arr) => [
      { text: id + "  ", options: { fontFace: MONO, bold: true, color: C.accent1 } },
      { text: ref, options: { breakLine: i < arr.length - 1 } },
    ]), 0.5, 1.3, 9, 3.85, { fontSize: 9, paraSpaceAfter: 3 });
  });
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
