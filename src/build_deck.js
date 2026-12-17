// Builds the 5-minute stakeholder deck for the Orion Bank Ireland BA capstone.
const pptxgen = require("pptxgenjs");
const path = require("path");
const { applyTheme } = require(process.argv[3]);
const OUT = process.argv[2];

const THEME = {
  name: "Orion Lending",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1D2733", lt1: "FFFFFF", dk2: "0F3D3E", lt2: "EEF4F3",
    accent1: "2A9D8F", accent2: "E76F51", accent3: "E9C46A", accent4: "5E7A8A",
    accent5: "9AA5B1", accent6: "264653", hlink: "2A9D8F", folHlink: "5E7A8A",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Faster, safer lending decisions";
pres.subject = "Business Analyst capstone - Orion Bank Ireland (fictional)";
const C = pres.SchemeColor;
const W = 13.333;

// ---------- layouts ----------
const footer = (dark) => ([
  { text: { text: "Orion Bank Ireland (fictional) · synthetic data · BA capstone",
            options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: dark ? C.background2 : C.accent4, margin: 0 } } },
]);
pres.defineSlideMaster({
  title: "TITLE_DARK", background: { color: C.text2 },
  objects: [],
  placeholders: [],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: footer(false),
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});
pres.defineSlideMaster({
  title: "CLOSING_DARK", background: { color: C.text2 },
  objects: footer(true),
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.background2, align: "right" },
});

// Titles are drawn at one fixed position on every content slide.
function title(slide, text, dark = false) {
  slide.addText(text, { x: 0.6, y: 0.4, w: 12.1, h: 0.9, fontFace: THEME.headFontFace, fontSize: 32, bold: true,
    color: dark ? C.background1 : C.text2, margin: 0, valign: "middle", isTextBox: true, objectName: "Title" });
}
function kicker(slide, text, dark = false) {
  slide.addText(text, { x: 0.6, y: 0.12, w: 12.1, h: 0.3, fontSize: 12, bold: true, charSpacing: 2,
    color: dark ? C.accent3 : C.accent1, margin: 0, isTextBox: true, objectName: "Kicker" });
}
const shadow = () => ({ type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 });
function card(slide, x, y, w, h, fill = C.background2, name = "Card") {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill },
    line: { color: fill }, shadow: shadow(), objectName: name });
}
function stat(slide, x, y, w, big, label, color = C.text2, bigSize = 44) {
  slide.addText(big, { x, y, w, h: 0.9, fontFace: THEME.headFontFace, fontSize: bigSize, bold: true, color, margin: 0, isTextBox: true });
  slide.addText(label, { x, y: y + 0.9, w, h: 0.75, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true });
}
function badge(slide, x, y, n, d = 0.6, fill = C.accent1) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: `Badge ${n}` });
  slide.addText(String(n), { x, y, w: d, h: d, align: "center", valign: "middle", fontSize: d > 0.7 ? 22 : 16, bold: true,
    color: C.background1, margin: 0, isTextBox: true });
}
const chartText = { catAxisLabelColor: HEX.accent4, valAxisLabelColor: HEX.accent4, catAxisLabelFontFace: "+mn-lt",
  valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt",
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, dataLabelFontSize: 12, legendFontSize: 12, titleFontSize: 14,
  titleColor: HEX.dk1, dataLabelColor: HEX.dk1, valGridLine: { color: "E3E8EC", size: 0.75 }, catGridLine: { style: "none" } };

// ---------- 0. Title ----------
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Opening" });
s.addText("BUSINESS ANALYST CAPSTONE · DCU", { x: 0.8, y: 1.5, w: 11, h: 0.4, fontSize: 14, bold: true, charSpacing: 3, color: C.accent3, margin: 0, isTextBox: true });
s.addText("Faster, safer lending decisions", { x: 0.8, y: 2.0, w: 11.5, h: 1.3, fontFace: THEME.headFontFace, fontSize: 48, bold: true, color: C.background1, margin: 0, isTextBox: true, objectName: "Title" });
s.addText("Lending performance, credit-risk and decision-speed review for Orion Bank Ireland (fictional)",
  { x: 0.8, y: 3.35, w: 10.5, h: 0.9, fontSize: 20, color: C.background2, margin: 0, isTextBox: true });
