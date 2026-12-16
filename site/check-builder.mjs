// Check the "Build a universe" path wrapper against the locked engine.
// 1. A constant path (the same dials in every era) gives exactly evaluate(): every stage's status,
//    upContested, and link results, for many dial settings and several ways of cutting eras.
// 2. A changing path checks each stage with its own era's dials and carries breaks forward.
// Usage: node site/check-builder.mjs [path/to/data/builder.json]
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const engine = await import(pathToFileURL(join(root, "engine/atlas.js")).href);
const path = await import(pathToFileURL(join(root, "static/builder-path.js")).href);
const { evaluate, OURS, DIAL_DEFS, STAGES } = engine;

let failures = 0;
function fail(msg) {
  failures++;
  if (failures < 20) console.error("FAIL " + msg);
}

const ids = [...STAGES].sort((a, b) => a.order - b.order).map((s) => s.id);
const partitions = [
  [{ id: "all", stages: ids }],
  ids.map((id) => ({ id, stages: [id] })),
  // Four eras cut where the builder's eras start (site/builder_data.py), found by id so new stages keep the cut.
  (() => {
    const [b, c, d] = ["s03q.quarks", "s07g.galaxies", "s06.chemistry"].map((id) => ids.indexOf(id));
    return [{ id: "a", stages: ids.slice(0, b) }, { id: "b", stages: ids.slice(b, c) }, { id: "c", stages: ids.slice(c, d) }, { id: "d", stages: ids.slice(d) }];
  })(),
];
const builderJson = process.argv[2];
if (builderJson) {
  const data = JSON.parse(readFileSync(builderJson, "utf8"));
  const eras = data.eras.map((e) => ({ id: e.id, stages: e.stages }));
  const seen = eras.flatMap((e) => e.stages);
  if (seen.length !== ids.length || new Set(seen).size !== ids.length || !ids.every((id) => seen.includes(id))) {
    fail("builder.json eras must hold every stage exactly once");
  }
  partitions.unshift(eras);
}

// Deterministic sampler.
let seed = 12345;
function rnd() {
  seed = (seed * 1103515245 + 12345) % 2147483648;
  return seed / 2147483648;
}
function sample(def) {
  const [lo, hi] = def.range;
  if (def.scale === "discrete") return Math.round(lo + rnd() * (hi - lo));
  if (def.scale === "log") return 10 ** (Math.log10(lo) + rnd() * (Math.log10(hi) - Math.log10(lo)));
  if (def.scale === "symlog") return engine.symlogInverse(engine.symlogForward(lo) + rnd() * (engine.symlogForward(hi) - engine.symlogForward(lo)));
  return lo + rnd() * (hi - lo);
}

const settings = [{}];
for (let i = 0; i < 400; i++) {
  const d = {};
  for (const def of DIAL_DEFS) {
    if (rnd() < 0.5) d[def.id] = sample(def);
  }
  settings.push(d);
}
// edges the rules care about
settings.push({ dimensions: 4 }, { dimensions: 2 }, { arrow: 0 }, { arrow: 2 }, { cosmological_constant: 500 }, { cosmological_constant: -20 },
  { alpha: 0.25 }, { alpha: 0.5 }, { beta: 50 }, { beta: 90 }, { strong: 0.1 }, { strong: -0.1 }, { weak_scale: 6 }, { strong_cp_angle: 0.3 }, { fluctuation_amplitude: 0.02 }, { fluctuation_amplitude: 6 }, { baryon_asymmetry: 6 });

let compared = 0;
for (const dials of settings) {
  const want = evaluate(dials);
  const regionDials = {};
  for (const [k, v] of Object.entries(dials)) regionDials[k] = { mode: "path", values: [v, v, v, v, ...ids.map(() => v)] };
  for (const eras of partitions) {
    for (const region of [{ id: "fixed", dials: Object.fromEntries(Object.entries(dials).map(([k, v]) => [k, { mode: "fixed", value: v }])) }, { id: "path", dials: regionDials }]) {
      const got = path.evaluatePath(evaluate, eras, region, OURS);
      if (got.stages.length !== want.stages.length) {
        fail("stage count differs");
        continue;
      }
      want.stages.forEach((w, i) => {
        const g = got.stages[i];
        compared++;
        if (g.id !== w.id) fail(`order differs at ${i}: ${g.id} vs ${w.id}`);
        if (g.status !== w.status) fail(`${JSON.stringify(dials)} ${w.id}: path ${g.status}, evaluate ${w.status}`);
        if (g.upContested !== w.upContested) fail(`${JSON.stringify(dials)} ${w.id}: upContested differs`);
        const gl = g.links.map((l) => l.id + "=" + l.status + ":" + l.reason).join("|");
        const wl = w.links.map((l) => l.id + "=" + l.status + ":" + l.reason).join("|");
        if (gl !== wl) fail(`${w.id}: links differ`);
      });
    }
  }
}

// Changing paths.
const eras4 = partitions[builderJson ? 0 : 2];
function statuses(dialPath) {
  const region = { id: "main", dials: {} };
  for (const [k, values] of Object.entries(dialPath)) region.dials[k] = { mode: "path", values };
  return Object.fromEntries(path.evaluatePath(evaluate, eras4, region, OURS).stages.map((s) => [s.id, s]));
}
const late = statuses({ cosmological_constant: [1, 1, 1, 500] });
if (late["s07g.galaxies"].status !== "PASS") fail("dark energy rising after the star era must leave galaxies working");
if (evaluate({ cosmological_constant: 500 }).stages.find((s) => s.id === "s07g.galaxies").status !== "FAIL") fail("constant 500 must break galaxies");
const dims = statuses({ dimensions: [3, 3, 3, 4] });
if (dims["s03.orbits-atoms-gravity"].status !== "PASS") fail("orbits are checked in era 1");
if (dims["s09.planets"].status !== "FAIL") fail("planets are checked with era 4 dimensions");
if (dims["s11.life"].status !== "BLOCKED" || !dims["s11.life"].blockedBy.includes("s09.planets")) fail("life must be cut off by the planet break");
const early = statuses({ dimensions: [4, 3, 3, 3] });
if (early["s03.orbits-atoms-gravity"].status !== "FAIL") fail("an early break must show in its own era");
if (early["s13.carers"].status !== "BLOCKED") fail("an early break must carry forward to the last stage");
const dip = statuses({ alpha: [OURS.alpha, OURS.alpha * 0.5, OURS.alpha * 0.5, OURS.alpha * 15] });
if (dip["s05.hydrogen-table"].status !== "PASS") fail("alpha at half ours keeps nuclei");
if (dip["s08.fusion-hoyle"].status !== "CONTESTED") fail("alpha at half ours puts carbon-making in dispute");
if (dip["s06.chemistry"].status !== "WEAK") fail("alpha at 15x ours in the last era makes water chemistry weak");
if (!dip["s11.life"].upContested) fail("life rests on a disputed step");

if (failures) {
  console.error(`${failures} failure(s)`);
  process.exit(1);
}
console.log(`builder path check ok: ${settings.length} dial settings, ${partitions.length} era cuts, ${compared} stage comparisons; constant path equals evaluate().`);
