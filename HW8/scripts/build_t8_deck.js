// Build T8_Slides.pptx: the T8 proposal (Problem B, refined to TA screening) as 9 slides for the course deck.
// One slide per criterion group C8.1–C8.6. Prior-work facts were checked against the primary sources on 2026-11-06.
// Usage: NODE_PATH=<dir with pptxgenjs> PPTX_SKILL=<pptx skill dir> node scripts/build_t8_deck.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ROOT = path.join(__dirname, "..");
const OUT = path.join(ROOT, "T8_Slides.pptx");
// Same palette as the T7 deck, so the course deck reads as one document.
const HEX = { ink: "1F1F1F", muted: "5C5C5C", faint: "9A9A9A", rule: "DADAD6", panel: "F3F3F1", accent: "B4441B", accent2: "3A3A3A" };
const THEME = {
  name: "T8 Technical Minimal",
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
pres.title = "Task T8: Certifying AI Screening Pairs Without Labeling the New Review";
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

// ---------- 1. Title
{
  const s = pres.addSlide({ masterName: "Title" });
  s.addText("Task T8", { placeholder: "tag" });
  s.addText("Certifying AI screening pairs without labeling the new review", { placeholder: "title" });
  s.addText([
    { text: "Problem B (certifier), refined to title/abstract screening of medical systematic reviews", options: { breakLine: true } },
    { text: "A review-level, dependence-corrected bound on missed studies, issued before deployment from completed reviews only", options: { breakLine: true } },
    { text: " ", options: { breakLine: true } },
    { text: "CS 598 · Research project T8–T11 · 2026-11-06", options: { fontFace: MONO, fontSize: 11 } },
  ], { placeholder: "body" });
  s.addNotes("T8 proposes the research idea for T8 to T11. We take Problem B, a certifier, and refine it to title/abstract screening of medical systematic reviews. The idea answers the main critique of our T7 proposal: the certificate must not depend on expert labels from the review in use.");
}

// ---------- 2. Problem (C8.1)
{
  const s = slide("C8.1 · PROBLEM", "Problem B: certify a screening pair before use");
  table(s, [
    ["Choice", "Refinement"],
    ["Problem", "B: a certifier for reviewer or verifier agents"],
    ["SR step", "Title/abstract (TA) screening"],
    ["Error certified", "False exclusion (escape): an expert-eligible record that the pair excludes"],
    ["Decision rule", "A record is excluded only if both agents exclude it (dual screening)"],
    ["Domain", "Medical SRs with TA-level expert labels: CSMeD (CLEF TAR 2017–19, Cohen 2006, …)"],
    ["Agents", "Simple LLM baselines: first agent DeepSeek; second agent DeepSeek or Kimi"],
  ], 0.5, 1.35, 5.2, [1.3, 3.9], 10.5);
  text(s, "We build the trust component only; the agents are fixed prompts, not tuned screeners.", 0.5, 4.45, 5.2, 0.3,
    { fontSize: 10, italic: true, color: C.text2 });

  card(s, 6.0, 1.35, 3.5, 1.4, "Inputs", [
    "Agent pair: models, prompts, version",
    "Review bank: ~100 completed reviews with expert TA decisions",
    "New review: records only, no labels",
  ], { bodySize: 10.5 });
  arrow(s, 6.0, 2.75, 3.5, 0.3, "↓");
  panel(s, 6.0, 3.05, 3.5, 0.42, C.accent1);
  text(s, "Certifier", 6.0, 3.05, 3.5, 0.42, { fontSize: 13, bold: true, color: C.background1, align: "center", valign: "middle" });
  arrow(s, 6.0, 3.47, 3.5, 0.3, "↓");
  card(s, 6.0, 3.77, 3.5, 1.28, "Output: a certificate, or abstain", [
    "Combined escape on the new review ≤ U, with probability ≥ 90%",
    "Dependence lift P(e₂|e₁) / P(e₂), with 95% CI",
  ], { bodySize: 10.5, fill: C.accent6 });
  s.addNotes("Problem B, refined to one SR step and one error type. We certify false exclusions because an excluded eligible study is lost for good, while a false inclusion is caught at full-text screening. The pair excludes a record only if both agents exclude it, so the combined error is exactly where dependence matters. Input is the agent pair, a bank of completed reviews whose expert decisions already exist, and the new review's unlabeled records. Output is a bound U on the share of eligible studies the pair will miss on the new review, plus the dependence between the two agents; or an abstention.");
}

// ---------- 3. Gap and insight (C8.2)
{
  const s = slide("C8.2 · GAP AND INSIGHT", "Gap: in-review labels and ignored dependence");
  text(s, [
    { text: "Fundamental gap (from T7). ", options: { bold: true, color: C.text1 } },
    { text: "Every finite-sample guarantee in our T7 sample is estimated inside the review it certifies [P01, P13, P24, P27r, P30], and none corrects a combined guarantee for dependence between stacked checkers. Our T7 certificate inherited both: per-review expert audits for e₁ and P(e₂|e₁).", options: {} },
  ], 0.5, 1.3, 9, 0.75, { fontSize: 11.5 });

  const ev = [
    ["~60%", "vs 1/3 chance: LLMs agree on the same wrong answer [P02]"],
    ["39.5→95.2%", "unanimity after one debate round, no accuracy gain [P14]"],
    ["0 of 32", "T7 papers correct a combined guarantee for dependence"],
    ["7 of 20", "of our own T7 screener's audited exclusions were escapes"],
  ];
  ev.forEach(([big, lab], i) => {
    const y = 2.2 + i * 0.72;
    panel(s, 0.5, y, 4.7, 0.62);
    text(s, big, 0.62, y, 1.6, 0.62, { fontSize: 17, bold: true, color: C.accent1, valign: "middle" });
    text(s, lab, 2.25, y, 2.85, 0.62, { fontSize: 10.5, valign: "middle" });
  });

  panel(s, 5.45, 2.2, 4.05, 2.78, C.accent6);
  text(s, [
    { text: "KEY INSIGHT", options: { fontFace: MONO, bold: true, fontSize: 11, color: C.accent1, breakLine: true } },
    { text: "Dependence is a property of the agent pair, not of one review.", options: { bold: true, fontSize: 13.5, color: C.text1, breakLine: true } },
    { text: "Measure it once on many completed reviews whose expert decisions already exist, and transfer it to a new review with a review-level exchangeability guarantee.", options: { fontSize: 11, breakLine: true } },
    { text: "0 expert labels on the new review", options: { bullet: { indent: 10 }, fontSize: 11, breakLine: true } },
    { text: "P(e₂|e₁) pooled over wrong items of ~100 reviews, not a handful", options: { bullet: { indent: 10 }, fontSize: 11, breakLine: true } },
    { text: "A model update means re-running the bank: tokens, not expert hours", options: { bullet: { indent: 10 }, fontSize: 11 } },
  ], 5.62, 2.32, 3.72, 2.58, { paraSpaceAfter: 5 });
  s.addNotes("The gap is the limit named in the T7 feedback: certification still needed expert-labeled audits within each review, which is the human checking it was meant to replace. Two facts make it fundamental rather than an addable feature. First, every guarantee we found is estimated inside the distribution it certifies. Second, LLM errors are correlated, so multiplying escape rates is anti-conservative, and nobody corrects for it. The insight is to change the unit of exchangeability from the record to the review. Completed reviews already carry expert decisions, so the certifier can learn the pair's escape and dependence there and carry a guarantee to the next review without labeling it.");
}

// ---------- 4. Approach (C8.3)
{
  const s = slide("C8.3 · APPROACH", "Approach: test on past reviews, certify the next");
  const steps = [
    ["01", "Run", "On each bank review k, run both agents on every expert-eligible record and on 200 random ineligible ones."],
    ["02", "Score", "rₖ = share of eligible records that both agents exclude = e₁·P(e₂|e₁). Pool wrong items to estimate the lift."],
    ["03", "Certify", "U = the ⌈(K+1)(1−α)⌉-th smallest rₖ (split conformal over reviews), so P(r_new ≤ U) ≥ 1−α."],
    ["04", "Guard", "Abstain if the new review's label-free statistics are atypical of the bank (conformal p < 0.05)."],
  ];
  const w = 2.05, gap = 0.27;
  steps.forEach(([n, h, b], i) => {
    const x = 0.5 + i * (w + gap);
    step(s, x, 1.35, w, 1.75, n, h, b, { bodySize: 10, fill: i === 2 ? C.accent6 : C.background2 });
    if (i < steps.length - 1) arrow(s, x + w, 1.35, gap, 1.75);
  });

  table(s, [
    ["Pair", "First agent", "Second agent", "Role in the study"],
    ["C1", "DeepSeek", "DeepSeek, blind (second run)", "Same family: dependence expected high"],
    ["C2", "DeepSeek", "Kimi, blind", "Cross-family second reviewer"],
    ["C3", "DeepSeek", "Kimi, sees first decision and reason", "Echo positive control: must be caught"],
  ], 0.5, 3.35, 5.9, [0.55, 1.05, 2.15, 2.15], 10);

  card(s, 6.65, 3.35, 2.85, 1.65, "Human effort", [
    "None on the new review",
    "Uses expert labels that completed reviews already have",
    "Re-certify on any model or prompt change by re-running step 01",
  ], { bodySize: 10 });
  s.addNotes("Four steps. Run the pair on each completed review: all expert-eligible records, which is all that the escape rate needs, plus a random sample of ineligible records for workload. Score each review's combined escape, which is one minus the pair's recall. Certify with split conformal prediction where the unit is a review: under exchangeability of reviews, the new review's escape is below the order statistic U with probability at least 1 minus alpha. Guard: if the new review's label-free statistics, such as the first agent's exclusion rate or the two agents' disagreement rate, are atypical of the bank, the certifier abstains instead of issuing a bound. We certify three pairs; C3 lets the verifier see the first decision and is our positive control for echo.");
}

// ---------- 5. Evaluation plan (C8.4)
{
  const s = slide("C8.4 · EVALUATION PLAN", "Evaluation on hidden completed reviews");
  card(s, 0.5, 1.35, 4.35, 1.75, "Expert ground truth", [
    "CSMeD medical reviews with TA-level labels: CLEF TAR 2017–19 (abstract qrels), Cohen 2006, …",
    "~100 reviews with ≥ 10 eligible records; 10 fixed as a dev set, never tested",
    "Optional: SESR-Eval, 24 software-engineering reviews, as an out-of-population test",
  ], { bodySize: 10 });
  card(s, 5.15, 1.35, 4.35, 1.75, "Protocol (unit = review, never record)", [
    "200 random calibration/test splits of the remaining reviews (70/30)",
    "Temporal split: older reviews certify newer ones (CLEF 2017–18 → 2019)",
    "95% CIs over splits; review-cluster bootstrap for the lift",
  ], { bodySize: 10 });

  table(s, [
    ["Baseline", "Source", "Expected failure"],
    ["No certifier (κ between agents)", "common SR practice", "no bound at all"],
    ["Independence product e₁·e₂", "naive dual review", "undercovers, worst for C3"],
    ["Pooled item-level CI", "P25 (MechaScreener)", "ignores between-review spread"],
    ["Label-free agreement (Dawid–Skene)", "Platanios 2014", "blind to shared errors"],
    ["In-review audit, 60 labels", "T7 proposal; Lewis 2021", "valid but costs experts"],
  ], 0.5, 3.3, 5.6, [2.3, 1.65, 1.65], 9.5);
  card(s, 6.35, 3.3, 3.15, 1.75, "Metrics", [
    "Coverage: share of test reviews with r ≤ U",
    "Tightness: U and U − r",
    "Dependence lift with 95% CI",
    "Workload; expert labels and tokens per certificate",
  ], { bodySize: 10 });
  s.addNotes("Ground truth is expert title/abstract decisions from completed medical reviews in CSMeD, mainly CLEF TAR with abstract-level qrels. SYNERGY is not used for the main study because its labels are full-text inclusions. Every split is by review: we hide test reviews, certify on the rest, and check the realized escape on the hidden ones. Baselines come from T7: no certifier, the independence product, the pooled item-level CI of MechaScreener, a label-free agreement model, and an in-review expert audit, which is valid but costs human labels.");
}

// ---------- 6. Success criteria (C8.4)
{
  const s = slide("C8.4 · RESULT THAT SHOWS IT WORKS", "Success criteria, fixed before any run");
  const crit = [
    ["≥ 90%", "Valid", "Realized escape ≤ U on at least 90% of held-out reviews (95% CI lower bound ≥ 85%), on random and temporal splits"],
    ["< 90%", "Baselines fail", "At least one of independence product, pooled CI and label-free agreement undercovers, most for C1 and C3"],
    ["C3 > C2", "Echo detected", "The lift of the echo pair exceeds the cross-family pair's, with disjoint 95% CIs"],
    ["0 labels", "Useful and cheap", "U ≤ 10% for at least one pair, with no expert label on the new review"],
  ];
  const w = 2.05, gap = 0.27;
  crit.forEach(([big, head, body], i) => {
    const x = 0.5 + i * (w + gap);
    panel(s, x, 1.4, w, 3.05, i === 0 ? C.accent6 : C.background2);
    text(s, big, x + 0.14, 1.55, w - 0.28, 0.75, { fontSize: 26, bold: true, color: C.accent1, valign: "middle" });
    text(s, [
      { text: head, options: { bold: true, fontSize: 13, color: C.text1, breakLine: true } },
      { text: body, options: { fontSize: 10.5 } },
    ], x + 0.14, 2.4, w - 0.28, 1.95, { paraSpaceAfter: 5 });
  });
  text(s, [
    { text: "Justified trust: ", options: { bold: true, color: C.text1 } },
    { text: "the certificate is issued when the pair is safe and withheld when it is not. If U stays above 10%, we report a negative result and the U-versus-labels curve of the hybrid ablation.", options: {} },
  ], 0.5, 4.6, 9, 0.5, { fontSize: 10.5 });
  s.addNotes("These four criteria are fixed now, before any run, and dev reviews never enter testing. The first is validity: the realized escape must stay under the bound on at least 90 percent of held-out reviews. The second shows the baselines are not enough. The third shows the certifier catches an echoing verifier. The fourth is usefulness: a bound tight enough to act on, at zero expert labels on the new review. If the bound is too loose, that is a finding, and the hybrid ablation shows how many in-review labels it would take to tighten it.");
}

// ---------- 7. PoC and weekly plan (C8.5)
{
  const s = slide("C8.5 · PLAN", "PoC scope and weekly plan to December 11");
  card(s, 0.5, 1.35, 3.3, 2.8, "The PoC will include", [
    "Data loader for ~100 CSMeD medical reviews, abstracts from PubMed",
    "First agent and three second agents (C1–C3), fixed prompts, cached calls",
    "Certifier: bound U, dependence lift, abstain rule",
    "Five baselines and review-level split harness",
    "Budget: ~0.8M tokens per review, ~80M in total",
  ], { bodySize: 10.5, space: 5 });
  table(s, [
    ["Week", "Dates", "Milestone"],
    ["1 · T9", "Nov 7–13", "Data, prompts, certifier end to end on the 10 dev reviews; first successes and failures"],
    ["2 · T10", "Nov 14–20", "Full bank run; all baselines; random and temporal splits with CIs; ablations (bank size, α, labels); error analysis; cost"],
    ["3 · T11", "Nov 21–27", "Improvement 1 from T10 findings (e.g., stratify the bank by review type); re-evaluate"],
    ["4 · T11", "Nov 28–Dec 4", "Improvement 2; optional software-engineering out-of-population test"],
    ["5 · T11", "Dec 5–11", "8-page ACL paper; models, prompts, splits, costs and code for reruns"],
  ], 4.05, 1.35, 5.45, [0.8, 1.05, 3.6], 9.5);
  s.addNotes("The proof of concept covers the data loader, the three agent pairs, the certifier and the five baselines, all with cached model calls so that every number can be rerun. Week one delivers T9 on ten dev reviews. Week two runs the full bank for T10. Weeks three and four are improvement iterations for T11. The last week is the ACL paper and the reproducibility package.");
}

// ---------- 8. Risks (C8.5)
{
  const s = slide("C8.5 · RISKS", "Main risks and fallbacks");
  table(s, [
    ["Risk", "How we would see it", "Fallback"],
    ["Reviews differ too much, so U is too wide to act on", "U > 10% for every pair on the dev set", "Stratify the bank by review type (DTA vs intervention); report the U-versus-labels curve"],
    ["Eligibility criteria missing for some reviews", "Topic files lack criteria text", "Use review title and objective, as Wang et al. 2024; fall back to CLEF TAR (128 reviews)"],
    ["Few eligible records per review", "rₖ jumps in large steps", "Keep reviews with ≥ 10 eligible records; sensitivity analysis on the cut-off"],
    ["API cost, rate limits, sampling noise (Kimi fixed at T = 0.6)", "Spend or rerun variance on the dev set", "Cache calls; subsample ineligible records; report test–retest spread"],
    ["Training-data contamination", "Older reviews look easier", "Temporal split; report as a limitation"],
  ], 0.5, 1.35, 9, [2.85, 2.35, 3.8], 10.5);
  text(s, [
    { text: "What it will not guarantee: ", options: { bold: true, color: C.text1 } },
    { text: "agreement with expert decisions, not truth; only for new reviews from the bank's population, which is why the certifier abstains on atypical reviews.", options: {} },
  ], 0.5, 4.25, 9, 0.45, { fontSize: 10.5 });
  s.addNotes("The main risk is heterogeneity across reviews: if reviews differ too much, the bound is valid but too wide to use. The fallback is to condition on review type and to quantify how many in-review labels would close the gap. Missing criteria would weaken the prompts; we can use the review title and objective, as prior LLM-screening work did. The rest are engineering risks with standard fixes. The certificate bounds disagreement with experts, not truth, and only holds for reviews like those in the bank.");
}

// ---------- 9. Quality of the idea (C8.6)
{
  const s = slide("C8.6 · QUALITY OF THE IDEA", "Beyond the closest prior work");
  table(s, [
    ["Closest prior work", "Guarantee", "Labels on new review", "Dependence"],
    ["Lewis et al. 2021 (CIKM), QBCB", "recall ≥ t w.p. 1−α", "yes: random sample", "single screener"],
    ["Callaghan & Müller-Hansen 2020", "hypergeometric stopping test", "yes: random sample", "single screener"],
    ["Wang et al. 2024 (ECIR)", "none: leave-one-out threshold, ~50% of topics met 0.95 recall", "no", "single screener"],
    ["Jung et al. 2025 (ICLR) [P01]", "PAC agreement, item level", "yes: same-distribution set", "not corrected"],
    ["This work", "review-level conformal bound on combined escape", "none", "corrected: e₁·P(e₂|e₁), lift certified"],
  ], 0.5, 1.35, 9, [2.4, 2.9, 1.85, 1.85], 9.5, { boldRow: 4 });
  const cards = [
    ["New", "To our knowledge, the first bound on a screening pair's misses for a new review that needs no labels from it and corrects for dependence."],
    ["Promising", "Trust becomes justified: the certificate is issued only when held-out reviews confirm it, and withheld for echoing pairs or atypical reviews."],
    ["Feasible by Dec 11", "Public expert labels, simple agents, standard statistics, ~80M tokens; the dev run fits in week 1."],
  ];
  cards.forEach(([h, b], i) => card(s, 0.5 + i * 3.08, 3.7, 2.84, 1.35, h, b, { bodySize: 10, fill: i === 0 ? C.accent6 : C.background2 }));
  s.addNotes("Prior guarantees for screening recall, Lewis and Callaghan, are valid but require labeling a random sample of the review in use. The closest cross-review method, Wang et al. 2024, transfers a threshold without any guarantee, and about half of the topics missed the 0.95 recall target. Jung et al. give PAC guarantees at item level with same-distribution labels. To our knowledge, no prior work bounds a screening pair's misses on a new review without labeling it, or corrects the combined bound for dependence between the agents. It is feasible because the expert labels already exist and the agents are simple.");
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