[[0.8, "5,000", "applications"], [3.3, "2,829", "funded loans"], [5.8, "€108.7m", "lent, Jan 2024 – Dec 2025"]].forEach(([x, n, l]) => {
  s.addText(n, { x, y: 4.75, w: 2.4, h: 0.6, fontFace: THEME.headFontFace, fontSize: 28, bold: true, color: C.accent3, margin: 0, isTextBox: true });
  s.addText(l, { x, y: 5.35, w: 2.4, h: 0.4, fontSize: 14, color: C.background2, margin: 0, isTextBox: true });
});
s.addText("Presented by: [Your name]  ·  Synthetic data for education", { x: 0.8, y: 6.55, w: 10, h: 0.4, fontSize: 12, color: C.background2, margin: 0, isTextBox: true });
s.addShape(pres.shapes.OVAL, { x: 9.9, y: 1.2, w: 4.6, h: 4.6, fill: { color: C.accent1, transparency: 80 }, line: { color: C.accent1, transparency: 80 }, objectName: "Motif circle" });
s.addShape(pres.shapes.OVAL, { x: 11.2, y: 3.9, w: 2.6, h: 2.6, fill: { color: C.accent3, transparency: 75 }, line: { color: C.accent3, transparency: 75 }, objectName: "Motif circle small" });
s.addNotes("Good morning. I'm presenting my business analyst capstone: a review of lending performance, credit risk and decision speed at Orion Bank Ireland, a fictional retail bank. The data is synthetic: 5,000 applications and 2,829 funded loans over two years. In five minutes I'll cover the problem, what I did, two findings, and the decision I'm asking for.");

