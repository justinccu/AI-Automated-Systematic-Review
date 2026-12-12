// Build the T10 slides from the numbers in outputs/ (same palette and helpers as the T8 deck builder).
// --draft builds only the ticket-04 tracer slide; --flow the U/coverage flow figure (English + Chinese);
// without either, the 9-slide T10 deck (title + C10.1-C10.5).
// Usage: NODE_PATH=<dir with pptxgenjs> PPTX_SKILL=<pptx skill dir> node scripts/build_t10_deck.js --draft
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ROOT = path.join(__dirname, "..");
const DRAFT = process.argv.includes("--draft");
const FLOW = process.argv.includes("--flow");
const OUT = path.join(ROOT, DRAFT ? "outputs/T10_tracer_draft.pptx" : FLOW ? "outputs/U_coverage_flow.pptx" : "T10_Slides.pptx");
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
pres.title = "Task T10: Evaluating the screening-pair certifier on held-out Cochrane reviews";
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

// ---------- Draft (ticket 04): tracer slide, three units against the dev stand-in bank
function tracerSlide() {
  const t = R("tracer_report.json");
  const s = slide("DRAFT · TRACER (TICKET 04)", "Three held-out reviews run through the whole certifier");
  const names = ["DTA ≤2014", "DTA ≥2015", "Intervention"];
  table(s, [["Unit", "Included", "e₁", "C2 r", "First-agent misses", "Rescued C1 / C2 / C3"],
    ...t.tests.map((u, i) => [`${u.topic} (${names[i]})`, String(u.n_included), pct(u.pairs.C1.e1), pct(u.pairs.C2.r),
      String(u.pairs.C1.x1), `${u.pairs.C1.rescued} / ${u.pairs.C2.rescued} / ${u.pairs.C3.rescued}`])],
    0.5, 1.35, 9, [2.4, 1.0, 1.0, 1.0, 1.6, 2.0], 10);
  table(s, [["Pair", "U₁", "U₂", "ρ [ρ_L]", "U", "Independence", "Decision", "B1 e₁·e₂"],
    ...["C1", "C2", "C3"].map((p) => { const c = t.certificates[p];
      return [p, pct(c.U1), pct(c.U2), `${pct(c.rho)} [${pct(c.rho_L)}]`, pct(c.U), c.independence, c.decision, pct(c.B1)]; })],
    0.5, 2.75, 9, [0.8, 1.0, 1.0, 1.5, 1.0, 1.3, 1.1, 1.3], 10);
  text(s, "Bank = 10 T9 dev reviews as a stand-in (K = 10 forces U to the largest r). Pipeline check only, not a T10 result.",
    0.5, 4.3, 9, 0.4, { fontSize: 10, italic: true, color: C.text2 });
  note(s, "Included-level escape. ρ = pooled rescue rate 1 − P(e₂|e₁); ρ_L one-sided 95% lower bound; pass needs ρ_L ≥ 0.5.");
}

const pc = (x, d = 0) => (x === null || x === undefined ? "n/a" : `${(100 * x).toFixed(d)}%`);

// horizontal bar chart drawn with shapes: rows = [{label, value (0-1), hi (bool), right (text)}]
function hbars(s, rows, x, y, w, rowH, o = {}) {
  const labW = o.labW || 1.7, barW = w - labW - (o.rightW || 1.4);
  const x0 = x + labW;
  rows.forEach((r, i) => {
    const yy = y + i * rowH;
    text(s, r.label, x, yy, labW - 0.08, rowH, { fontSize: 10, color: C.text1, valign: "middle", bold: !!r.hi });
    s.addShape(pres.shapes.RECTANGLE, { x: x0, y: yy + rowH * 0.22, w: barW, h: rowH * 0.56,
      fill: { color: HEX.panel }, line: { type: "none" }, objectName: oid("track") });
    if (r.value > 0) s.addShape(pres.shapes.RECTANGLE, { x: x0, y: yy + rowH * 0.22, w: Math.max(0.02, barW * r.value),
      h: rowH * 0.56, fill: { color: r.hi ? HEX.accent : "8C8C8C" }, line: { type: "none" }, objectName: oid("bar") });
    text(s, r.right, x0 + barW + 0.08, yy, (o.rightW || 1.4) - 0.08, rowH, { fontSize: 9.5, color: C.text2, valign: "middle" });
  });
  if (o.target !== undefined) {
    const tx = x0 + barW * o.target;
    s.addShape(pres.shapes.LINE, { x: tx, y: y - 0.05, w: 0, h: rows.length * rowH + 0.05,
      line: { color: HEX.ink, width: 1, dashType: "dash" }, objectName: oid("target") });
    text(s, o.targetLabel, tx - 0.6, y - 0.27, 1.2, 0.2, { fontSize: 8.5, color: C.text1, align: "center" });
  }
}

