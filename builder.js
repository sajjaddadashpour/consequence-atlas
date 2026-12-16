/* Build a universe (lab.html). A guided page over the locked atlas engine.
 * The engine's maths is untouched: this file calls evaluate() through builder-path.js, once per era.
 * Data (dial words, eras, toolbox) comes from data/builder.json, generated from the repo files. */
import { OURS, evaluate, symlogForward, symlogInverse } from "./engine/atlas.js";
import { emptyState, evaluatePath, firstBreak, hasPath } from "./builder-path.js";

const $ = (id) => document.getElementById(id);
const STEPS = 1000;

const STATUS_WORD = {
  PASS: "Works",
  WEAK: "Works, weakly",
  OPEN: "Not settled yet",
  CONTESTED: "Disputed",
  FAIL: "Breaks",
  BLOCKED: "Cut off",
};
const ARROW_WORD = {
  0: "0: no arrow (laws run both ways, no low-entropy start)",
  1: "1: ours (laws run both ways, low-entropy start)",
  2: "2: laws that only run one way",
};
const LOG_DIALS = new Set(["alpha", "beta", "weak_scale", "fluctuation_amplitude", "baryon_asymmetry"]);

const PRESETS = [
  {
    id: "alpha-dip",
    label: "α drops, then rises",
    about: "Electric strength halves while stars form, then climbs to 15 times ours.",
    dials: { alpha: { mode: "path", values: [1, 0.5, 0.5, 15] } },
  },
  {
    id: "lambda-late",
    label: "Dark energy jumps late",
    about: "Dark energy stays ours until stars exist, then jumps to 500 times ours. Try the same 500 as one value to compare.",
    dials: { cosmological_constant: { mode: "path", values: [1, 1, 1, 500] } },
  },
  {
    id: "lambda-negative",
    label: "Dark energy turns negative",
    about: "Dark energy flips to -20 times ours once planets form.",
    dials: { cosmological_constant: { mode: "path", values: [1, 1, 1, -20] } },
  },
];

const state = {
  data: null,
  model: emptyState(),
  ours: null,
  oursResult: null,
  result: null,
  preset: null,
  raf: 0,
  urlTimer: 0,
};

// Read the address before the map tools below rewrite the hash.
const START_HASH = location.hash || "";
const START_SEARCH = location.search || "";

function region() {
  return state.model.regions[0];
}

