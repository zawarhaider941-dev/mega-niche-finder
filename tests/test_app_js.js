// Hash-free / NO DATA regression tests for docs/assets/app.js
// Run: node tests/test_app_js.js
const fs = require("fs"), vm = require("vm"), assert = require("assert");
const src = fs.readFileSync(__dirname + "/../docs/assets/app.js", "utf8");
assert(!/function\s+(hash|rnd)\s*\(/.test(src), "hash/rnd function must be gone");
assert(!/\brnd\s*\(/.test(src), "rnd() call must be gone");

const els = { ticket: { value: "495" }, skill: { value: "80" }, budget: { value: "0" } };
const ctx = {
  console, URLSearchParams, setTimeout, clearTimeout,
  location: { search: "" },
  localStorage: { getItem: () => null, setItem: () => {} },
  document: {
    body: { dataset: {} },
    getElementById: id => els[id] || null,
    addEventListener: () => {},
    createElement: () => ({}),
    head: { appendChild: () => {} },
    querySelector: () => null,
  },
};
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(src + "\n;globalThis.__x={analyze,TERMS,NO_DATA_TERMS,varMetrics,scoreBand,volBandScore};", ctx);
const { analyze, TERMS, NO_DATA_TERMS, varMetrics, scoreBand, volBandScore } = ctx.__x;

const OFFLINE = { google: null, youtube: null, wiki: null, hn: null, questions: [] };
const EMPTY_LIVE = { google: [], youtube: [], wiki: null, hn: null, questions: [] };
const pick = d => ({ demand: d.demand, kd: d.kd, cpc: d.cpc, pressure: d.pressure,
                     overall: d.overall, verdict: d.verdict, scores: d.scores });

// Mandatory audit pairs: spelling se zero hash-driven farq, offline aur live-empty dono.
for (const live of [OFFLINE, EMPTY_LIVE]) {
  assert.deepStrictEqual(pick(analyze("plumber near me", live)),
                         pick(analyze("plumbers near me", live)));
  assert.deepStrictEqual(pick(analyze("seo", live)),
                         pick(analyze("seoo", live)));
}
// Variation bands bhi spelling-hash free.
const base = analyze("plumber near me", EMPTY_LIVE);
assert.deepStrictEqual(varMetrics("plumber near me", 0, base),
                       varMetrics("plumbers near me", 5, base));
assert.deepStrictEqual(varMetrics("seo", 0, base), varMetrics("seoo", 3, base));

// Missing live source = NO DATA, fake neutral 50 kabhi nahi.
const off = analyze("seo", OFFLINE);
assert.strictEqual(off.demand, null);
assert.strictEqual(off.scores[0], null);
assert.strictEqual(off.scores[1], null); // trend missing, 50 nahi
assert.strictEqual(volBandScore(null), "NO DATA");
assert.strictEqual(scoreBand(null, "Low"), "NO DATA");
assert(off.reasons.demand.startsWith("NO DATA"));
assert(off.reasons.kd.includes("RANGE ESTIMATE") && off.reasons.kd.includes("wajah"));
assert(off.reasons.cpc.includes("RANGE ESTIMATE") && off.reasons.cpc.includes("wajah"));

// Audit ke 24 hash terms (+ geo) hamesha NO DATA; overall derived hai.
const live = analyze("bakery website design",
  { google: ["bakery website design cost"], youtube: [], wiki: [100, 120, 150], hn: 3, questions: [] });
assert.strictEqual(TERMS.length, 40);
for (const i of NO_DATA_TERMS) {
  assert.strictEqual(live.scores[i], null, TERMS[i][0]);
  assert.strictEqual(live.termLabels[i], "NO DATA", TERMS[i][0]);
  assert(live.termReasons[i].startsWith("NO DATA"), TERMS[i][0]);
}
assert.strictEqual(live.scores[19], null); // geo split = NO DATA
assert.strictEqual(live.termLabels[1], "LIVE REAL"); // trend live hai
assert.strictEqual(typeof live.scores[39], "number"); // overall measurable se
const nullCount = live.scores.filter(v => v === null).length;
assert.strictEqual(nullCount, 25);

console.log("PASS js hash-free pairs: plumber/plumbers, seo/seoo (offline + live-empty)");
console.log("PASS js NO DATA terms:", nullCount, "/ 40 null scores, trend LIVE REAL");
const ex=analyze("seoo", OFFLINE);
console.log("EXAMPLE seoo offline:", JSON.stringify({
  kw: ex.kw, demand: ex.demand, kd: ex.kd, cpc: ex.cpc,
  overall: ex.overall, verdict: ex.verdict,
  demand_reason: ex.reasons.demand,
  no_data_terms: ex.scores.filter(v => v === null).length + "/40",
}));
console.log("ALL JS PASS");