function buildDeck() {
  const M = R("results_t10_main.json"), B = R("results_t10_baselines.json"), K = R("results_t10_bank.json");
  const E = R("results_t10_errors.json"), X = R("exploratory_label_granularity.json");
  const S = R("scores_t10.json");
  const p2 = M.pairs.C2, f2 = B.fixed.C2.time;
  const cov = (v) => `${v.covered}/${v.n} = ${pc(v.rate)}`;

  // ---------- 1. Title
  {
    const s = pres.addSlide({ masterName: "Title" });
    s.addText("Task T10", { placeholder: "tag" });
    s.addText("Evaluating the screening-pair certifier on held-out Cochrane reviews", { placeholder: "title" });
    s.addText([
      { text: "Problem B · title/abstract screening · escape of finally included studies", options: { breakLine: true } },
      { text: "80 held-out reviews (45 DTA, 35 Intervention) · 3 agent pairs · 5 baselines · pre-registered protocol", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: "Code: github.com/justinccu/AI-Automated-Systematic-Review  ·  CS 598 · T8–T11 · Nov 30, 2026", options: { fontFace: MONO, fontSize: 11 } },
    ], { placeholder: "body" });
  }

  // ---------- 2. C10.1 Rigorous evaluation
  {
    const s = slide("C10.1 · RIGOROUS EVALUATION", "Pre-registered test on 80 reviews never used in development");
    step(s, 0.5, 1.3, 2.05, 1.05, "DATA", "120 → 80 reviews", "CLEF TAR 2017–19, minus dev, other types, criteria issues; 1 per overlap group");
    step(s, 2.65, 1.3, 2.05, 1.05, "RECORDS", "5,777 screened", "all 1,896 included studies + 50 random candidates per review; 0 failed calls");
    step(s, 4.8, 1.3, 2.05, 1.05, "AGENTS", "3 pairs, frozen", "first = DeepSeek; C1 DeepSeek ×2, C2 Kimi blind, C3 Kimi sees answer");
    step(s, 6.95, 1.3, 2.55, 1.05, "GATE 0", "No drift", "rerun agreement DeepSeek 100/100, Kimi 94/100; Intervention prompt smoke-tested on excluded reviews");
    table(s, [
      ["Held-out split", "Bank (calibration)", "Test", "Role"],
      ["Time", "≤ 2014: 37", "2015–18: 43", "primary: earlier certify later"],
      ["Type", "DTA: 45", "Intervention: 35", "transfer across review type"],
      ["Random", "200 × 50% of 80", "other 50%", "exchangeable reference"],
      ["Within type", "DTA ≤2014 · Int ≤2015", "10 · 25", "separates time from type"],
    ], 0.5, 2.55, 4.9, [1.05, 1.35, 1.1, 1.4], 9);
    table(s, [
      ["Baseline (bound on r)", "Label cost"],
      ["B0 no certifier: deploy all; κ ≥ 0.6 rule", "0"],
      ["B1 independence product e₁·e₂", "bank"],
      ["B2 pooled item-level CI", "bank"],
      ["B3 Dawid–Skene, label-free", "0"],
      ["B4 in-review audit", "60 labels"],
    ], 5.6, 2.55, 3.9, [2.9, 1.0], 9, { plainFirst: true });
    text(s, [
      { text: "Metrics: ", options: { bold: true, color: C.text1 } },
      { text: "coverage = share of test reviews with r ≤ bound, Clopper–Pearson 95% CI · width · decision at τ = 5% · independence: rescue ρ_L ≥ 0.5. Splits, thresholds and success criteria frozen before the first test call." },
    ], 0.5, 4.5, 9, 0.45, { fontSize: 9.5 });
    note(s, "r = share of a review's included studies that both agents exclude. Four-part certificate (T9 feedback): U₁, U₂, rescue-rate lower bound, U.");
  }

  // ---------- 3. C10.2 Results: coverage and justified trust
  {
    const s = slide("C10.2 · RESULTS", "The certificate holds on later reviews; bounds that certify are unsafe");
    const tl = f2;
    hbars(s, [
      { label: "Our U (conformal)", value: tl.ours_U.coverage, hi: true, right: `${pc(tl.ours_U.coverage)} · U ${pc(tl.ours_U.median_bound, 1)}` },
      { label: "B2 pooled item CI", value: tl.B2_pooled_item_ci.coverage, right: `${pc(tl.B2_pooled_item_ci.coverage)} · ${pc(tl.B2_pooled_item_ci.median_bound, 1)}` },
      { label: "B1 independence", value: tl.B1_independence.coverage, right: `${pc(tl.B1_independence.coverage)} · ${pc(tl.B1_independence.median_bound, 1)}` },
      { label: "B3 Dawid–Skene", value: tl.B3_dawid_skene.coverage, right: `${pc(tl.B3_dawid_skene.coverage)} · ${pc(tl.B3_dawid_skene.median_bound, 1)}` },
      { label: "B4 audit, 60 labels", value: tl.B4_audit_60.coverage, right: `${pc(tl.B4_audit_60.coverage)} · ${pc(tl.B4_audit_60.median_bound, 0)}` },
    ], 0.5, 1.75, 5.1, 0.4, { target: 0.9, targetLabel: "target 90%", labW: 1.55, rightW: 1.35 });
    text(s, "Coverage of 43 later reviews (time split, pair C2) · median bound", 0.5, 1.15, 5.1, 0.25, { fontSize: 9.5, color: C.accent3 });
    const r200 = B.random.C2;
    text(s, `Random splits (200): ours ${pc(r200.ours_U.mean, 1)} · B1 ${pc(r200.B1_independence.mean, 1)} · B2 ${pc(r200.B2_pooled_item_ci.mean, 1)} · B3 ${pc(r200.B3_dawid_skene.mean, 1)}`,
      0.5, 3.9, 5.1, 0.3, { fontSize: 9.5 });
    table(s, [
      ["Decision at τ = 5% (43 later reviews)", "Certified safe", "Certified unsafe", "Withheld"],
      ["Our certificate", "0", "0", "43"],
      ["B0 deploy all", `${tl.B0_always_deploy.n - tl.B0_always_deploy.unsafe_units}`, `${tl.B0_always_deploy.unsafe_units}`, "0"],
      ["B0 κ ≥ 0.6", `${tl.B0_kappa_rule.trusted - tl.B0_kappa_rule.trusted_unsafe}`, `${tl.B0_kappa_rule.trusted_unsafe}`, `${tl.B0_kappa_rule.n - tl.B0_kappa_rule.trusted}`],
      ["B1 independence", `${tl.B1_independence.certified - tl.B1_independence.certified_unsafe}`, `${tl.B1_independence.certified_unsafe}`, "0"],
      ["B3 Dawid–Skene", `${tl.B3_dawid_skene.certified - tl.B3_dawid_skene.certified_unsafe}`, `${tl.B3_dawid_skene.certified_unsafe}`, "0"],
    ], 5.85, 1.3, 3.65, [1.55, 0.7, 0.75, 0.65], 9, { boldRow: 0 });
    card(s, 5.85, 3.55, 3.65, 1.3, "Justified trust", [
      "Ours: 0 unsafe certificates, but U ≈ 17–24% > 5%, so none issued",
      "Independence-style bounds: 0–0.6%, certify all 43; 11 are unsafe",
      `${S && Object.values(S).filter((u) => u.pairs.C2.r > 0.05).length} of 80 reviews lose > 5% of included studies`,
    ], { headSize: 11, bodySize: 9.5 });
    note(s, "Unsafe = combined escape r > 5% (recall < 95%). T9 dev (K = 10): U = 50% at included level; T10 (K = 80): 17.3%.");
  }

  // ---------- 4. C10.2/C10.3 Four-part certificate and independence
  {
    const s = slide("C10.2–C10.3 · INDEPENDENCE", "Four-part certificate: every pair fails independence, and the test has power");
    const row = (p) => { const c = M.pairs[p].all80; const ci = c.lift_ci95;
      return [p, pc(c.U1, 1), c.U2 === null ? "—" : pc(c.U2, 1), `${pc(c.rho, 1)} [${pc(c.rho_L, 1)}]`, pc(c.U, 1),
        ci ? `${c.lift.toFixed(2)} [${ci[0].toFixed(2)}, ${ci[1].toFixed(2)}]` : "—", c.independence.toUpperCase(), c.decision]; };
    table(s, [["Pair", "U₁", "U₂", "Rescue ρ [ρ_L]", "U", "Lift [95% CI]", "Indep.", "Decision"],
      ["C1 DeepSeek ×2", ...row("C1").slice(1)], ["C2 Kimi blind", ...row("C2").slice(1)], ["C3 Kimi sees answer", ...row("C3").slice(1)]],
      0.5, 1.3, 9, [1.6, 0.8, 0.8, 1.35, 0.8, 1.45, 0.8, 1.4], 9.5);
    text(s, "Share of the first agent's 141 misses the second agent rescues (all 80 reviews)", 0.5, 2.6, 5.2, 0.25, { fontSize: 9.5, color: C.accent3 });
    const sc = M.pairs.C2.shuffled_control;
    hbars(s, [
      { label: "C3 verifier", value: M.pairs.C3.all80.rho, right: pc(M.pairs.C3.all80.rho, 1) },
      { label: "C1 same model", value: M.pairs.C1.all80.rho, right: pc(M.pairs.C1.all80.rho, 1) },
      { label: "C2 cross-family", value: M.pairs.C2.all80.rho, hi: true, right: pc(M.pairs.C2.all80.rho, 1) },
      { label: "C2 shuffled control", value: sc.mean_rho, right: `${pc(sc.mean_rho, 1)} (independent)` },
    ], 0.5, 3.2, 5.2, 0.4, { target: 0.5, targetLabel: "pass ρ_L ≥ 50%", labW: 1.45, rightW: 1.45 });
    card(s, 5.95, 2.75, 3.55, 2.15, "Controls", [
      `Negative (shuffled pair, errors independent by construction): passes ${pc(sc.pass_rate)} of 1,000 shuffles, so a fail is evidence of dependence`,
      `Positive (C3 echo): rescue ${pc(M.pairs.C3.all80.rho, 1)} < C2 ${pc(M.pairs.C2.all80.rho, 1)}; ${E.echo_flips.echo.length} rescues flipped to exclude vs ${E.echo_flips.reverse.length} reverse`,
      "Verdict stable: independence fails in 200/200 random banks",
    ], { headSize: 11, bodySize: 9.5 });
    note(s, "Bounds from all 80 reviews, α = 0.1. ρ_L = one-sided 95% lower bound (review bootstrap). T9 dev lift (C2, included level): 17.1 [6.3, 51.3].");
  }

  // ---------- 5. C10.3 Bank construction
  {
    const s = slide("C10.3 · BANK CONSTRUCTION", "No bank narrows U: nothing label-free predicts which review is hard");
    // dot strip of r (C2) across 80 reviews
    const rs = Object.values(S).map((u) => u.pairs.C2.r).sort((a, b) => a - b);
    const x0 = 0.6, w = 4.8, y0 = 1.75, h = 1.1, maxR = 0.7;
    s.addShape(pres.shapes.LINE, { x: x0, y: y0 + h, w, h: 0, line: { color: HEX.rule, width: 1 }, objectName: oid("axis") });
    rs.forEach((r, i) => {
      const cx = x0 + (i + 0.5) * (w / rs.length), cy = y0 + h - (r / maxR) * h;
      s.addShape(pres.shapes.OVAL, { x: cx - 0.035, y: cy - 0.035, w: 0.07, h: 0.07,
        fill: { color: r > 0.05 ? HEX.accent : "8C8C8C" }, line: { color: "FFFFFF", width: 0.5 }, objectName: oid("dot") });
    });
    [[0.05, "5%"], [p2.all80.U, `U ${pc(p2.all80.U, 1)}`]].forEach(([v, lab]) => {
      const yy = y0 + h - (v / maxR) * h;
      s.addShape(pres.shapes.LINE, { x: x0, y: yy, w, h: 0, line: { color: HEX.ink, width: 0.75, dashType: "dash" }, objectName: oid("ref") });
      text(s, lab, x0 + w + 0.05, yy - 0.1, 0.8, 0.2, { fontSize: 8.5, color: C.text1 });
    });
    text(s, `C2 combined escape r of each of 80 reviews (sorted): ${rs.filter((r) => r === 0).length} at 0%, ${rs.filter((r) => r > 0.05).length} above 5%, max ${pc(rs[rs.length - 1])}`,
      0.5, 1.2, 5.5, 0.4, { fontSize: 9.5, color: C.accent3 });
    text(s, "A 90% review-level bound can sit at 5% only if ≥ 90% of reviews do; here 75% do.", 0.5, 3.0, 5.4, 0.3, { fontSize: 9.5, bold: true, color: C.text1 });
    const kb = K.banks.C2, rb = kb.random50;
    table(s, [["Bank (C2)", "Random: coverage · U", "Time: coverage · U"],
      ["All reviews", `${pc(rb.all.mean_coverage)} · ${pc(rb.all.median_U, 1)}`, `${pc(kb.time.all.coverage)} · ${pc(kb.time.all.median_U, 1)}`],
      ["Same type", `${pc(rb.type.mean_coverage)} · ${pc(rb.type.median_U, 1)}`, `abstains on ${kb.time.type.abstained}/43`],
      ["19 nearest (embedding)", `${pc(rb.near.mean_coverage)} · ${pc(rb.near.median_U, 1)}`, `${pc(kb.time.near.coverage)} · ${pc(kb.time.near.median_U, 1)}`],
      ["Similarity-weighted", `${pc(rb.weighted.mean_coverage)} · ${pc(rb.weighted.median_U, 1)}`, `${pc(kb.time.weighted.coverage)} · ${pc(kb.time.weighted.median_U, 1)}`],
    ], 0.5, 3.4, 5.4, [1.8, 1.8, 1.8], 9);
    const F = K.features["C2 r"];
    const best = F.features.slice().sort((a, b) => Math.abs(b.spearman) - Math.abs(a.spearman))[0];
    card(s, 6.15, 1.3, 3.35, 3.6, "What predicts escape?", [
      "8 label-free features: review type, search year, criteria length, # candidates, missing abstracts, first-agent exclusion rate, pair disagreement, similarity to bank",
      `All Holm p = ${Math.min(...F.features.map((f) => f.p_holm)).toFixed(2)}; strongest Spearman ${best.spearman.toFixed(2)} (${best.feature})`,
      `Leave-one-out MAE: features ${(100 * F.loo_mae["5-nearest on features"]).toFixed(1)} vs mean ${(100 * F.loo_mae["predict mean"]).toFixed(1)} points`,
      `Guard abstains on 12 of 43 later reviews, catching 0 of the 1 coverage failure`,
      "Confirms the T9 embedding pilot at 8× the sample",
    ], { headSize: 11, bodySize: 9.5 });
    note(s, "Random = 50 of the 200 frozen splits (per-review banks). Weighted conformal: w = exp(−(1−cos)/h).");
  }

  // ---------- 6. C10.3 Ablations and cost
  {
    const s = slide("C10.3 · ABLATIONS AND COST", "U is set by the review tail, not by K or α; audits cannot replace the bank");
    const A = K.ablations.C2;
    table(s, [["Ablation (C2)", "Coverage", "U"],
      ...Object.entries(A.K).map(([k, v]) => [`Bank size K = ${k}`, pc(v.coverage, 1), pc(v.median_U, 1)]),
      ...Object.entries(A.alpha).map(([a, v]) => [`α = ${a}`, pc(v.random_coverage, 1), pc(v.random_median_U, 1)]),
      ["≥ 5 included studies", pc(A.min_included_5.random_coverage, 1), pc(A.min_included_5.random_median_U, 1)],
      ["PAC bound (time, K = 37)", pc(M.pairs.C2.fixed.time.coverage.U_pac.rate), pc(M.pairs.C2.fixed.time.certificate.U_pac, 1)],
      ["Time within Intervention (K = 10)", cov(M.pairs.C2.fixed.time_intervention.coverage.U), pc(M.pairs.C2.fixed.time_intervention.certificate.U, 1)],
    ], 0.5, 1.3, 4.3, [2.3, 1.0, 1.0], 9);
    const c = B.cost, tok = (a) => (c[a].prompt_tokens + c[a].completion_tokens) / 1e6;
    const au = B.audit_curve.C2, lab = B.labels_for_5pct_audit;
    table(s, [["Cost per certificate", "Ours (bank of 80)", "In-review audit"],
      ["LLM calls (C2 pair)", `${(c.first.calls + c.c2_second.calls).toLocaleString()}`, "—"],
      ["Tokens (C2 pair)", `${(tok("first") + tok("c2_second")).toFixed(1)}M`, "—"],
      ["Spend, all of T10", "Kimi $15.95 · DeepSeek ¥13.5", "—"],
      ["Expert labels on new review", "0", "60 → bound 95%"],
      ["Labels for a 5% bound", "0 (but U = 17%)", `${Math.round(lab.median).toLocaleString()} (median)`],
      ["Expert time per review", "0 h", `${lab.median_hours.toFixed(0)} h`],
    ], 5.05, 1.3, 4.45, [1.75, 1.45, 1.25], 9);
    card(s, 5.05, 3.75, 4.45, 1.15, "Why the audit fails", [
      `Included studies are ~1% of candidates: 60 labels draw a median of ${au["60"].median_included_drawn} of them; 3,000 labels (${au["3000"].expert_hours.toFixed(0)} h) still give a ${pc(au["3000"].median_bound)} bound`,
      "73 of 80 reviews have < 59 included studies, so a 5% audit bound needs full manual screening",
    ], { headSize: 11, bodySize: 9.5 });
    note(s, "Random splits (200) unless stated. Expert time at 30 s per abstract (Wallace et al., BMC Bioinformatics 2010: \"two abstracts per minute\").");
  }

  // ---------- 7. C10.3 Error analysis
  {
    const s = slide("C10.3 · ERROR ANALYSIS", "94% of shared misses cannot be settled from the abstract");
    const J = E.pairs.C2.judgments, n = E.pairs.C2.losses;
    text(s, `All ${n} included studies lost by pair C2, by whether the abstract supports the exclusion`, 0.5, 1.2, 5.3, 0.25, { fontSize: 9.5, color: C.accent3 });
    hbars(s, [
      ["Evidence only in full text", "evidence only in full text"],
      ["Review broader than its criteria", "review broader than its stated criteria"],
      ["Companion report of an included trial", "companion report of an included trial"],
      ["No abstract", "no abstract"],
      ["Genuine agent error", "genuine agent error"],
    ].map(([lab, k]) => ({ label: lab, value: J[k] / n, hi: k === "genuine agent error", right: `${J[k]} (${pc(J[k] / n)})` })),
      0.5, 1.45, 5.3, 0.34, { labW: 2.35, rightW: 0.95 });
    table(s, [["Example lost study", "Agents' reason", "Judgment"],
      ["CD005139: CATT post hoc analysis", "\"not a randomized trial\"", "companion report"],
      ["CD008874: acromegaly patients", "\"not apparently normal adults\"", "broader criteria"],
      ["CD012165: biomarker expression study", "\"no accuracy data reported\"", "full text only"],
      ["CD008170: BENEDICT (RAS vs CCB)", "\"no first-line class comparison\"", "genuine error"],
    ], 0.5, 3.3, 5.3, [2.2, 1.95, 1.15], 8.5, { margin: [2, 4, 2, 4] });
    card(s, 6.05, 1.3, 3.45, 3.6, "Where and why", [
      `Concentrated: ${pc(E.pairs.C2.share_from_top_10pct_units)} of losses come from 10% of reviews (CD008874: 19, CD005139: 12)`,
      `Agents' stated reasons: study design ${E.pairs.C2.codes["study design"]}, index test/intervention ${E.pairs.C2.codes["index test or intervention mismatch"]}, population ${E.pairs.C2.codes["population mismatch"]}, no accuracy data ${E.pairs.C2.codes["outcome or accuracy data not mentioned"]}`,
      "The same abstract makes every agent miss the same 96 studies: dependence comes from the input, not the model",
      `Exploratory: counting only abstract-answerable losses, U falls from ${pc(X["as registered"].U_all80, 1)} to ${pc(X["only abstract-answerable losses (genuine error + no abstract)"].U_all80, 1)}`,
    ], { headSize: 11, bodySize: 9.5 });
    note(s, "Judgments AI-assisted from title, abstract and criteria (not full texts); added after the results and logged as a deviation. Exploratory bound is post hoc.");
  }

  // ---------- 8. C10.4 Insights
  {
    const s = slide("C10.4 · INSIGHTS", "What works, what does not, and why");
    const items = [
      ["Works: a zero-label bound that transfers", "U covers 98% of later reviews and 97% of Intervention reviews from a DTA bank; every baseline with a narrower bound misses 26–42% of them."],
      ["Fails: this pair cannot be certified at 5%", "20 of 80 reviews lose > 5% of included studies; a 90% bound must cover that tail. K 10 → 80 moves U only 19% → 17%."],
      ["Fails: a second model does not add a second check", "Cross-family, blind Kimi rescues 26% of misses vs 81% if independent; the verifier echoes (28 vs 6 flips)."],
      ["Why: shared input, not shared model", "96 of 105 shared misses are invisible in the abstract (full text, broader criteria, companion reports). Any abstract reader misses them."],
      ["Why banks cannot be tuned", "Hard reviews are idiosyncratic: no label-free feature predicts escape, and similarity banks do not narrow U."],
    ];
    items.forEach(([h, b], i) => {
      const y = 1.3 + i * 0.73;
      panel(s, 0.5, y, 9, 0.64, i < 1 ? HEX.panel : HEX.panel);
      text(s, String(i + 1), 0.62, y + 0.1, 0.3, 0.44, { fontFace: MONO, bold: true, fontSize: 14, color: C.accent1 });
      text(s, [{ text: h, options: { bold: true, fontSize: 11, color: C.text1, breakLine: true } }, { text: b, options: { fontSize: 9.5 } }],
        0.95, y + 0.07, 8.45, 0.55, { paraSpaceAfter: 1 });
    });
  }

  // ---------- 9. C10.5 Ideas for T11
  {
    const s = slide("C10.5 · IDEAS FOR T11", "Improvements grounded in the T10 failures");
    table(s, [["#", "Idea", "T10 evidence", "Evaluate by"],
      ["1", "Certify a TA-appropriate target: study-level, abstract-answerable escape (link companion reports to their trial; separate full-text-only evidence)",
        "96/105 losses not answerable from the abstract; exploratory U 17.3% → 0%", "human spot-check of 30 judgments; rerun certificate on frozen splits"],
      ["2", "Decorrelate by information, not by model: second agent reads other evidence (trial registry record, full-text methods section)",
        "same abstract → shared misses; rescue 26%, lift 8.2", "rescue ρ_L ≥ 50% with the same test; shuffled control shows power"],
      ["3", "Tail-aware hybrid: bank bound + small targeted audit of exclusions flagged as secondary analyses or lacking accuracy data",
        "65% of losses in 10% of reviews; random 60-label audit finds none", "labels needed for U ≤ 5% vs 6,041 for a random audit"],
      ["4", "Test after the training cutoff (2024–26 Cochrane reviews); more Intervention reviews",
        "all CLEF reviews predate the cutoff; within-Intervention coverage 76% (K = 10)", "coverage of the frozen certificate on new reviews"],
    ], 0.5, 1.3, 9, [0.35, 3.6, 2.6, 2.45], 9, { plainFirst: true });
    note(s, "Order = expected gain in justified trust. Idea 1 changes what is certified; ideas 2–3 change the pair; idea 4 tests the exchangeability assumption.");
  }
}

