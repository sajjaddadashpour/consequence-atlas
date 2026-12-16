/* Dial paths over time, checked with the locked atlas engine.
 *
 * This file does no physics. It takes the engine's own evaluate() as an argument, calls it once
 * per era with that era's dial values, keeps each stage's own result from its own era, and then
 * carries breaks forward along `requires` with the same rule evaluate() uses:
 *   a stage is BLOCKED when any stage it requires is FAIL or BLOCKED;
 *   upContested is set when any stage it requires is CONTESTED or itself upContested.
 * When every era holds the same values the result equals evaluate() stage for stage
 * (site/check-builder.mjs checks this).
 *
 * State shape (ready for future sandbox regions, each with its own dials):
 *   { regions: [ { id: "main", dials: { alpha: { mode: "fixed", value }, beta: { mode: "path", values: [..one per era..] } } } ] }
 * A dial left out of `dials` stays at ours.
 */

// Same ranking as the engine's own reduce over link statuses (site/engine/atlas.js).
export const RANK = { PASS: 0, OPEN: 1, WEAK: 2, CONTESTED: 3, FAIL: 4 };

export function emptyRegion(id) {
  return { id: id || "main", dials: {} };
}

export function emptyState() {
  return { regions: [emptyRegion("main")] };
}

/** The value a dial takes in one era. */
export function dialValueAt(spec, era, fallback) {
  if (!spec) return fallback;
  if (spec.mode === "path" && Array.isArray(spec.values)) {
    const v = spec.values[Math.min(era, spec.values.length - 1)];
    return v === undefined || v === null ? fallback : v;
  }
  return spec.value === undefined || spec.value === null ? fallback : spec.value;
}

/** Engine dial values for one era of one region. `ours` maps engine ids to our values. */
export function dialsForEra(region, era, ours) {
  const out = {};
  const dials = (region && region.dials) || {};
  for (const key of Object.keys(ours)) out[key] = dialValueAt(dials[key], era, ours[key]);
  return out;
}

/** True when some dial takes different values in different eras. */
export function hasPath(region, eraCount) {
  const dials = (region && region.dials) || {};
  return Object.keys(dials).some(function (key) {
    const spec = dials[key];
    if (!spec || spec.mode !== "path") return false;
    const first = dialValueAt(spec, 0, null);
    for (let e = 1; e < eraCount; e++) if (dialValueAt(spec, e, null) !== first) return true;
    return false;
  });
}

function ownStatus(stage) {
  // The engine folds every incoming link into the worst status; s00 carries one PASS line.
  const lines = stage.links || [];
  return lines.reduce(function (w, l) { return RANK[l.status] > RANK[w] ? l.status : w; }, "PASS");
}

/**
 * Check a region whose dials may change between eras.
 * eras: [{ id, stages: [stage ids] }, ...] in time order. Every stage must sit in exactly one era.
 * Returns { eraDials, evals, stages } with stages in the engine's time order.
 */
export function evaluatePath(evaluate, eras, region, ours) {
  const eraOf = {};
  eras.forEach(function (era, i) {
    era.stages.forEach(function (sid) { eraOf[sid] = i; });
  });
  const eraDials = eras.map(function (_, i) { return dialsForEra(region, i, ours); });
  const evals = eraDials.map(function (d) { return evaluate(d); });
  const order = evals[0].stages.map(function (s) { return s.id; });
  const map = {};
  const out = [];
  for (const sid of order) {
    const e = eraOf[sid];
    if (e === undefined) throw new Error("stage " + sid + " is in no era");
    const own = evals[e].stages.find(function (s) { return s.id === sid; });
    const ups = own.requires.map(function (p) { return map[p]; });
    const blockedBy = ups.filter(function (u) { return u && (u.status === "FAIL" || u.status === "BLOCKED"); });
    const upContested = ups.some(function (u) { return u && (u.status === "CONTESTED" || u.upContested); });
    const mine = ownStatus(own);
    const row = {
      id: sid,
      name: own.name,
      order: own.order,
      requires: own.requires,
      era: e,
      own: mine,
      status: blockedBy.length ? "BLOCKED" : mine,
      upContested: upContested,
      blockedBy: blockedBy.map(function (u) { return u.id; }),
      links: own.links,
      honesty: own.honesty,
      sources: own.sources,
    };
    map[sid] = row;
    out.push(row);
  }
  return { eraDials: eraDials, evals: evals, stages: out };
}

/** The first stage, in time order, that breaks on its own (FAIL), or null. */
export function firstBreak(stages) {
  return stages.find(function (s) { return s.status === "FAIL"; }) || null;
}
