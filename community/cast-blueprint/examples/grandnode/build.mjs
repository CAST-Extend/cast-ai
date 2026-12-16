// Assembles grandnode/index.html: the Blueprint shell and generic engine (../carddemo/engine-template.html, frozen) + GrandNode content (src/*.js).
// Run from this folder:  node build.mjs   (output is LF; compare with the committed index.html ignoring line endings).
//
// Chunks of the engine are located by a marker (the text a line starts with) plus a line count, not by absolute line numbers,
// and each chunk's last line is checked, so a drifted engine-template.html makes the build fail loudly instead of emitting a broken page.
import { readFileSync, writeFileSync } from "fs";
const T = readFileSync("../carddemo/engine-template.html", "utf8").replace(/\r\n/g, "\n").split("\n");
const S = f => readFileSync(`src/${f}`, "utf8").replace(/\r\n/g, "\n");

// blk(marker, count, lastLineStartsWith): `count` lines starting at the unique line that starts with `marker`
const blk = (marker, count, last) => {
  const hits = T.map((l, i) => l.startsWith(marker) ? i : -1).filter(i => i >= 0);
  if (hits.length !== 1) throw new Error(`marker "${marker}" matched ${hits.length} lines in engine-template.html (expected 1)`);
  const lines = T.slice(hits[0], hits[0] + count);
  if (!lines[lines.length - 1].startsWith(last)) throw new Error(`chunk "${marker}": expected last line to start with "${last}" but got "${lines[lines.length - 1].slice(0, 60)}"`);
  return lines.join("\n");
};

// Head = HTML + CSS up to and including the opening <script> line.
const headEnd = T.indexOf("<script>");
const head = T.slice(0, headEnd + 1).join("\n")
  .replace("<title>CAST Blueprint</title>", "<title>CAST Blueprint — GrandNode</title>")
  .replace("<h3>Shopizer e-commerce platform</h3>", "<h3>GrandNode e-commerce platform</h3>")
  .replace("Reading the CAST Imaging analysis for 3 applications", "Reading the CAST Imaging analysis for GrandNode");

const parts = [
  head,
  S("01-core.js"),
  blk("function docHead(", 5, "}"),                     // docHead
  blk("function paintGrounding(){", 12, "}"),           // paintGrounding
  blk("const esc = s =>", 1, "const esc"),              // esc
  S("02-spec-rules-stories.js"),
  blk("let xFile = 0, X_FILES = EXPORT_FILES;", 28, "}"),   // export modal
  blk("function ruleCard(r){", 24, "}").replace("cart-checkout.feature", "checkout-orders.feature"),   // ruleCard, rulesCatalog
  blk("let storyFocus = null;", 35, "}").replace("<b>Endpoint</b>", "<b>Entry point</b>").replace("${fmt(size)} objects", '${size==null?"—":fmt(size)+" objects"}'),                   // story cards
  blk("function acText(s){", 5, "}"),                   // acText
  S("03-diagrams-debt-ctx.js"),
  blk("function seqSVG(S){", 27, "}"),                  // seqSVG, seqMermaid
  blk("function debtItem(d){", 17, "}"),                // debtItem, debtRegister
  blk("let CTX = {};", 29, "").replace('localStorage.getItem("blueprint-ctx")', "localStorage.getItem(CTX_KEY)").replace('localStorage.setItem("blueprint-ctx"', "localStorage.setItem(CTX_KEY"),
  blk("function C(text, ...fields){", 31, "}"),         // C(), openCustomer, ctxField
  blk("function ctxSummary(){", 14, "}"),               // ctxSummary
  blk("const CLOUD_ICONS = ", 1, "const CLOUD_ICONS"),   // official provider icons
  blk("const HRS = 730, SECS = 2592000;", 24, "};"),     // HRS, SECS, PRICES
  S("04-plan.js"),
  blk("function roiCurve(r){", 15, ""),                 // roiCurve
  blk("function evCard(id){", 29, "let tt; function toast("),   // evidence drawer, toast
  "ctxLoad();\nrender();\n</script>\n</body>\n</html>\n",
];
const out = parts.join("\n");
writeFileSync("index.html", out);
console.log("index.html", (out.length / 1024).toFixed(0) + " KB");