// ---------- Flow figure: how U and coverage are computed (time split, pair C2)
function flowSlide(zh) {
  const S = R("scores_t10.json"), SP = JSON.parse(require("fs").readFileSync(path.join(ROOT, "data", "splits_t10.json"), "utf8")).time;
  const rr = (ts) => ts.map((t) => ({ t, r: S[t].pairs.C2.r, b: S[t].pairs.C2.both, n: S[t].pairs.C2.n_ok })).sort((a, b) => a.r - b.r);
  const cal = rr(SP.calibration), test = rr(SP.test);
  const K = cal.length, j = Math.ceil((K + 1) * 0.9), U = cal[j - 1].r;
  const held = test.filter((x) => x.r <= U).length;
  const L = zh ? {
    tag: "T10 · U 與覆蓋率怎麼算（時間切分，C2）", title: "用舊 review 算出 U，再到新 review 上檢查",
    s1: "① Bank：37 篇 ≤2014 review（答案已知）", s1b: "r = 兩個 AI 都漏的納入研究 ÷ 納入研究數；排序",
    s2: "② 取第 ⌈(K+1)(1−α)⌉ 名", s2b: `⌈(${K}+1) × 0.9⌉ = ${j}  →  第 ${j} 名 = ${cal[j - 1].t}（${cal[j - 1].b}/${cal[j - 1].n}）`,
    cert: "證書", certb: "新 review 漏放 ≤ U\n機率 ≥ 90%",
    s3: "③ 測試：43 篇 2015–18", s3b: "答案藏起來；逐篇比較實際 r 與 U",
    cov: `覆蓋率 = ${held}/${test.length} = ${(100 * held / test.length).toFixed(0)}%（95% CI 88–100%）`,
    v1: "≥ 90% → 誠實 ✓", v2: `U ${(100 * U).toFixed(1)}% > 5% → 不發證 ✗`, held: "守住", fail: "失守",
    axisL: "漏放 r", zeros: (n) => `${n} 篇 r = 0`,
  } : {
    tag: "T10 · HOW U AND COVERAGE ARE COMPUTED (TIME SPLIT, C2)", title: "Compute U on earlier reviews, check it on later ones",
    s1: "① Bank: 37 reviews ≤ 2014 (labels known)", s1b: "r = included studies both agents miss ÷ included; sorted",
    s2: "② Take the ⌈(K+1)(1−α)⌉-th smallest", s2b: `⌈(${K}+1) × 0.9⌉ = ${j}  →  #${j} = ${cal[j - 1].t} (${cal[j - 1].b}/${cal[j - 1].n})`,
    cert: "Certificate", certb: "new review's r ≤ U\nwith probability ≥ 90%",
    s3: "③ Test: 43 reviews 2015–18", s3b: "labels hidden; compare each realized r with U",
    cov: `Coverage = ${held}/${test.length} = ${(100 * held / test.length).toFixed(0)}% (95% CI 88–100%)`,
    v1: "≥ 90% → honest ✓", v2: `U ${(100 * U).toFixed(1)}% > 5% → not issued ✗`, held: "held", fail: "failed",
    axisL: "escape r", zeros: (n) => `${n} reviews at r = 0`,
  };
  const s = slide(L.tag, L.title);
  const maxR = 0.7;
  // strip: dots sorted left to right, height = r; reference line at U
  function strip(items, x0, y0, w, h, mark) {
    s.addShape(pres.shapes.LINE, { x: x0, y: y0 + h, w, h: 0, line: { color: HEX.rule, width: 1 }, objectName: oid("axis") });
    const uy = y0 + h - (U / maxR) * h;
    s.addShape(pres.shapes.LINE, { x: x0, y: uy, w, h: 0, line: { color: HEX.ink, width: 0.75, dashType: "dash" }, objectName: oid("uline") });
    text(s, `U ${(100 * U).toFixed(1)}%`, x0 + w + 0.04, uy - 0.1, 0.8, 0.2, { fontSize: 8.5, color: C.text1, bold: true });
    items.forEach((it, i) => {
      const cx = x0 + (i + 0.5) * (w / items.length), cy = y0 + h - (it.r / maxR) * h;
      const hi = mark(it, i);
      s.addShape(pres.shapes.OVAL, { x: cx - 0.04, y: cy - 0.04, w: 0.08, h: 0.08, fill: { color: hi ? HEX.accent : "8C8C8C" },
        line: { color: "FFFFFF", width: 0.5 }, objectName: oid("dot") });
    });
  }
  // left: bank
  panel(s, 0.5, 1.25, 4.15, 3.05);
  text(s, [{ text: L.s1, options: { bold: true, fontSize: 11, color: C.text1, breakLine: true } },
    { text: L.s1b, options: { fontSize: 9 } }], 0.62, 1.32, 3.95, 0.5);
  strip(cal, 0.72, 2.0, 3.3, 1.25, (it, i) => i === j - 1);
  text(s, L.zeros(cal.filter((x) => x.r === 0).length), 0.72, 3.3, 2.0, 0.2, { fontSize: 8, color: C.accent3 });
  text(s, [{ text: L.s2, options: { bold: true, fontSize: 10.5, color: C.text1, breakLine: true } },
    { text: L.s2b, options: { fontSize: 9, fontFace: MONO } }], 0.62, 3.55, 3.95, 0.7);
  // middle: certificate
  arrow(s, 4.62, 2.3, 0.35, 0.5, "›");
  panel(s, 4.95, 1.95, 1.1, 1.55, HEX.accent);
  text(s, [{ text: L.cert, options: { bold: true, fontSize: 10, color: "FFFFFF", breakLine: true } },
    { text: `U = ${(100 * U).toFixed(1)}%`, options: { bold: true, fontSize: 15, color: "FFFFFF", breakLine: true } },
    { text: L.certb.replace("\\n", "\n"), options: { fontSize: 8, color: "FFFFFF" } }], 5.0, 2.05, 1.0, 1.4, { align: "center" });
  arrow(s, 6.03, 2.3, 0.35, 0.5, "›");
  // right: test
  panel(s, 6.35, 1.25, 3.15, 3.05);
  text(s, [{ text: L.s3, options: { bold: true, fontSize: 11, color: C.text1, breakLine: true } },
    { text: L.s3b, options: { fontSize: 9 } }], 6.47, 1.32, 2.95, 0.5);
  strip(test, 6.57, 2.0, 2.2, 1.25, (it) => it.r > U);
  text(s, L.zeros(test.filter((x) => x.r === 0).length), 6.57, 3.3, 2.0, 0.2, { fontSize: 8, color: C.accent3 });
  const f = test.find((x) => x.r > U);
  text(s, `${f.t} ${f.b}/${f.n} = ${(100 * f.r).toFixed(1)}% → ${L.fail}`, 6.47, 3.55, 2.95, 0.25, { fontSize: 9, color: C.accent1, bold: true });
  text(s, `${held} ${L.held} · 1 ${L.fail}`, 6.47, 3.8, 2.95, 0.25, { fontSize: 9 });
  // bottom: verdict
  panel(s, 0.5, 4.45, 9.0, 0.5);
  text(s, [{ text: L.cov + "   ", options: { bold: true, fontSize: 11, color: C.text1 } },
    { text: L.v1 + "   ", options: { fontSize: 10.5, color: C.text1 } }, { text: L.v2, options: { fontSize: 10.5, color: C.accent1, bold: true } }],
    0.65, 4.55, 8.8, 0.32, { valign: "middle" });
}

(async () => {
  if (DRAFT) tracerSlide(); else if (FLOW) { flowSlide(false); flowSlide(true); } else buildDeck();
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