function esc(value) {
  return String(value == null ? "" : value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function mark(label) {
  if (window.AtlasMarks && label && window.AtlasMarks.MARKS[label]) return window.AtlasMarks.html(label);
  return '<span class="pill">' + esc(label || "No label") + "</span>";
}

function labelWords(label) {
  return window.AtlasMarks ? window.AtlasMarks.words(label) : label;
}

function dataVersion() {
  try {
    const b = JSON.parse(($("boot") && $("boot").textContent) || "{}");
    return (b.source_commit || "").slice(0, 12) || String(Date.now());
  } catch (e) {
    return String(Date.now());
  }
}

function fmt(x) {
  if (!Number.isFinite(x)) return String(x);
  if (x === 0) return "0";
  const ax = Math.abs(x);
  if (ax >= 10000 || ax < 0.0001) return x.toExponential(2).replace("e+", "e");
  const p = Number(x.toPrecision(3));
  return String(p);
}

// ---------- dials ----------

function dialById(id) {
  return state.data.dials.find(function (d) { return d.id === id; });
}

function isDiscrete(d) {
  return d.scale === "discrete";
}

function toT(d, v) {
  const lo = Number(d.range[0]);
  const hi = Number(d.range[1]);
  if (d.scale === "log") return (Math.log10(v) - Math.log10(lo)) / (Math.log10(hi) - Math.log10(lo));
  if (d.scale === "symlog") {
    const u0 = symlogForward(lo), u1 = symlogForward(hi);
    return (symlogForward(v) - u0) / (u1 - u0);
  }
  return (v - lo) / (hi - lo);
}

function fromT(d, t) {
  const lo = Number(d.range[0]);
  const hi = Number(d.range[1]);
  let v;
  if (d.scale === "log") v = 10 ** (Math.log10(lo) + t * (Math.log10(hi) - Math.log10(lo)));
  else if (d.scale === "symlog") {
    const u0 = symlogForward(lo), u1 = symlogForward(hi);
    v = symlogInverse(u0 + t * (u1 - u0));
  } else v = lo + t * (hi - lo);
  if (isDiscrete(d)) v = Math.round(v);
  return v;
}

function oursOf(d) {
  return state.ours[d.id];
}

function sameAsOurs(d, v) {
  const o = oursOf(d);
  if (v === o) return true;
  return Math.abs(v - o) <= Math.max(1e-12, Math.abs(o) * 1e-6);
}

/** Slider position to value, snapping to ours when close so "ours" is easy to land on. */
function sliderValue(d, pos) {
  if (isDiscrete(d)) return Number(pos);
  const t = Number(pos) / STEPS;
  const tOurs = toT(d, oursOf(d));
  if (Math.abs(t - tOurs) <= 0.006) return oursOf(d);
  const v = fromT(d, t);
  return Number(v.toPrecision(4));
}

function sliderPos(d, v) {
  if (isDiscrete(d)) return v;
  return Math.round(Math.max(0, Math.min(1, toT(d, v))) * STEPS);
}

function describe(d, v) {
  if (d.id === "arrow") return ARROW_WORD[v] || String(v);
  if (d.id === "dimensions") return v + (v === 3 ? " (ours)" : "");
  if (sameAsOurs(d, v)) return fmt(v) + " (ours)";
  if (LOG_DIALS.has(d.id)) {
    const r = v / oursOf(d);
    return fmt(v) + " (" + fmt(r) + " × ours)";
  }
  if (d.id === "cosmological_constant") return fmt(v) + " × ours";
  if (d.id === "strong") return (v > 0 ? "+" : "") + fmt(v * 100) + "%";
  if (d.id === "strong_cp_angle") return fmt(v) + " rad";
  return fmt(v);
}

function oursWords(d) {
  const o = oursOf(d);
  if (d.id === "arrow") return "1 (low-entropy start)";
  if (d.id === "cosmological_constant") return "1 (our value is the unit)";
  if (d.id === "strong") return "0 (no change)";
  if (d.id === "strong_cp_angle") return "0";
  if (d.id === "weak_scale" || d.id === "fluctuation_amplitude" || d.id === "baryon_asymmetry") return "1 (our value is the unit)";
  return fmt(o);
}

function specOf(id) {
  return region().dials[id] || null;
}

function valueAt(id, era) {
  const spec = specOf(id);
  const d = dialById(id);
  if (!spec) return oursOf(d);
  if (spec.mode === "path") return spec.values[era];
  return spec.value;
}

function setFixed(id, v) {
  const d = dialById(id);
  if (sameAsOurs(d, v)) delete region().dials[id];
  else region().dials[id] = { mode: "fixed", value: v };
}

function setPathValue(id, era, v) {
  const d = dialById(id);
  const spec = specOf(id) || { mode: "path", values: eraFill(oursOf(d)) };
  spec.mode = "path";
  spec.values[era] = sameAsOurs(d, v) ? oursOf(d) : v;
  region().dials[id] = spec;
  tidy(id);
}

function eraFill(v) {
  return state.data.eras.map(function () { return v; });
}

/** Drop a dial from the state when it is ours in every era; keep the path mode otherwise. */
function tidy(id) {
  const d = dialById(id);
  const spec = specOf(id);
  if (!spec || spec.mode !== "path") return;
  if (spec.values.every(function (v) { return sameAsOurs(d, v); })) spec.oursEverywhere = true;
  else delete spec.oursEverywhere;
}

function changedCount() {
  return Object.keys(region().dials).filter(function (id) {
    const spec = region().dials[id];
    return !(spec.mode === "path" && spec.oursEverywhere);
  }).length;
}

// ---------- rendering: step 1 ----------

function renderStart() {
  const list = $("b-start-list");
  list.innerHTML = state.data.dials.map(function (d) {
    const sym = d.symbol && d.symbol.length <= 3 && d.short.indexOf(d.symbol) < 0 ? ' <span class="b-sym">' + esc(d.symbol) + "</span>" : "";
    return '<div class="b-start-row"><dt>' + esc(d.short) + sym +
      "</dt><dd>" + esc(d.plain) + '</dd><dd class="b-ours">Ours: <b>' + esc(oursWords(d)) + "</b></dd></div>";
  }).join("");
  const extra = state.data.dials_not_checked || [];
  if (extra.length) {
    const p = document.createElement("p");
    p.className = "b-quiet";
    p.textContent = extra.length + " more dials are recorded (" + extra.map(function (d) { return d.name.toLowerCase(); }).join(", ") + "), but no check uses them yet.";
    list.after(p);
  }
}

function renderStartState() {
  const n = changedCount();
  $("b-start-state").textContent = n === 0 ? "All dials are at our values." : n === 1 ? "1 dial differs from ours." : n + " dials differ from ours.";
}

// ---------- rendering: step 2 ----------

function eraShort(i) {
  return "Era " + (i + 1);
}

function renderEras() {
  const names = {};
  state.data.stages.forEach(function (s) { names[s.id] = s.name; });
  $("b-eras").innerHTML = state.data.eras.map(function (era, i) {
    return '<li><b>' + esc(eraShort(i)) + ". " + esc(era.name) + '</b><span class="b-quiet">' +
      esc(era.stages.map(function (sid) { return plainName(names[sid] || sid); }).join(", ")) + "</span></li>";
  }).join("");
  const sel = $("b-to-map-era");
  if (sel) {
    sel.innerHTML = state.data.eras.map(function (era, i) {
      return '<option value="' + i + '">' + esc(eraShort(i) + ": " + era.name) + "</option>";
    }).join("");
  }
}

function plainName(name) {
  return String(name).replace(/\s*\(.*?\)\s*/g, " ").trim();
}

function renderPresets() {
  const box = $("b-presets");
  box.innerHTML = PRESETS.map(function (p) {
    return '<button type="button" class="b-chip" data-preset="' + esc(p.id) + '" aria-pressed="false">' + esc(p.label) + "</button>";
  }).join(" ");
  box.addEventListener("click", function (ev) {
    const btn = ev.target.closest("[data-preset]");
    if (!btn) return;
    const p = PRESETS.find(function (x) { return x.id === btn.dataset.preset; });
    if (!p) return;
    applyPreset(p);
  });
}

function applyPreset(p) {
  region().dials = {};
  Object.keys(p.dials).forEach(function (id) {
    const d = dialById(id);
    const spec = p.dials[id];
    // Log dials in presets are written as multiples of ours; dark energy is already in units of ours.
    const scale = LOG_DIALS.has(id) ? oursOf(d) : 1;
    if (spec.mode === "path") {
      region().dials[id] = { mode: "path", values: spec.values.map(function (v) { return v * scale; }) };
      tidy(id);
    } else setFixed(id, spec.value * scale);
  });
  state.preset = p.id;
  renderDials();
  update();
  const note = $("b-preset-note");
  if (note) note.textContent = p.about;
}

function controlHtml(d, key, value, label) {
  const id = "b-" + d.id + "-" + key;
  if (isDiscrete(d)) {
    const lo = Number(d.range[0]), hi = Number(d.range[1]);
    let opts = "";
    for (let v = lo; v <= hi; v++) {
      const words = d.id === "arrow" ? ARROW_WORD[v] : String(v) + (v === oursOf(d) ? " (ours)" : "");
      opts += '<option value="' + v + '"' + (v === value ? " selected" : "") + ">" + esc(words) + "</option>";
    }
    return '<label class="b-ctl" for="' + id + '"><span class="b-ctl-label">' + esc(label) + "</span>" +
      '<select id="' + id + '" data-dial="' + d.id + '" data-key="' + key + '">' + opts + "</select></label>";
  }
  const oursPct = (Math.max(0, Math.min(1, toT(d, oursOf(d)))) * 100).toFixed(2);
  return '<label class="b-ctl" for="' + id + '"><span class="b-ctl-label">' + esc(label) + "</span>" +
    '<span class="b-slider" style="--ours:' + oursPct + '%"><input type="range" id="' + id + '" min="0" max="' + STEPS + '" step="1" value="' +
    sliderPos(d, value) + '" data-dial="' + d.id + '" data-key="' + key + '" aria-describedby="' + id + '-out"></span>' +
    '<output id="' + id + '-out" class="b-out">' + esc(describe(d, value)) + "</output></label>";
}

function renderDials() {
  const box = $("b-dials");
  box.innerHTML = state.data.dials.map(function (d) {
    const spec = specOf(d.id);
    const isPath = Boolean(spec && spec.mode === "path");
    let body;
    if (isPath) {
      body = '<div class="b-path">' + state.data.eras.map(function (era, i) {
        return controlHtml(d, String(i), spec.values[i], eraShort(i) + ". " + era.name);
      }).join("") + "</div>";
    } else {
      body = controlHtml(d, "fixed", valueAt(d.id, 0), "Value");
    }
    const changed = spec && !(isPath && spec.oursEverywhere);
    return '<fieldset class="b-dial' + (changed ? " is-changed" : "") + '" data-dial="' + d.id + '">' +
      '<legend><span class="b-dial-name">' + esc(d.short) + "</span>" +
      '<span class="b-mode" role="group" aria-label="How this dial is set">' +
      '<button type="button" data-mode="fixed" data-dial="' + d.id + '" aria-pressed="' + (!isPath) + '">One value</button>' +
      '<button type="button" data-mode="path" data-dial="' + d.id + '" aria-pressed="' + isPath + '">Changes over time</button>' +
      "</span></legend>" + body + "</fieldset>";
  }).join("");
  syncPresetButtons();
}

function syncPresetButtons() {
  document.querySelectorAll("[data-preset]").forEach(function (b) {
    b.setAttribute("aria-pressed", String(b.dataset.preset === state.preset));
  });
}

function onDialInput(ev) {
  const el = ev.target;
  if (!el.dataset || !el.dataset.dial) return;
  const d = dialById(el.dataset.dial);
  if (!d) return;
  const v = el.tagName === "SELECT" ? Number(el.value) : sliderValue(d, el.value);
  if (el.dataset.key === "fixed") setFixed(d.id, v);
  else setPathValue(d.id, Number(el.dataset.key), v);
  state.preset = null;
  syncPresetButtons();
  const out = document.getElementById(el.id + "-out");
  if (out) out.textContent = describe(d, v);
  const fs = el.closest(".b-dial");
  if (fs) {
    const spec = specOf(d.id);
    fs.classList.toggle("is-changed", Boolean(spec && !(spec.mode === "path" && spec.oursEverywhere)));
  }
  scheduleUpdate();
}

function onModeClick(ev) {
  const btn = ev.target.closest("[data-mode]");
  if (!btn) return;
  const d = dialById(btn.dataset.dial);
  const spec = specOf(d.id);
  if (btn.dataset.mode === "path") {
    if (spec && spec.mode === "path") return;
    const v = spec ? spec.value : oursOf(d);
    region().dials[d.id] = { mode: "path", values: eraFill(v) };
    tidy(d.id);
  } else {
    if (!spec || spec.mode !== "path") return;
    setFixed(d.id, spec.values[0]);
  }
  state.preset = null;
  renderDials();
  update();
  const again = document.querySelector('.b-dial[data-dial="' + d.id + '"] [data-mode="' + btn.dataset.mode + '"]');
  if (again) again.focus();
}

// ---------- rendering: step 3 ----------

function scheduleUpdate() {
  if (state.raf) return;
  state.raf = requestAnimationFrame(function () {
    state.raf = 0;
    update();
  });
}

function changedDialsIn(era) {
  return state.data.dials.filter(function (d) {
    return !sameAsOurs(d, valueAt(d.id, era));
  }).map(function (d) {
    return esc(d.short) + " " + esc(describe(d, valueAt(d.id, era)));
  });
}

function stageInfo(id) {
  return state.data.stages.find(function (s) { return s.id === id; }) || { links: [], requires: [] };
}

function statusHtml(status) {
  return '<span class="b-status" data-status="' + status + '"><i class="sw"></i>' + esc(STATUS_WORD[status] || status) + "</span>";
}

function stageRow(row, oursRow) {
  const info = stageInfo(row.id);
  const names = {};
  state.result.stages.forEach(function (s) { names[s.id] = s.name; });
  const plainById = {};
  info.links.forEach(function (l) { plainById[l.id] = l; });
  const parts = [];
  if (row.status === "BLOCKED") {
    parts.push("<p><b>Cut off.</b> It needs " + row.blockedBy.map(function (id) { return esc(plainName(names[id] || id)); }).join(" and ") +
      ", which did not hold.</p>");
  }
  if (row.upContested && row.status !== "BLOCKED") parts.push('<p class="b-quiet">An earlier step it rests on is disputed.</p>');
  const real = row.links.filter(function (l) { return l.from; });
  if (!real.length) {
    parts.push("<p>You choose the rules. Nothing is checked here.</p>");
  } else {
    parts.push('<ul class="b-reasons">' + real.map(function (l) {
      const p = plainById[l.id];
      const link = p ? ' <a href="registry.html#link/' + encodeURIComponent(l.id) + '">Open the record</a>' : "";
      return '<li data-status="' + l.status + '">' + statusHtml(l.status) + " " + mark(l.label) +
        "<p>" + esc(p && p.plain ? p.plain : "") + "</p>" +
        '<p class="b-found"><span class="b-quiet">What the check found:</span> ' + esc(l.reason) + link + "</p></li>";
    }).join("") + "</ul>");
  }
  const changed = changedDialsIn(row.era);
  parts.push('<p class="b-quiet">Checked with the dials of ' + esc(eraShort(row.era)) + ". " +
    (changed.length ? "Changed: " + changed.join("; ") + "." : "All dials at ours.") + "</p>");
  const diff = oursRow && oursRow.status !== row.status;
  return '<li class="b-stage" data-id="' + esc(row.id) + '" data-status="' + row.status + '"><details><summary>' + statusHtml(row.status) +
    '<span class="b-stage-name">' + esc(row.name) + "</span>" +
    (diff ? '<span class="b-diff">ours: ' + esc(STATUS_WORD[oursRow.status]) + "</span>" : "") +
    "</summary>" + parts.join("") + "</details></li>";
}

function summarize(result) {
  const stages = result.stages;
  const brk = firstBreak(stages);
  const after = stages.filter(function (s) { return s.status === "BLOCKED"; }).length;
  const disputed = stages.filter(function (s) { return s.status === "CONTESTED"; }).map(function (s) { return plainName(s.name); });
  const weak = stages.filter(function (s) { return s.status === "WEAK"; }).map(function (s) { return plainName(s.name); });
  const open = stages.filter(function (s) { return s.status === "OPEN"; }).map(function (s) { return plainName(s.name); });
  const same = stages.every(function (s, i) { return s.status === state.oursResult.stages[i].status; });
  const bits = [];
  if (brk) {
    bits.push("It breaks at " + plainName(brk.name) + ", in " + eraShort(brk.era) + ".");
    if (after) bits.push(after + (after === 1 ? " later step is" : " later steps are") + " cut off.");
  } else {
    bits.push("Nothing breaks.");
  }
  if (disputed.length) bits.push("Disputed: " + disputed.join(", ") + ".");
  if (weak.length) bits.push("Works weakly: " + weak.join(", ") + ".");
  if (!brk && open.length) bits.push("Not settled yet, even in ours: " + open.join(", ") + ".");
  if (same && changedCount()) bits.push("Every step comes out the same as in ours.");
  return bits.join(" ");
}

function update() {
  state.result = evaluatePath(evaluate, state.data.eras, region(), state.ours);
  const oursMap = {};
  state.oursResult.stages.forEach(function (s) { oursMap[s.id] = s; });
  const openIds = new Set(Array.from(document.querySelectorAll(".b-stage details[open]")).map(function (el) {
    return el.parentElement.dataset.id;
  }));
  $("b-chain").innerHTML = state.data.eras.map(function (era, i) {
    const rows = state.result.stages.filter(function (s) { return s.era === i; });
    return '<section class="b-era"><h3>' + esc(eraShort(i) + ". " + era.name) + "</h3>" +
      '<p class="b-quiet">' + esc(era.blurb) + "</p>" +
      '<ol class="b-stages">' + rows.map(function (r) {
        return stageRow(r, oursMap[r.id]);
      }).join("") + "</ol></section>";
  }).join("");
  document.querySelectorAll(".b-stage").forEach(function (li) {
    if (openIds.has(li.dataset.id)) li.querySelector("details").open = true;
  });
  $("b-summary").textContent = summarize(state.result);
  const presetNote = $("b-preset-note");
  if (presetNote && !state.preset) presetNote.textContent = "";
  renderStartState();
  scheduleUrl();
}

// ---------- step 4: toolbox ----------

function group(title, count, inner, open) {
  return '<details class="b-group"' + (open ? " open" : "") + "><summary>" + esc(title) +
    (count != null ? ' <span class="b-count">' + count + "</span>" : "") + "</summary>" + inner + "</details>";
}

function windowLines() {
  const w = evaluate(state.ours).windows;
  const t = w.thresholds;
  const der = w.derived;
  const A = state.ours.alpha;
  const B = state.ours.beta;
  const x = function (v, o) { return fmt(v / o); };
  const starMax = t.D6_alpha_max_at_our_beta;
  return [
    ["Space dimensions", "Only 3 gives gravity, stable orbits, ordinary atoms and planets."],
    ["Arrow of time", "Records and memory need 1 (a low-entropy start) or 2. With 0 there are no traces of the past."],
    ["Electric strength α", "Below 0.2 atoms stay ordinary. From 0.2 to 1/3 it is disputed. Above that atoms break."],
    ["Electric strength α", "Up to " + fmt(t.alpha_max_Fe.finite_size) + " (" + x(t.alpha_max_Fe.finite_size, A) + " × ours) the periodic table still reaches iron. Up to " +
      fmt(t.alpha_max_O.finite_size) + " (" + x(t.alpha_max_O.finite_size, A) + " × ours) it still has oxygen."],
    ["Electric strength α", "Hydrogen stays stable up to about " + fmt(der.D9.r_crit_central) + " × ours (unsure between " + fmt(der.D9.r_crit_lo) + " and " + fmt(der.D9.r_crit_hi) + " × ours)."],
    ["Electric strength α", "With our β, stars work up to α = " + fmt(starMax.Barnes2012) + ", are disputed up to " + fmt(starMax.Adams2019) +
      ", and need α above " + fmt(t.D6_alpha_min_at_our_beta) + " to burn slowly."],
    ["Electric strength α", "Within 2% of ours, stars making carbon and oxygen is settled. Further out it is disputed."],
    ["Electric strength α", "Water chemistry holds up to 10 × ours. Above that it works only weakly."],
    ["Mass ratio β", "Below " + fmt(t.beta_max_ordered) + " (" + x(t.beta_max_ordered, B) + " × ours) nuclei sit still inside molecules, so chemistry works."],
    ["Strong force", "From -4% to +6% the first fusion step in stars is settled. Outside, it is disputed. Within ±0.5% carbon-making is settled."],
    ["Dark energy Λ", "Below " + fmt(t.lambda_galaxy) + " × ours the first galaxies can form."],
    ["Dark energy Λ", "Above " + fmt(t.lambda_lifetime) + " × ours the universe lasts 13.8 billion years. Down to " + fmt(t.lambda_lifetime_loose) + " it lasts 5 billion years (disputed)."],
    ["Weak scale", "Below " + fmt(t.weak_scale_max) + " × ours nuclei beyond hydrogen are stable."],
    ["Strong CP angle", "Below " + fmt(t.strong_cp_angle_max) + " radians stars still make carbon."],
    ["Early ripples", "Above " + fmt(t.fluctuation_amplitude_min) + " × ours gas in galaxies cools into stars; above " + fmt(t.fluctuation_amplitude_max) + " × ours passing stars may disturb planets (uncertain)."],
    ["Matter left over", "Below " + fmt(t.baryon_asymmetry_max) + " × ours dark matter outweighs ordinary matter, so the seeds of galaxies survive."],
  ];
}

function windowGroups() {
  const out = [];
  windowLines().forEach(function (l) {
    const last = out[out.length - 1];
    if (last && last[0] === l[0]) last[1].push(l[1]);
    else out.push([l[0], [l[1]]]);
  });
  return out;
}

function renderToolbox() {
  const tb = state.data.toolbox;
  const html = [];
  const sectors = {};
  tb.limits.forEach(function (c) { (sectors[c.sector_words] = sectors[c.sector_words] || []).push(c); });
  const limitRow = function (c) {
    return "<li><b>" + esc(c.title) + "</b> " + mark(c.label) + (c.bound_words ? ' <span class="b-quiet">(' + esc(c.bound_words) + ")</span>" : "") +
      "<p>" + esc(c.plain) + ' <a href="' + esc(c.github) + '">File</a></p></li>';
  };
  html.push(group("Limits any theory must meet", tb.limits.length,
    '<p class="b-say">Tests from measurements and theorems. Any candidate must pass every one.</p>' +
    Object.keys(sectors).map(function (s) {
      return "<h4>" + esc(s) + ' <span class="b-count">' + sectors[s].length + '</span></h4><ul class="b-list">' + sectors[s].map(limitRow).join("") + "</ul>";
    }).join(""), false));
  html.push(group("Goals nobody has reached yet", tb.goals.length,
    '<p class="b-say">What a full theory should do. Missing one does not rule a theory out.</p><ul class="b-list">' + tb.goals.map(limitRow).join("") + "</ul>", false));
  html.push(group("Pieces you can borrow", tb.pieces.reduce(function (n, g) { return n + g.items.length; }, 0),
    '<p class="b-say">Parts taken from past attempts, sorted by the slot they fill. Pick one per slot. Each says how sure its numbers are.</p>' +
    tb.pieces.map(function (g) {
      return "<h4>" + esc(g.slot.replace(/-/g, " ")) + ' <span class="b-count">' + g.items.length + "</span></h4>" +
        (g.about ? '<p class="b-quiet">' + esc(g.about) + "</p>" : "") +
        '<ul class="b-list b-pieces">' + g.items.map(function (it) {
          return "<li>" + esc(it.title) + ' <span class="b-basis b-basis-' + esc(it.basis) + '">' + esc(it.basis_words) + "</span></li>";
        }).join("") + "</ul>";
    }).join("") + '<p class="b-quiet"><a href="' + esc((tb.pieces[0] || {}).github || "#") + '">The full catalog</a></p>', false));
  html.push(group("Results that are worked out", tb.proved.length,
    '<p class="b-say">Checked by a machine in Lean. A rule is proved outright. A derivation has its arithmetic checked from reviewed inputs; the physics inputs are still taken from papers.</p><ul class="b-list">' +
    tb.proved.map(function (r) {
      const used = r.links.map(function (l) {
        return '<a href="registry.html#link/' + encodeURIComponent(l.id) + '">' + esc(plainName(stageName(l.to))) + "</a> " + mark(l.label);
      }).join(", ");
      return "<li><b>" + esc(r.title) + '</b> <span class="b-quiet">' + esc(r.kind_words) + "</span><p>" + esc(r.means) +
        (used ? " Used by: " + used + "." : "") + ' <a href="' + esc(r.github) + '">Proof</a></p></li>';
    }).join("") + "</ul>", false));
  html.push(group("What the dials must allow", null,
    '<p class="b-say">The ranges that keep each step working, read from the checker at our values.</p><ul class="b-list">' +
    windowGroups().map(function (g) {
      return "<li><b>" + esc(g[0]) + "</b>" + (g[1].length === 1 ? "<p>" + esc(g[1][0]) + "</p>" :
        '<ul class="b-sub">' + g[1].map(function (t) { return "<li>" + esc(t) + "</li>"; }).join("") + "</ul>") + "</li>";
    }).join("") + "</ul>", false));
  html.push(group("What steps must hold", state.data.stages.length,
    '<p class="b-say">Each step needs the steps listed with it. If one of those breaks, this one is cut off.</p><ul class="b-list">' +
    state.data.stages.map(function (s) {
      const needs = s.requires.length ? s.requires.map(function (r) { return esc(plainName(r.name)); }).join(", ") : "nothing; you choose the rules";
      const labels = Array.from(new Set(s.links.map(function (l) { return l.label; })));
      return "<li><b>" + esc(plainName(s.name)) + "</b> needs " + needs + "." + (labels.length ? " Checked by " + labels.map(mark).join(" ") : "") + "</li>";
    }).join("") + "</ul>", false));
  $("b-toolbox").innerHTML = html.join("");
}

function stageName(id) {
  const s = state.data.stages.find(function (x) { return x.id === id; });
  return s ? s.name : id;
}

// ---------- address ----------

function encodeValue(d, v) {
  // Ours is written in full so it reads back exactly; anything else keeps 6 significant digits.
  return sameAsOurs(d, v) ? String(oursOf(d)) : String(Number(v.toPrecision(6)));
}

function encodeState() {
  const q = new URLSearchParams();
  const dials = region().dials;
  state.data.dials.forEach(function (d) {
    const spec = dials[d.id];
    if (!spec) return;
    if (spec.mode === "path") {
      if (spec.oursEverywhere) return;
      q.set(d.id, spec.values.map(function (v) { return encodeValue(d, v); }).join(","));
    } else q.set(d.id, encodeValue(d, spec.value));
  });
  return q.toString();
}

function inRange(d, v) {
  return Number.isFinite(v) && v >= Number(d.range[0]) && v <= Number(d.range[1]) && (!isDiscrete(d) || Number.isInteger(v));
}

function snapOurs(d, v) {
  return sameAsOurs(d, v) ? oursOf(d) : v;
}

function decodeState(search) {
  const q = new URLSearchParams(search);
  let any = false;
  state.data.dials.forEach(function (d) {
    if (!q.has(d.id)) return;
    const raw = q.get(d.id).split(",").map(Number);
    if (!raw.every(function (v) { return inRange(d, v); })) return;
    if (raw.length === 1) setFixed(d.id, snapOurs(d, raw[0]));
    else if (raw.length === state.data.eras.length) {
      region().dials[d.id] = { mode: "path", values: raw.map(function (v) { return snapOurs(d, v); }) };
      tidy(d.id);
    } else return;
    any = true;
  });
  return any;
}

/** Old links (lab.html#atlas?alpha=...) carry dials for the map tools. Use them here too. */
function decodeOldHash(hash, seed) {
  const raw = hash.replace(/^#/, "");
  if (!raw) return { any: false, expert: false };
  const qi = raw.indexOf("?");
  const path = qi < 0 ? raw : raw.slice(0, qi);
  const q = new URLSearchParams(qi < 0 ? "" : raw.slice(qi + 1));
  // The map tools write their whole state into the hash on every visit, so only a state that
  // differs from the plain map (another model, a dial off ours, other axes, a chosen step) opens them.
  const dialOff = state.data.dials.some(function (d) {
    return q.has(d.yaml) && !sameAsOurs(d, Number(q.get(d.yaml)));
  });
  const expert = (path !== "" && path !== "atlas") || dialOff || q.get("free") === "1" || q.has("stage") ||
    q.get("compare") === "1" || (q.has("x") && q.get("x") !== "alpha") || (q.has("y") && q.get("y") !== "beta");
  let any = false;
  if (seed && (path === "atlas" || path === "")) {
    state.data.dials.forEach(function (d) {
      if (!q.has(d.yaml)) return;
      const v = Number(q.get(d.yaml));
      if (!inRange(d, v) || sameAsOurs(d, v)) return;
      setFixed(d.id, v);
      any = true;
    });
  }
  return { any: any, expert: expert };
}

function scheduleUrl() {
  clearTimeout(state.urlTimer);
  state.urlTimer = setTimeout(writeUrl, 60);
}

function writeUrl() {
  const qs = encodeState();
  const next = location.pathname + (qs ? "?" + qs : "") + location.hash;
  if (next !== location.pathname + location.search + location.hash) history.replaceState(history.state, "", next);
}

function shareLink() {
  const qs = encodeState();
  const more = $("more-tools");
  const keepHash = more && more.open && location.hash && location.hash !== "#atlas";
  return location.origin + location.pathname + (qs ? "?" + qs : "") + (keepHash ? location.hash : "");
}

// ---------- more tools ----------

function sendToMap() {
  const era = Number(($("b-to-map-era") || {}).value || 0);
  const q = new URLSearchParams();
  state.data.dials.forEach(function (d) {
    const v = valueAt(d.id, era);
    if (!sameAsOurs(d, v)) q.set(d.yaml, encodeValue(d, v));
  });
  const qs = q.toString();
  location.hash = "atlas" + (qs ? "?" + qs : "");
  if ($("more-tools")) $("more-tools").open = true;
  const map = $("universe-map");
  if (map && map.scrollIntoView) map.scrollIntoView({ block: "start" });
}

// ---------- boot ----------

async function boot() {
  let data;
  try {
    const res = await fetch("data/builder.json?v=" + encodeURIComponent(dataVersion()), { credentials: "same-origin", cache: "no-cache" });
    if (!res.ok) throw new Error("data/builder.json (" + res.status + ")");
    data = await res.json();
  } catch (err) {
    $("b-summary").textContent = "The page could not load its data. " + err.message;
    return;
  }
  state.data = data;
  state.ours = Object.assign({}, OURS);
  state.oursResult = evaluatePath(evaluate, data.eras, { id: "ours", dials: {} }, state.ours);

  // The builder's own address (?alpha=...) wins. An old link (#atlas?alpha=...) seeds one value
  // per dial here and opens the map tools, which read the same hash.
  const fromSearch = decodeState(START_SEARCH);
  const old = decodeOldHash(START_HASH, !fromSearch);
  if (old.expert && $("more-tools")) $("more-tools").open = true;

  renderStart();
  renderEras();
  const presets = $("b-presets");
  const note = document.createElement("p");
  note.id = "b-preset-note";
  note.className = "b-quiet b-preset-note";
  note.setAttribute("role", "status");
  presets.parentElement.after(note);
  renderPresets();
  renderDials();
  renderToolbox();
  update();

  const dialsBox = $("b-dials");
  dialsBox.addEventListener("input", onDialInput);
  dialsBox.addEventListener("change", onDialInput);
  dialsBox.addEventListener("click", onModeClick);
  $("b-reset").addEventListener("click", function () {
    region().dials = {};
    state.preset = null;
    renderDials();
    update();
    const n = $("b-preset-note");
    if (n) n.textContent = "";
  });
  $("b-copy").addEventListener("click", function () {
    const href = shareLink();
    const done = function (ok) { $("b-copy-note").textContent = ok ? "Link copied." : href; };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(href).then(function () { done(true); }).catch(function () { done(false); });
    } else done(false);
  });
  const toMap = $("b-to-map");
  if (toMap) toMap.addEventListener("click", sendToMap);

  // Small hook for tests and the curious: the state and the check, read-only use.
  window.AtlasBuilder = {
    state: state,
    evaluatePath: function (reg) { return evaluatePath(evaluate, state.data.eras, reg, state.ours); },
    applyPreset: function (id) { const p = PRESETS.find(function (x) { return x.id === id; }); if (p) applyPreset(p); },
  };
  document.body.dataset.builderReady = "1";
}

boot();