// ---------- 1. Problem ----------
pres.addSection({ title: "Problem and approach" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Problem and approach" });
kicker(s, "THE PROBLEM");
title(s, "Slow decisions, high losses and no shared view");
const probs = [["67.6%", "of decisions take longer than the 48-hour SLA", C.accent2],
  ["13.4%", "of funded loans default within 12 months", C.accent2],
  ["€4.3m", "12-month credit loss on €108.7m lent", C.text2],
  ["3", "teams reporting with 3 different KPI definitions", C.text2]];
probs.forEach(([n, l, col], i) => {
  const x = 0.6 + i * 3.1;
  card(s, x, 1.7, 2.8, 2.45, C.background2, `Problem card ${i + 1}`);
  stat(s, x + 0.3, 2.0, 2.3, n, l, col, 48);
});
card(s, 0.6, 4.6, 12.1, 1.75, C.background1, "Context panel");
s.addText([
  { text: "Why it matters: ", options: { bold: true, color: C.text2 } },
  { text: "slow decisions lose applicants to faster lenders and brokers, and losses come from customers nobody can identify. " +
          "Lending, Risk and Operations each use their own spreadsheets, so the same question gets three different answers." },
], { x: 0.95, y: 4.85, w: 11.4, h: 1.25, fontSize: 16, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
s.addNotes("The bank has three connected problems. First, speed: two-thirds of applicants wait more than 48 hours for a decision. Second, credit quality: 13.4% of funded loans default within a year, costing about 4.3 million euro. Third, nobody can explain either problem, because Lending, Risk and Operations each report from their own spreadsheets with different definitions. Even 'default rate' had two meanings.");

// ---------- 2. What I did ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Problem and approach" });
kicker(s, "APPROACH");
title(s, "From stakeholder workshop to tested, reconciled evidence");
const steps = [["Requirements", "Workshop with 5 stakeholder groups; 5 conflicts resolved"],
  ["Data cleaning", "5,030 raw rows; 6 issue types fixed and logged"],
  ["KPIs and SQL", "One KPI dictionary; 13 SQL queries"],
  ["Dashboard", "7 tabs, 5 filters, live Excel version"],
  ["Risk model", "Explainable, referral-only, fairness-tested"],
  ["UAT", "15 automated tests, 13 passing"]];
s.addShape(pres.shapes.LINE, { x: 1.4, y: 2.3, w: 10.5, h: 0, line: { color: C.accent5, width: 1.5, dashType: "dash" }, objectName: "Flow line" });
steps.forEach(([h, d], i) => {
  const x = 0.6 + i * 2.05;
  badge(s, x + 0.55, 1.9, i + 1, 0.8, i === 5 ? C.text2 : C.accent1);
  s.addText(h, { x, y: 2.9, w: 1.9, h: 0.45, fontSize: 17, bold: true, color: C.text2, align: "center", margin: 0, isTextBox: true });
  s.addText(d, { x, y: 3.4, w: 1.9, h: 1.3, fontSize: 14, color: C.text1, align: "center", valign: "top", margin: 0, isTextBox: true });
});
card(s, 0.6, 4.95, 12.1, 1.35, C.background2, "Reconciliation callout");
s.addText([
  { text: "Every number reconciles.  ", options: { bold: true, color: C.text2 } },
  { text: "Python, SQL, Excel formulas and the dashboard return the same figures, and one command rebuilds everything from raw data." },
], { x: 0.95, y: 5.1, w: 11.4, h: 1.05, fontSize: 16, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
s.addNotes("I followed the full BA lifecycle. I ran a requirements workshop and resolved five conflicts, such as how to define a default and whether exactly 48 hours counts as a breach. I cleaned the raw extract, which had six kinds of errors, and logged every fix. Then I agreed one KPI dictionary, built the SQL model, a seven-tab dashboard and an explainable risk model, and tested everything with 15 automated acceptance tests. Thirteen pass; I'll come back to the one that fails.");

// ---------- 3. Finding 1 ----------
pres.addSection({ title: "Findings" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Findings" });
kicker(s, "FINDING 1");
title(s, "Risk is predictable, but the interest rate ignores it");
s.addChart(pres.charts.BAR, [
  { name: "12-month default rate", labels: ["Score ≤550", "551–650", "651–750", "751+"], values: [0.462, 0.229, 0.125, 0.051] },
  { name: "Average interest rate", labels: ["Score ≤550", "551–650", "651–750", "751+"], values: [0.131, 0.133, 0.137, 0.134] },
], { x: 0.6, y: 1.5, w: 7.7, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: [HEX.accent2, HEX.dk2], ...chartText,
  showTitle: true, title: "Default rate falls ninefold across score bands; the rate stays at ~13%",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0%", valAxisLabelFormatCode: "0%", valAxisMaxVal: 0.5,
  showLegend: true, legendPos: "b", objectName: "Default vs rate chart" });
card(s, 8.7, 1.6, 4.0, 2.35, C.background2, "LTI callout");
stat(s, 9.0, 1.85, 3.5, "28.7%", "default rate when the loan is more than 1.5× annual income", C.accent2);
card(s, 8.7, 4.25, 4.0, 2.35, C.background2, "Pricing callout");
stat(s, 9.0, 4.5, 3.5, "0.01", "correlation between interest rate and credit score: low-risk customers subsidise high-risk ones", C.text2);
s.addNotes("The first finding: risk is concentrated and predictable. Customers scoring 550 or below default at 46%, versus 5% for scores above 750. Loans bigger than one-and-a-half times income default at almost 29%. But look at the dark bars: the interest rate is about 13% in every band. Pricing does not reflect risk at all, so good customers are paying for bad ones.");

// ---------- 4. Finding 2 ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Findings" });
kicker(s, "FINDING 2");
title(s, "Speed is the biggest gap, and the cause is the shared queue");
const buckets = ["0–23h", "24–47h", "48–71h", "72–95h", "96–119h", "120h+"];
s.addChart(pres.charts.BAR, [
  { name: "Within 48h SLA", labels: buckets, values: [704, 883, 0, 0, 0, 0] },
  { name: "SLA breach", labels: buckets, values: [0, 0, 864, 870, 846, 833] },
], { x: 0.6, y: 1.5, w: 7.7, h: 5.2, barDir: "col", barGrouping: "stacked", barGapWidthPct: 40, chartColors: [HEX.accent1, HEX.accent2],
  ...chartText, showTitle: true, title: "Applications by time to decision (5,000 applications)",
  showValue: true, dataLabelPosition: "inEnd", dataLabelFormatCode: "#,##0;;", dataLabelColor: "FFFFFF",
  valAxisLabelFormatCode: "#,##0", showLegend: true, legendPos: "b", objectName: "Decision time chart" });
card(s, 8.7, 1.6, 4.0, 1.85, C.background2, "Average hours callout");
stat(s, 9.0, 1.8, 3.5, "73 hours", "average decision time, against a 48-hour SLA", C.accent2, 36);
card(s, 8.7, 3.75, 4.0, 2.85, C.background2, "Channel callout");
s.addText("Breach rate by channel", { x: 9.0, y: 3.95, w: 3.5, h: 0.4, fontSize: 16, bold: true, color: C.text2, margin: 0, isTextBox: true });
[["Branch", "66.0%"], ["Broker", "68.2%"], ["Digital app", "68.8%"]].forEach(([c, v], i) => {
  s.addText(c, { x: 9.0, y: 4.45 + i * 0.5, w: 2.0, h: 0.45, fontSize: 16, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
  s.addText(v, { x: 11.0, y: 4.45 + i * 0.5, w: 1.5, h: 0.45, fontSize: 16, bold: true, color: C.accent2, align: "right", margin: 0, valign: "middle", isTextBox: true });
});
s.addText("Every channel is the same, so the bottleneck is the process.", { x: 9.0, y: 5.95, w: 3.5, h: 0.55, fontSize: 14, italic: true, color: C.text1, margin: 0, isTextBox: true });
s.addNotes("The second finding is about speed. Only the teal bars meet the 48-hour SLA; everything in coral breaches it. That's 68% of applications, and the average is 73 hours. The key insight: the breach rate is almost identical in branch, broker and digital, so this is not a channel problem. It's the shared queue: incomplete applications cause rework, and simple and complex cases wait in the same line.");

// ---------- 5. Recommendation ----------
pres.addSection({ title: "Recommendation" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Recommendation" });
kicker(s, "RECOMMENDATION");
title(s, "Pilot a tighter credit policy and a faster decision queue");
// Card 1: policy
card(s, 0.6, 1.55, 5.95, 5.1, C.background2, "Policy card");
badge(s, 0.9, 1.8, 1);
s.addText("Credit policy rule", { x: 1.65, y: 1.8, w: 4.6, h: 0.6, fontSize: 20, bold: true, color: C.text2, margin: 0, valign: "middle", isTextBox: true });
s.addText("Refer applications with score ≤ 550 or a loan above 2.0× income",
  { x: 0.9, y: 2.55, w: 5.4, h: 0.8, fontSize: 16, color: C.text1, margin: 0, isTextBox: true });
[["13.4% → 8.5%", "default rate"], ["+€662k", "net benefit a year"], ["83.8%", "of loans kept"]].forEach(([n, l], i) => {
  const y = 3.45 + i * 0.85;
  s.addText(n, { x: 0.9, y, w: 2.9, h: 0.6, fontFace: THEME.headFontFace, fontSize: 26, bold: true, color: i === 1 ? C.accent1 : C.text2, margin: 0, valign: "middle", isTextBox: true });
  s.addText(l, { x: 3.85, y, w: 2.5, h: 0.6, fontSize: 15, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
});
s.addText("Back-test on funded loans. Referred, not auto-declined; affordability checked under the Consumer Protection Code.",
  { x: 0.9, y: 5.95, w: 5.4, h: 0.6, fontSize: 12, italic: true, color: C.accent4, margin: 0, isTextBox: true });
// Card 2: queue
card(s, 6.78, 1.55, 5.95, 5.1, C.background2, "Queue card");
badge(s, 7.08, 1.8, 2);
s.addText("TO-BE decision queue", { x: 7.83, y: 1.8, w: 4.6, h: 0.6, fontSize: 20, bold: true, color: C.text2, margin: 0, valign: "middle", isTextBox: true });
s.addText("Completeness check at intake, risk-based routing, and escalation at 36 hours",
  { x: 7.08, y: 2.55, w: 5.4, h: 0.8, fontSize: 16, color: C.text1, margin: 0, isTextBox: true });
s.addChart(pres.charts.BAR, [{ name: "Breach rate", labels: ["Today", "−10%", "−20%", "−30%", "−40%"], values: [0.676, 0.642, 0.589, 0.532, 0.442] }],
  { x: 7.0, y: 3.35, w: 5.5, h: 2.55, barDir: "col", barGapWidthPct: 50, chartColors: [HEX.dk2], ...chartText,
    showTitle: true, title: "Breach rate if handling time falls by…", titleFontSize: 13, showValue: true, dataLabelPosition: "outEnd",
    dataLabelFormatCode: "0%", valAxisHidden: true, valAxisMaxVal: 0.85, valAxisMinVal: 0, valGridLine: { style: "none" }, showLegend: false, objectName: "SLA scenario chart" });
s.addText("A 20–25% faster process meets the target: breach rate down 10 points to ≤ 57.6%.",
  { x: 7.08, y: 5.95, w: 5.4, h: 0.6, fontSize: 12, italic: true, color: C.accent4, margin: 0, isTextBox: true });
s.addNotes("My recommendation has two parts. First, a credit policy rule: refer applications with a score of 550 or below, or a loan more than twice income. On past loans this keeps 84% of lending, cuts the default rate from 13.4% to 8.5%, and is worth about 660 thousand euro a year. These customers are referred to an underwriter, not automatically declined. Second, redesign the queue: check completeness at intake, route by risk, and escalate at 36 hours. A 20 to 25% cut in handling time meets the target of ten points fewer breaches.");

// ---------- 6. Model ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Recommendation" });
kicker(s, "RISK MODEL");
title(s, "Early-warning model: five times more defaults caught");
const pct = ["10%", "20%", "30%", "40%", "50%", "60%", "70%", "80%", "90%", "100%"];
s.addChart(pres.charts.LINE, [
  { name: "Improved model", labels: pct, values: [0.308, 0.548, 0.663, 0.779, 0.837, 0.913, 0.952, 0.981, 1, 1] },
  { name: "Original model", labels: pct, values: [0.25, 0.481, 0.673, 0.75, 0.817, 0.904, 0.942, 0.981, 1, 1] },
  { name: "Random", labels: pct, values: [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1] },
], { x: 0.6, y: 1.5, w: 6.9, h: 5.2, chartColors: [HEX.accent1, HEX.accent5, "CFD6DE"], lineSize: 2.5, lineDataSymbolSize: 6, ...chartText,
  showTitle: true, title: "Share of defaults caught when reviewing the riskiest x% of loans",
  valAxisLabelFormatCode: "0%", valAxisMaxVal: 1, catAxisTitle: "Share of loans reviewed", showCatAxisTitle: true, catAxisTitleColor: HEX.accent4,
  catAxisTitleFontSize: 12, catAxisTitleFontFace: "+mn-lt", showLegend: true, legendPos: "b", objectName: "Capture curve chart" });
card(s, 7.9, 1.6, 2.3, 2.0, C.background2, "Recall callout");
stat(s, 8.1, 1.75, 2.0, "12% → 62%", "of defaults caught", C.accent1, 24);
card(s, 10.4, 1.6, 2.3, 2.0, C.background2, "Referral callout");
stat(s, 10.6, 1.75, 2.0, "28%", "of loans referred (within review capacity)", C.text2, 24);
s.addText([
  { text: "Referral only: a human always decides (GDPR Art. 22; credit scoring is high-risk under the EU AI Act)", options: { bullet: true, breakLine: true } },
  { text: "Explainable logistic regression; region and channel excluded", options: { bullet: true } },
], { x: 7.9, y: 3.8, w: 4.8, h: 1.45, fontSize: 14, color: C.text1, margin: 0, paraSpaceAfter: 6, valign: "top", isTextBox: true });
card(s, 7.9, 5.2, 4.8, 1.3, "FDEDE8", "Fairness finding");
s.addText([
  { text: "Open finding: ", options: { bold: true, color: C.accent2 } },
  { text: "referral rates differ by region (ratio 0.60 vs the 0.80 guideline). Compliance reviews this before go-live." },
], { x: 8.15, y: 5.3, w: 4.35, h: 1.1, fontSize: 14, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
s.addNotes("To support underwriters, I improved the early-warning model. The original caught only 12% of defaults; the new one catches 62%, while referring 28% of loans, which fits the underwriting team's capacity. It's used for referral only: a person always makes the decision, as GDPR and the EU AI Act expect for credit scoring. I also tested fairness, and that's the one failing test: Connacht loans are referred much less often than Dublin ones. Region isn't an input, so this comes from differences in score and loan size, but it must be reviewed by Compliance before go-live. I chose to report it rather than hide it.");

// ---------- 7. Decision ----------
pres.addSection({ title: "Decision" });
s = pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: "Decision" });
kicker(s, "DECISION REQUESTED", true);
title(s, "Approve an 8-week pilot in Munster", true);
s.addText("Munster has the highest default rate (16.3%); the other regions are the matched control group.",
  { x: 0.6, y: 1.45, w: 12.1, h: 0.7, fontSize: 17, color: C.background2, margin: 0, isTextBox: true });
const nexts = [["Run the pilot", "Policy rule + TO-BE queue; measure breach rate, arrears and complaints"],
  ["Compliance review", "Resolve the regional fairness finding before the model goes live"],
  ["Finance validation", "Confirm LGD 45% and 4% cost of funds behind the €662k estimate"],
  ["Phase 2 data", "Collect churn drivers: product holdings, complaints, NPS, digital use"]];
nexts.forEach(([h, d], i) => {
  const x = 0.6 + (i % 2) * 6.18, y = 2.5 + Math.floor(i / 2) * 1.75;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 5.95, h: 1.5, rectRadius: 0.12, fill: { color: C.background1, transparency: 90 },
    line: { color: C.background1, transparency: 75 }, objectName: `Next step ${i + 1}` });
  badge(s, x + 0.3, y + 0.42, i + 1, 0.65, C.accent3);
  s.addText(h, { x: x + 1.2, y: y + 0.2, w: 4.5, h: 0.45, fontSize: 18, bold: true, color: C.background1, margin: 0, isTextBox: true });
  s.addText(d, { x: x + 1.2, y: y + 0.65, w: 4.5, h: 0.7, fontSize: 14, color: C.background2, margin: 0, valign: "top", isTextBox: true });
});
s.addText("Limitations: synthetic data · outcomes known only for funded loans · associations, not causes · targets are proposals to test",
  { x: 0.6, y: 6.15, w: 12.1, h: 0.5, fontSize: 12, italic: true, color: C.background2, margin: 0, isTextBox: true });
s.addNotes("So the decision I'm asking for: approve an eight-week pilot in Munster, which has the highest default rate, with the other regions as a control. In parallel, Compliance reviews the fairness finding, Finance validates the assumptions behind the 660 thousand euro estimate, and we start collecting the data needed to explain churn. These results come from synthetic data and a back-test, so the pilot is how we prove them. Thank you. I'm happy to take questions.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
