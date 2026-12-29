// Recompute derive.us27 (l.s01a.toy-arrow): HPP lattice gas, 96 x 96 sites, seeds 1 to 5, run forward then backward.
// Usage: npx tsx cli/recheck-us27.ts
import { makeSim, DEF } from "../src/engine";
const run = (c: any): any => { const s: any = makeSim({ ...DEF, family: "G", size: 96, echo: true, ...c }); while (s.done < s.total) s.stepOnce(); return s.finish().m; };
const arms: [string, any][] = [
  ["ordered start, 2000 steps", { gstart: "blob", steps: 2000 }], ["ordered start, 1000 steps", { gstart: "blob", steps: 1000 }],
  ["ordered start, 500 steps", { gstart: "blob", steps: 500 }], ["mixed start, 2000 steps", { gstart: "random", steps: 2000 }],
  ["ordered start with 2% noise, 2000 steps", { gstart: "blob", steps: 2000, gnoise: 0.02 }]];
for (const [name, c] of arms) {
  const r = [1, 2, 3, 4, 5].map((seed) => run({ ...c, seed })); const mean = (k: string) => r.reduce((p, x) => p + x[k], 0) / r.length;
  console.log(`${name}: S ${mean("S0").toFixed(3)} -> ${mean("S").toFixed(3)} of ${mean("Sref").toFixed(3)}; backward run misses ${(100 * mean("echoMismatch")).toFixed(2)}% of sites`);
}
