// Map of fields: every node and every relation already written in the atlas files.
// Read-only and vanilla: no library, no CDN. Filters never change a stored label.
// Two views of the same data/fullmap.json: "Fields" (one circle per field, one line per pair of
// fields, counted from coverage.field_pairs) and "Every record" (the force map of every node).

const CLASS_ORDER = ["causal", "constraint", "mathematical", "evidential", "thematic", "provenance", "lineage"];
const CLASS_DEFAULT = new Set(["causal"]);
// Short plain names for the stored edge classes. The stored class names are unchanged.
const CLASS_NAME = {
  causal: "Causes", constraint: "Limits", mathematical: "Same maths", evidential: "Tests",
  thematic: "Related", provenance: "Derived from", lineage: "Family tree",
};
// How each class is drawn. Red = causes (the chain's kind of link); ink = limits and shared maths;
// mute = looser relations. Blue is kept for what is selected or found.
const CLASS_LOOK = {
  causal: { c: "red", w: 1.4, dash: [], a: 0.75 },
  constraint: { c: "ink", w: 1.2, dash: [], a: 0.6 },
  mathematical: { c: "ink", w: 1.2, dash: [2, 3], a: 0.6 },
  evidential: { c: "ink", w: 0.7, dash: [], a: 0.4 },
  thematic: { c: "mute", w: 0.7, dash: [], a: 0.16 },
  provenance: { c: "mute", w: 0.8, dash: [4, 3], a: 0.35 },
  lineage: { c: "mute", w: 1, dash: [], a: 0.35 },
};
const KIND_ORDER = ["field", "stage", "atlas-link", "dial", "crosslink", "program", "test", "idea", "card", "dead-end", "meaning"];
const KIND_NAME = {
  field: "Fields", stage: "Chain stages", "atlas-link": "Chain links", dial: "Dials", crosslink: "Claims linking fields",
  program: "Programs", test: "Tests", idea: "Ideas", card: "Experiments", "dead-end": "Dead ends", meaning: "Meanings",
};
// The order of the groups in the record list, and one short line on what each kind is.
const LIST_ORDER = ["crosslink", "program", "test", "idea", "card", "dead-end", "meaning", "stage", "atlas-link", "dial"];
const KIND_HINT = {
  crosslink: "Each says something in one field bears on something in another.",
  program: "Rival theories, and the evidence they rest on.",
  test: "Checks that bear on a claim.",
  idea: "Ideas written down, not yet checked.",
  card: "Runs of the atlas's own toy universe.",
  "dead-end": "Runs and attempts that failed, kept on record.",
  meaning: "Terms of the PRR lens and what they mean.",
  stage: "Steps of the chain.",
  "atlas-link": "Links between steps of the chain.",
  dial: "Settings of nature the chain depends on.",
};
const LIST_FIRST = 8;
const KIND_ONE = {
  field: "Field", stage: "Stage of the chain", "atlas-link": "Link in the chain", dial: "Dial", crosslink: "Claim linking fields",
  program: "Program: a rival theory or a piece of evidence", test: "Test", idea: "Idea", card: "Experiment card", "dead-end": "Dead end", meaning: "Meaning",
};
// Field ids stay as the files write them; these are the names people read.
const FIELD_NAME = {
  chain: "The chain",
  engine: "Atlas engine experiments",
  prr: "PRR (Prismatic Reflective Relativity)",
};
const FIELD_SHORT = { chain: "The chain", engine: "Engine experiments", prr: "PRR" };
const FIELD_ABOUT = {
  chain: "The chain itself: stages, links and dials",
  engine: "The atlas's own toy-universe runs and the dead ends they reached",
  prr: "An optional lens: its terms, and the records that name it",
};
const cap = (f) => (f ? f[0].toUpperCase() + f.slice(1) : f);
const fname = (f) => FIELD_NAME[f] || cap(f);
const fshort = (f) => FIELD_SHORT[f] || cap(f);
const KILLED = new Set(["KILLED", "FAILED", "DEAD-END"]);

const boot = (() => {
  try { return JSON.parse(document.getElementById("boot").textContent || "{}"); } catch (e) { return {}; }
})();
const version = (boot.source_commit || "").slice(0, 12) || String(Date.now());
const DATA_URL = `data/fullmap.json?v=${encodeURIComponent(version)}`;
const INDEX_URL = `data/index.json?v=${encodeURIComponent(version)}`;
const FRONT_URL = `data/front.json?v=${encodeURIComponent(version)}`;

const $ = (id) => document.getElementById(id);
const canvas = $("fm-canvas");
const ctx = canvas && canvas.getContext ? canvas.getContext("2d") : null;

const state = {
  doc: null,
  mode: "fields",
  nodes: [],
  byId: new Map(),
  edges: [],
  adj: new Map(),
  classes: new Set(CLASS_DEFAULT),
  kinds: new Set(),
  fields: new Set(),
  labels: new Set(),
  hideLoose: true,
  cluster: true,
  visNodes: [],
  visEdges: [],
  selected: null,
  matches: new Set(),
  view: { k: 1, tx: 0, ty: 0 },
  alpha: 1,
  running: false,
  anchors: new Map(),
  warmed: false,
  reach: false,
  // fields view
  fnodes: [],
  fById: new Map(),
  fpairs: [],
  pairMap: new Map(),
  fsel: null,
  // plain-English summaries, read lazily from data/index.json and data/front.json
  plain: null,
  plainLoading: null,
  // record list (the default way to show records; the force web is behind "Show as a web")
  web: false,
  pair: null,
  open: new Set(),
  query: "",
};

function esc(value) {
  if (value === null || value === undefined || value === "") return "";
  return String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function cssColor(name, fallback) {
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return v || fallback;
}

let PAL = null;
function pal() {
  if (!PAL) {
    PAL = {
      ink: cssColor("--ink", "#111"), mute: cssColor("--mute", "#5b616b"), rule: cssColor("--rule", "#e3e5e8"),
      red: cssColor("--red", "#e6261f"), blue: cssColor("--blue", "#0a5cff"), grey: cssColor("--grey", "#b9bec6"),
      bg: cssColor("--bg", "#fff"), sans: cssColor("--sans", "system-ui, sans-serif"),
    };
  }
  return PAL;
}
if (window.matchMedia) {
  const mq = window.matchMedia("(prefers-color-scheme: dark)");
  if (mq && mq.addEventListener) mq.addEventListener("change", () => { PAL = null; draw(); });
}

// The filter checkboxes hold these very Set objects, so change them in place, never replace them.
function setTo(set, values) { set.clear(); for (const v of values) set.add(v); }

function labelKey(node) { return node.label || "(none)"; }
function fmt(n) { return Number(n || 0).toLocaleString("en"); }

function hash(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
  return (h >>> 0) / 4294967296;
}

function pageFor(node) {
  if (node.page) return node.page;
  return `${state.doc.github_blob}/${node.path}`;
}

function cut(text, n) {
  const s = String(text || "").replace(/\s+/g, " ").trim();
  if (s.length <= n) return s;
  const head = s.slice(0, n);
  return `${head.slice(0, Math.max(head.lastIndexOf(" "), n - 12))}…`;
}

// ---------- data ----------
async function load() {
  $("fm-status").textContent = "Loading the map…";
  const res = await fetch(DATA_URL, { cache: "no-cache", credentials: "same-origin" });
  if (!res.ok) throw new Error(`data/fullmap.json (${res.status})`);
  const doc = await res.json();
  if (doc.format !== "consequence-atlas-fullmap") throw new Error("data/fullmap.json is not a full map");
  state.doc = doc;
  const fields = [...new Set(doc.nodes.map((n) => n.field))].sort();
  fields.forEach((f, i) => {
    const a = (i / fields.length) * Math.PI * 2 - Math.PI / 2;
    state.anchors.set(f, { x: Math.cos(a) * 520, y: Math.sin(a) * 520 });
  });
  for (const n of doc.nodes) {
    const anchor = state.anchors.get(n.field);
    const r = 40 + hash(n.id) * 260;
    const t = hash(n.id + "#") * Math.PI * 2;
    const node = { ...n, x: anchor.x + Math.cos(t) * r, y: anchor.y + Math.sin(t) * r, vx: 0, vy: 0, fixed: false };
    state.nodes.push(node);
    state.byId.set(n.id, node);
    state.adj.set(n.id, []);
  }
  for (const e of doc.edges) {
    const edge = { ...e, s: state.byId.get(e.source), t: state.byId.get(e.target) };
    if (!edge.s || !edge.t) continue;
    state.edges.push(edge);
    state.adj.get(e.source).push(edge);
    state.adj.get(e.target).push(edge);
  }
  state.kinds = new Set(KIND_ORDER.filter((k) => k !== "meaning"));
  state.fields = new Set(fields);
  state.labels = new Set(state.nodes.map(labelKey));
  buildFields();
}

// One circle per field, one line per pair of fields. The counts are the generator's own
// coverage.field_pairs: nothing is added, a line only sums relations already in the files.
function buildFields() {
  const cov = state.doc.coverage;
  for (const p of cov.field_pairs) state.pairMap.set(p.fields.join("|"), p);
  const list = cov.fields.map((f) => f.field);
  const weight = (a, b) => {
    const p = state.pairMap.get([a, b].sort().join("|"));
    return p ? p.by_class.causal * 20 + p.total : 0;
  };
  // Place strongly linked fields next to each other around the ring, so heavy lines stay short.
  const order = [list.includes("chain") ? "chain" : list[0]];
  const left = new Set(list.filter((f) => f !== order[0]));
  while (left.size) {
    const last = order[order.length - 1];
    let best = null, bw = -1;
    for (const f of [...left].sort()) { const w = weight(last, f); if (w > bw) { best = f; bw = w; } }
    order.push(best); left.delete(best);
  }
  const info = new Map(cov.fields.map((f) => [f.field, f]));
  const R = 300;
  state.fnodes = order.map((f, i) => {
    const a = (i / order.length) * Math.PI * 2 - Math.PI / 2;
    const fi = info.get(f);
    const node = { id: `field:${f}`, kind: "field", field: f, name: f, info: fi, a, x: Math.cos(a) * R, y: Math.sin(a) * R, r: 9 + Math.sqrt(fi.nodes) * 1.25 };
    state.fById.set(f, node);
    return node;
  });
  for (let i = 0; i < order.length; i++) for (let j = i + 1; j < order.length; j++) {
    const [a, b] = [order[i], order[j]].sort();
    const p = state.pairMap.get(`${a}|${b}`) || null;
    state.fpairs.push({ a, b, p, total: p ? p.total : 0, causal: p ? p.by_class.causal : 0 });
  }
}

// Plain-English summaries live in the records themselves; the full map file carries no copy, so the
// panel reads them from the site's other data files the first time something is tapped.
function loadPlain() {
  if (state.plainLoading) return state.plainLoading;
  const get = (url) => fetch(url, { cache: "no-cache", credentials: "same-origin" }).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  state.plainLoading = Promise.all([get(INDEX_URL), get(FRONT_URL)]).then(([index, front]) => {
    const m = new Map();
    const put = (id, summary, title) => {
      if (!id || (!summary && !title)) return;
      const old = m.get(id) || {};
      m.set(id, { summary: old.summary || summary || "", title: old.title || title || "" });
    };
    if (index) {
      for (const x of index.crosslinks || []) put(x.id, x.plain && x.plain.summary, x.display_name);
      for (const x of index.links || []) put(x.id, x.plain && x.plain.summary, x.from_name && x.to_name ? `${x.from_name} → ${x.to_name}` : x.display_name);
      for (const x of index.dials || []) put(x.id, x.plain && x.plain.summary, x.name);
      for (const x of index.cards || []) put(x.id, x.plain && x.plain.summary, x.display_name);
    }
    if (front) {
      for (const [id, x] of Object.entries(front.cards || {})) put(id, x.sum, x.n);
      for (const [id, x] of Object.entries(front.stations || {})) put(id, x.s, x.full);
    }
    state.plain = m;
    if (state.selected) renderPanel(state.selected);
    if (state.mode === "records" && !state.web) renderList();
    return m;
  });
  return state.plainLoading;
}

// ---------- filters ----------
function checkboxRow(container, items, set, onChange, nameFor, swatchFor) {
  const legend = container.querySelector("legend");
  container.innerHTML = "";
  container.appendChild(legend);
  for (const [value, count] of items) {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "checkbox";
    input.checked = set.has(value);
    input.dataset.value = value;
    input.addEventListener("change", () => {
      if (input.checked) set.add(value); else set.delete(value);
      onChange();
    });
    label.appendChild(input);
    if (swatchFor) label.insertAdjacentHTML("beforeend", swatchFor(value));
    const text = document.createElement("span");
    text.innerHTML = `${esc(nameFor ? nameFor(value) : value)} <span class="fm-count">${count}</span>`;
    label.title = value;
    label.appendChild(text);
    container.appendChild(label);
  }
}

function syncFilterBoxes() {
  const boxes = [["fm-class-filters", state.classes], ["fm-kind-filters", state.kinds], ["fm-field-filters", state.fields], ["fm-label-filters", state.labels]];
  for (const [id, set] of boxes) $(id).querySelectorAll("input[data-value]").forEach((i) => { i.checked = set.has(i.dataset.value); });
}

function countBy(list, key) {
  const m = new Map();
  for (const x of list) { const k = key(x); m.set(k, (m.get(k) || 0) + 1); }
  return m;
}

function swatchHtml(cls) {
  const L = CLASS_LOOK[cls];
  const dash = L.dash.length ? (L.dash[0] < 3 ? " dot" : " dash") : "";
  const thin = L.w < 1 ? " thin" : "";
  return `<i class="sw${dash}${thin}" style="color:${pal()[L.c]};opacity:${Math.max(0.45, L.a)}"></i>`;
}

function renderFilters() {
  const c = state.doc.counts;
  checkboxRow($("fm-class-filters"), CLASS_ORDER.map((k) => [k, c.edges_by_class[k] || 0]), state.classes, refresh, (k) => CLASS_NAME[k], swatchHtml);
  const kinds = countBy(state.nodes, (n) => n.kind);
  checkboxRow($("fm-kind-filters"), KIND_ORDER.filter((k) => kinds.has(k)).map((k) => [k, kinds.get(k)]), state.kinds, refresh, (k) => KIND_NAME[k]);
  const fields = countBy(state.nodes, (n) => n.field);
  checkboxRow($("fm-field-filters"), [...fields.keys()].sort().map((f) => [f, fields.get(f)]), state.fields, () => { state.reach = false; state.pair = null; state.open.clear(); refresh(); }, fname);
  const labels = countBy(state.nodes, labelKey);
  const words = (l) => (window.AtlasMarks && l !== "(none)" ? `${window.AtlasMarks.words(l)}` : l);
  checkboxRow($("fm-label-filters"), [...labels.keys()].sort().map((l) => [l, labels.get(l)]), state.labels, refresh, words);
}

function computeVisible() {
  const pass = (n) => state.kinds.has(n.kind) && state.fields.has(n.field) && state.labels.has(labelKey(n));
  const candidates = new Set(state.nodes.filter(pass));
  if (state.reach) {
    // Opened from one field or one pair: also show what those records link to in other fields,
    // one step out, so a link that leaves the field is not cut off at the edge of the filter.
    const core = new Set(candidates);
    const ok = (n) => state.kinds.has(n.kind) && state.labels.has(labelKey(n));
    for (const e of state.edges) {
      if (!state.classes.has(e.class)) continue;
      if (core.has(e.s) && ok(e.t)) candidates.add(e.t);
      if (core.has(e.t) && ok(e.s)) candidates.add(e.s);
    }
  }
  // What you tapped or searched for stays on the map even when a filter would hide it.
  if (state.selected && state.byId.has(state.selected.id)) candidates.add(state.selected);
  for (const id of state.matches) if (state.byId.has(id)) candidates.add(state.byId.get(id));
  const edges = state.edges.filter((e) => state.classes.has(e.class) && candidates.has(e.s) && candidates.has(e.t));
  let nodes = [...candidates];
  if (state.hideLoose) {
    const touched = new Set();
    for (const e of edges) { touched.add(e.s); touched.add(e.t); }
    nodes = nodes.filter((n) => touched.has(n) || n === state.selected || state.matches.has(n.id));
  }
  state.visNodes = nodes;
  state.visEdges = edges;
  status();
}

function status() {
  if (!state.doc) return;
  if (state.mode === "fields") {
    const linked = state.fpairs.filter((p) => p.total > 0).length;
    $("fm-status").textContent = `${state.fnodes.length} fields · ${state.fpairs.length} pairs of fields: ${linked} linked by at least one written relation, ${state.fpairs.length - linked} not yet.`;
    return;
  }
  if (!state.web) { $("fm-status").textContent = ""; return; }
  const cls = CLASS_ORDER.filter((k) => state.classes.has(k)).map((k) => CLASS_NAME[k].toLowerCase()).join(", ") || "none";
  const allFields = new Set(state.nodes.map((n) => n.field)).size;
  const where = state.fields.size < allFields ? ` in ${[...state.fields].sort().map(fname).join(" and ")}${state.reach ? " and what they link to" : ""}` : "";
  $("fm-status").textContent =
    `Showing ${fmt(state.visNodes.length)} of ${fmt(state.nodes.length)} records${where}, and ${fmt(state.visEdges.length)} lines (${cls}). Change this under Filters.`;
}

function refresh() {
  if (state.mode !== "records") { setMode("records"); return; }
  computeVisible();
  renderLegend();
  renderList();
  state.alpha = Math.max(state.alpha, 0.6);
  start();
}

// ---------- layout (every record) ----------
function step() {
  const nodes = state.visNodes;
  const alpha = state.alpha;
  const cell = 70;
  const grid = new Map();
  for (const n of nodes) {
    const key = `${Math.floor(n.x / cell)},${Math.floor(n.y / cell)}`;
    let bucket = grid.get(key);
    if (!bucket) { bucket = []; grid.set(key, bucket); }
    bucket.push(n);
  }
  // short-range repulsion through the grid
  for (const n of nodes) {
    const gx = Math.floor(n.x / cell), gy = Math.floor(n.y / cell);
    for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) {
      const bucket = grid.get(`${gx + dx},${gy + dy}`);
      if (!bucket) continue;
      for (const m of bucket) {
        if (m === n) continue;
        let x = n.x - m.x, y = n.y - m.y;
        let d2 = x * x + y * y;
        if (d2 > cell * cell) continue;
        if (d2 < 0.01) { x = hash(n.id) - 0.5; y = hash(m.id) - 0.5; d2 = 0.25; }
        const f = (900 / d2) * alpha;
        n.vx += x * f * 0.05; n.vy += y * f * 0.05;
      }
    }
  }
  // springs
  for (const e of state.visEdges) {
    const x = e.t.x - e.s.x, y = e.t.y - e.s.y;
    const d = Math.sqrt(x * x + y * y) || 1;
    const rest = e.s.kind === "field" || e.t.kind === "field" ? 120 : 45;
    const f = ((d - rest) / d) * 0.04 * alpha;
    e.s.vx += x * f; e.s.vy += y * f;
    e.t.vx -= x * f; e.t.vy -= y * f;
  }
  // field anchors or a weak pull to the centre
  for (const n of nodes) {
    const a = state.cluster ? state.anchors.get(n.field) : { x: 0, y: 0 };
    const pull = state.cluster ? 0.012 : 0.004;
    n.vx += (a.x - n.x) * pull * alpha;
    n.vy += (a.y - n.y) * pull * alpha;
  }
  for (const n of nodes) {
    if (n.fixed) { n.vx = n.vy = 0; continue; }
    n.vx *= 0.6; n.vy *= 0.6;
    n.x += Math.max(-30, Math.min(30, n.vx));
    n.y += Math.max(-30, Math.min(30, n.vy));
  }
  state.alpha *= 0.985;
}

function start() {
  if (state.running || state.mode !== "records" || !state.web) return;
  state.running = true;
  const tick = () => {
    if (state.mode !== "records" || !state.web) { state.running = false; return; }
    if (state.alpha > 0.02) { step(); step(); }
    draw();
    if (state.alpha > 0.02) requestAnimationFrame(tick);
    else state.running = false;
  };
  requestAnimationFrame(tick);
}

// ---------- drawing ----------
function size() {
  const rect = canvas.getBoundingClientRect();
  return { w: rect.width || 800, h: rect.height || 560 };
}

function resize() {
  const { w, h } = size();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(1, Math.round(w * dpr));
  canvas.height = Math.max(1, Math.round(h * dpr));
  draw();
}

function radius(n) {
  if (n.kind === "field") return 14;
  if (n.kind === "stage") return 7;
  return 2.5 + Math.min(6, Math.sqrt(n.degree || 0));
}

function toScreen(x, y) {
  const v = state.view;
  return [(x * v.k + v.tx), (y * v.k + v.ty)];
}

function toWorld(sx, sy) {
  const v = state.view;
  return [(sx - v.tx) / v.k, (sy - v.ty) / v.k];
}

function draw() {
  if (!state.doc || !ctx) return;
  if (state.mode === "records" && !state.web) return;
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.width / dpr, h = canvas.height / dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  if (state.mode === "fields") drawFields(w, h); else drawRecords(w, h);
  ctx.globalAlpha = 1;
  ctx.setLineDash([]);
}

function pairWidth(p) { return 1.6 + Math.sqrt(p.causal) * 1.15; }
function greyWidth(p) { return Math.min(5, 0.8 + Math.sqrt(p.total) * 0.25); }

function drawFields(w) {
  const P = pal();
  const small = w < 600; // phones: smaller names, no record counts
  const sel = state.fsel;
  const touches = (p) => !sel || (sel.pair ? sel.pair === p : (p.a === sel.field || p.b === sel.field));
  const k = state.view.k;
  // three passes: gaps (dashed grey), other relations (thin mute), causes (red) on top
  for (const pass of ["gap", "other", "cause"]) {
    for (const p of state.fpairs) {
      const A = state.fById.get(p.a), B = state.fById.get(p.b);
      const [x1, y1] = toScreen(A.x, A.y), [x2, y2] = toScreen(B.x, B.y);
      const on = touches(p);
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2);
      if (pass === "gap" && p.total === 0) {
        ctx.setLineDash([6, 5]); ctx.strokeStyle = P.grey; ctx.lineWidth = on && sel ? 2.4 : 1.6;
        ctx.globalAlpha = sel && !on ? 0.25 : 1; ctx.stroke();
      } else if (pass === "other" && p.total > 0) {
        ctx.setLineDash([]); ctx.strokeStyle = P.mute; ctx.lineWidth = greyWidth(p);
        ctx.globalAlpha = sel ? (on ? 0.6 : 0.06) : 0.22; ctx.stroke();
      } else if (pass === "cause" && p.causal > 0) {
        ctx.setLineDash([]); ctx.strokeStyle = P.red; ctx.lineWidth = pairWidth(p);
        ctx.globalAlpha = sel ? (on ? 1 : 0.15) : 0.9; ctx.stroke();
      }
      if (pass === "cause" && sel && sel.pair === p) {
        ctx.setLineDash([]); ctx.globalAlpha = 1; ctx.strokeStyle = P.blue; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
      }
    }
  }
  ctx.setLineDash([]);
  const near = new Set();
  if (sel && sel.field) for (const p of state.fpairs) if (p.total > 0 && (p.a === sel.field || p.b === sel.field)) { near.add(p.a); near.add(p.b); }
  if (sel && sel.pair) { near.add(sel.pair.a); near.add(sel.pair.b); }
  for (const n of state.fnodes) {
    const [x, y] = toScreen(n.x, n.y);
    const r = Math.max(5, n.r * Math.min(1.6, Math.max(0.55, k)));
    const isSel = sel && (sel.field === n.field || (sel.pair && (sel.pair.a === n.field || sel.pair.b === n.field)));
    ctx.globalAlpha = sel && !isSel && !near.has(n.field) ? 0.35 : 1;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fillStyle = n.field === "chain" ? P.red : P.ink; ctx.fill();
    if (isSel) { ctx.lineWidth = 4; ctx.strokeStyle = P.blue; ctx.beginPath(); ctx.arc(x, y, r + 4, 0, Math.PI * 2); ctx.stroke(); }
    // label outside the ring
    const cos = Math.cos(n.a), sin = Math.sin(n.a);
    const lx = x + cos * (r + 10), ly = y + sin * (r + 10);
    ctx.textAlign = Math.abs(cos) < 0.3 ? "center" : (cos > 0 ? "left" : "right");
    ctx.textBaseline = Math.abs(sin) < 0.3 ? "middle" : (sin > 0 ? "top" : "bottom");
    ctx.fillStyle = P.ink;
    ctx.font = `800 ${small ? 12 : 15}px ${P.sans}`;
    const dy = ctx.textBaseline === "bottom" && !small ? -14 : 0;
    ctx.fillText(fshort(n.field), lx, ly + dy);
    if (small) continue;
    ctx.fillStyle = P.mute;
    ctx.font = `12px ${P.sans}`;
    ctx.fillText(`${fmt(n.info.nodes)} records`, lx, ly + dy + (ctx.textBaseline === "middle" ? 16 : 17));
  }
  ctx.textAlign = "start"; ctx.textBaseline = "alphabetic";
}

function drawRecords(w, h) {
  const P = pal();
  const sel = state.selected;
  const near = new Set();
  if (sel) { near.add(sel); for (const e of state.adj.get(sel.id) || []) { near.add(e.s); near.add(e.t); } }
  // looser relations first so causes sit on top
  const order = ["thematic", "provenance", "lineage", "evidential", "mathematical", "constraint", "causal"];
  for (const cls of order) {
    const L = CLASS_LOOK[cls];
    for (const e of state.visEdges) {
      if (e.class !== cls) continue;
      const lit = sel && (e.s === sel || e.t === sel);
      const [x1, y1] = toScreen(e.s.x, e.s.y);
      const [x2, y2] = toScreen(e.t.x, e.t.y);
      ctx.strokeStyle = P[L.c];
      ctx.globalAlpha = sel ? (lit ? 0.95 : 0.05) : L.a;
      ctx.lineWidth = lit ? L.w + 0.8 : L.w;
      ctx.setLineDash(L.dash);
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
      if (cls === "constraint" && state.view.k > 0.5) {
        // A limit ends in a bar, not an arrow: it blocks outcomes, it does not produce one.
        const a = Math.atan2(y2 - y1, x2 - x1);
        const r = radius(e.t) * Math.min(2, state.view.k) + 2;
        const hx = x2 - Math.cos(a) * r, hy = y2 - Math.sin(a) * r;
        ctx.setLineDash([]);
        ctx.beginPath();
        ctx.moveTo(hx - Math.sin(a) * 5, hy + Math.cos(a) * 5);
        ctx.lineTo(hx + Math.sin(a) * 5, hy - Math.cos(a) * 5);
        ctx.lineWidth = 2; ctx.stroke();
      }
      if ((cls === "causal" || cls === "evidential") && state.view.k > 0.5) {
        const a = Math.atan2(y2 - y1, x2 - x1);
        const r = radius(e.t) * Math.min(2, state.view.k) + 2;
        const hx = x2 - Math.cos(a) * r, hy = y2 - Math.sin(a) * r;
        ctx.beginPath();
        ctx.moveTo(hx, hy);
        ctx.lineTo(hx - Math.cos(a - 0.4) * 6, hy - Math.sin(a - 0.4) * 6);
        ctx.lineTo(hx - Math.cos(a + 0.4) * 6, hy - Math.sin(a + 0.4) * 6);
        ctx.closePath(); ctx.fillStyle = P[L.c]; ctx.fill();
      }
    }
  }
  ctx.setLineDash([]);
  const labels = [];
  for (const n of state.visNodes) {
    const [x, y] = toScreen(n.x, n.y);
    if (x < -40 || y < -40 || x > w + 40 || y > h + 40) continue;
    const r = radius(n) * Math.min(2, Math.max(0.6, state.view.k));
    const killed = KILLED.has(n.verdict) || KILLED.has(n.label) || n.status === "killed";
    const color = n.kind === "field" ? P.ink : (n.kind === "stage" || n.kind === "atlas-link") ? P.red : n.kind === "dial" ? P.blue : P.mute;
    ctx.globalAlpha = sel && !near.has(n) ? 0.15 : (n.kind === "field" || n.kind === "stage" ? 1 : 0.85);
    ctx.beginPath();
    if (n.kind === "dial" || n.kind === "atlas-link") {
      ctx.moveTo(x, y - r); ctx.lineTo(x + r, y); ctx.lineTo(x, y + r); ctx.lineTo(x - r, y); ctx.closePath();
    } else if (n.kind === "test" || n.kind === "program" || n.kind === "idea") {
      ctx.rect(x - r, y - r, r * 2, r * 2);
    } else {
      ctx.arc(x, y, r, 0, Math.PI * 2);
    }
    if (killed) { ctx.fillStyle = P.bg; ctx.fill(); ctx.lineWidth = 1.4; ctx.strokeStyle = P.ink; ctx.stroke(); }
    else { ctx.fillStyle = color; ctx.fill(); }
    if (n === sel || state.matches.has(n.id)) {
      ctx.globalAlpha = 1; ctx.lineWidth = 3; ctx.strokeStyle = P.blue;
      ctx.beginPath(); ctx.arc(x, y, r + 4, 0, Math.PI * 2); ctx.stroke();
    }
    if (n.kind === "field" || (n.kind === "stage" && state.view.k > 1.1) || n === sel || (state.view.k > 1.6 && near.has(n))) {
      labels.push([n, x, y, r]);
    }
  }
  ctx.globalAlpha = 1;
  for (const [n, x, y, r] of labels) {
    const text = n.kind === "field" ? fshort(n.field) : cut(titleFor(n), 40);
    ctx.font = n.kind === "field" ? `800 15px ${P.sans}` : `600 12px ${P.sans}`;
    ctx.lineWidth = 4; ctx.strokeStyle = P.bg; ctx.strokeText(text, x + r + 4, y + 4);
    ctx.fillStyle = n === sel ? P.blue : P.ink;
    ctx.fillText(text, x + r + 4, y + 4);
  }
}

function fit() {
  const { w, h } = size();
  if (state.mode === "fields") {
    // the ring is 600 units across; labels are drawn in screen pixels outside it
    const ring = 300 * 2 + 2 * 50;
    const margin = w < 600 ? 70 : 130;
    const k = Math.max(0.2, Math.min((w - 2 * margin) / ring, (h - 2 * 40) / ring, 1.6));
    state.view.k = k; state.view.tx = w / 2; state.view.ty = h / 2;
    draw();
    return;
  }
  const nodes = state.visNodes.length ? state.visNodes : state.nodes;
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const n of nodes) { minX = Math.min(minX, n.x); maxX = Math.max(maxX, n.x); minY = Math.min(minY, n.y); maxY = Math.max(maxY, n.y); }
  const k = Math.min(w / (maxX - minX + 120), h / (maxY - minY + 80), 3);
  state.view.k = k;
  state.view.tx = w / 2 - ((minX + maxX) / 2) * k;
  state.view.ty = h / 2 - ((minY + maxY) / 2) * k;
  draw();
}

function centerOn(n) {
  const { w, h } = size();
  state.view.k = Math.max(state.view.k, 1.4);
  state.view.tx = w / 2 - n.x * state.view.k;
  state.view.ty = h / 2 - n.y * state.view.k;
}

// ---------- modes ----------
// Show or hide the parts of the page that belong to each way of looking.
function layout() {
  const rec = state.mode === "records";
  const list = rec && !state.web;
  $("fullmap").hidden = list;
  $("fm-list").hidden = !list;
  $("fm-rhead").hidden = !rec;
  $("fm-more").hidden = !rec;
  $("fm-search-wrap").hidden = rec;
  $("fm-fit").hidden = list;
  $("fm-legend").hidden = list;
  document.querySelectorAll(".fm-webonly").forEach((el) => { el.hidden = !state.web; });
  const web = $("fm-web");
  web.textContent = state.web ? "Show as a list" : "Show as a web";
  web.setAttribute("aria-pressed", String(state.web));
}

function setMode(mode) {
  if (state.mode === mode && (mode === "fields" || state.warmed || !state.web)) { layout(); if (mode === "records" && !state.web) renderList(); else draw(); return; }
  state.mode = mode;
  $("fm-mode-fields").setAttribute("aria-pressed", String(mode === "fields"));
  $("fm-mode-records").setAttribute("aria-pressed", String(mode === "records"));
  layout();
  renderLegend();
  if (mode === "records") {
    computeVisible();
    if (state.web) showWeb();
    else renderList();
    if (!state.selected) renderPanel(null);
  } else {
    state.selected = null;
    state.matches = new Set();
    status();
    resize();
    fit();
    renderFieldPanel();
  }
}

// The force web: kept for people who want it, drawn only when asked for.
function showWeb() {
  computeVisible();
  if (!state.warmed) { for (let i = 0; i < 120; i++) step(); state.warmed = true; }
  resize();
  fit();
  state.alpha = Math.max(state.alpha, 0.3);
  start();
}

function setWeb(on) {
  state.web = on;
  layout();
  renderLegend();
  status();
  if (state.mode !== "records") return;
  if (on) { applyQueryToWeb(); showWeb(); if (state.selected) { centerOn(state.selected); draw(); } }
  else { state.matches = new Set(); renderList(); }
  if (!state.selected) renderPanel(null);
}

function showRecordsFor(fields) {
  setTo(state.fields, fields);
  state.reach = true;
  state.pair = fields.length === 2 ? [...fields] : null;
  state.open.clear();
  state.query = "";
  $("fm-lsearch").value = "";
  state.selected = null;
  state.matches = new Set();
  state.alpha = 1;
  if (fields.length <= 2) {
    // a small default for one field or one pair: every typed link, but not the loose "related" lines
    setTo(state.classes, ["causal", "constraint", "mathematical", "evidential"]);
  }
  syncFilterBoxes();
  if (state.mode === "records") { layout(); computeVisible(); if (state.web) showWeb(); else renderList(); }
  else setMode("records");
  if (state.web) { for (let i = 0; i < 60; i++) step(); fit(); start(); }
  renderPanel(null);
  const head = $("fm-rhead");
  if (head.scrollIntoView) head.scrollIntoView({ block: "start" });
}

// ---------- the record list ----------
function summaryFor(n) {
  const p = state.plain && state.plain.get(n.id);
  return p && p.summary ? p.summary : "";
}

// The name a row shows. A claim linking fields has no title of its own, so it reads its plain summary.
function rowTitle(n) {
  if (n.kind === "crosslink") return cut(summaryFor(n) || n.name || n.id, 150);
  return cut(titleFor(n), 150);
}

function fieldsOf(n) {
  if (n.kind === "crosslink" && n.fields) return n.fields[0] === n.fields[1] ? fname(n.fields[0]) : n.fields.map(fname).join(" → ");
  return fname(n.field);
}

function inList(n) {
  if (n.kind === "field") return false;
  if (!state.kinds.has(n.kind) || !state.labels.has(labelKey(n))) return false;
  if (state.fields.has(n.field)) return true;
  return !!(n.fields && n.fields.some((f) => state.fields.has(f)));
}

// For a pair of fields: the records that join the two (claims linking them, and records with a
// written relation that crosses from one to the other).
function linkingIds(a, b) {
  const ids = new Set();
  for (const n of state.nodes) {
    if (n.kind === "crosslink" && n.fields && n.fields[0] !== n.fields[1] && n.fields.includes(a) && n.fields.includes(b)) ids.add(n.id);
  }
  for (const e of state.edges) {
    if (e.s.kind === "field" || e.t.kind === "field") continue;
    const fs = e.s.field, ft = e.t.field;
    if ((fs === a && ft === b) || (fs === b && ft === a)) { ids.add(e.s.id); ids.add(e.t.id); }
  }
  return ids;
}

function matchesQuery(n, q) {
  if (!q) return true;
  const hay = [n.id, n.name, titleFor(n), summaryFor(n), KIND_NAME[n.kind], fieldsOf(n),
    n.label && window.AtlasMarks ? window.AtlasMarks.words(n.label) : n.label].join(" ").toLowerCase();
  return q.split(/\s+/).every((w) => hay.includes(w));
}

function rowOrder(x, y) {
  const cross = (n) => (n.kind === "crosslink" && n.fields && n.fields[0] !== n.fields[1] ? 0 : 1);
  return cross(x) - cross(y) || (y.degree || 0) - (x.degree || 0) || rowTitle(x).localeCompare(rowTitle(y));
}

function rowHtml(n, withKind) {
  const mark = n.label && window.AtlasMarks ? window.AtlasMarks.html(n.label, { code: false }) : (n.label ? `<span class="fm-lab">${esc(n.label)}</span>` : "");
  const sel = state.selected === n ? ' aria-current="true"' : "";
  return `<li><button type="button" class="fm-rec" data-id="${esc(n.id)}"${sel}>
    <span class="fm-rec-t">${esc(rowTitle(n))}</span>
    <span class="fm-rec-m">${withKind ? `<span class="fm-rec-k">${esc(KIND_ONE[n.kind] || n.kind)}</span>` : ""}${mark}<span class="fm-rec-f">${esc(fieldsOf(n))}</span></span>
  </button></li>`;
}

function groupHtml(key, title, hint, list, withKind) {
  const open = state.open.has(key) || state.query;
  const shown = open ? list : list.slice(0, LIST_FIRST);
  return `<section class="fm-group${key === "link" ? " fm-group-link" : ""}">
    <h3>${esc(title)} <span class="fm-n">${fmt(list.length)}</span></h3>
    ${hint ? `<p class="fm-hint">${esc(hint)}</p>` : ""}
    <ul class="fm-rows">${shown.map((n) => rowHtml(n, withKind)).join("")}</ul>
    ${list.length > shown.length ? `<button type="button" class="fm-more-btn" data-open="${esc(key)}">Show all ${fmt(list.length)}</button>` : ""}
  </section>`;
}

function scopeName() {
  const all = new Set(state.nodes.map((n) => n.field));
  if (state.pair) return `${fname(state.pair[0])} and ${fname(state.pair[1])}`;
  if (state.fields.size >= all.size) return "Every record";
  if (state.fields.size === 0) return "No field chosen";
  return [...state.fields].sort().map(fname).join(", ");
}

function renderList() {
  if (!state.doc || state.mode !== "records" || state.web) return;
  const box = $("fm-list");
  const q = state.query.trim().toLowerCase();
  const all = state.nodes.filter(inList);
  const items = all.filter((n) => matchesQuery(n, q));
  const link = state.pair ? linkingIds(state.pair[0], state.pair[1]) : null;
  const linking = link ? items.filter((n) => link.has(n.id)).sort(rowOrder) : [];
  const rest = link ? items.filter((n) => !link.has(n.id)) : items;
  const byKind = new Map();
  for (const n of rest) { if (!byKind.has(n.kind)) byKind.set(n.kind, []); byKind.get(n.kind).push(n); }
  $("fm-rtitle").textContent = scopeName();
  const linkAll = link ? all.filter((n) => link.has(n.id)).length : 0;
  let sub = state.pair
    ? `${fmt(linkAll)} record${linkAll === 1 ? " joins" : "s join"} the two fields. ${fmt(all.length - linkAll)} more sit in one of them.`
    : `${fmt(all.length)} records, grouped by kind.`;
  if (q) sub += ` ${fmt(items.length)} match your search.`;
  $("fm-rsub").textContent = `${sub} Tap one to read it.`;
  let html = "";
  if (state.pair) {
    html += linking.length
      ? groupHtml("link", `Records that join ${fshort(state.pair[0])} and ${fshort(state.pair[1])}`, "Shown first. Each one is written in a file and crosses from one field to the other.", linking, true)
      : `<section class="fm-group fm-group-link"><h3>Records that join ${esc(fshort(state.pair[0]))} and ${esc(fshort(state.pair[1]))} <span class="fm-n">0</span></h3><p class="fm-hint">${q ? "None match your search." : "None yet. This pair is a gap."}</p></section>`;
    if (rest.length) html += `<h3 class="fm-rest">The rest of the two fields</h3>`;
  }
  for (const k of LIST_ORDER) {
    const list = byKind.get(k);
    if (list && list.length) html += groupHtml(k, KIND_NAME[k], KIND_HINT[k], list.sort(rowOrder), false);
  }
  if (!items.length && !state.pair) html += `<p class="note">${q ? "Nothing matches your search." : "Nothing to show. Open Filters to choose more."}</p>`;
  box.innerHTML = html;
  box.querySelectorAll("button.fm-rec").forEach((b) => b.addEventListener("click", () => select(state.byId.get(b.dataset.id), false)));
  box.querySelectorAll("button[data-open]").forEach((b) => b.addEventListener("click", () => { state.open.add(b.dataset.open); renderList(); }));
}

function markRow() {
  $("fm-list").querySelectorAll("button.fm-rec").forEach((b) => {
    if (state.selected && b.dataset.id === state.selected.id) b.setAttribute("aria-current", "true");
    else b.removeAttribute("aria-current");
  });
}

// The list search also lights up the matching records when the web is shown.
function applyQueryToWeb() {
  const q = state.query.trim().toLowerCase();
  state.matches = q ? new Set(state.nodes.filter((n) => inList(n) && matchesQuery(n, q)).slice(0, 60).map((n) => n.id)) : new Set();
  computeVisible();
}

function bindList() {
  const input = $("fm-lsearch");
  input.addEventListener("focus", () => loadPlain());
  input.addEventListener("input", () => {
    state.query = input.value;
    if (state.web) { applyQueryToWeb(); draw(); } else renderList();
  });
  input.addEventListener("keydown", (ev) => { if (ev.key === "Escape") { input.value = ""; input.dispatchEvent(new Event("input")); } });
  $("fm-web").addEventListener("click", () => setWeb(!state.web));
  $("fm-back").addEventListener("click", () => {
    setMode("fields");
    const top = $("fm-toolbar");
    if (top.scrollIntoView) top.scrollIntoView({ block: "start" });
  });
}

// ---------- panels ----------
function titleFor(n) {
  const p = state.plain && state.plain.get(n.id);
  if (n.kind === "field") return fname(n.field);
  if (n.kind === "crosslink" && n.fields) return n.fields.map(fname).join(" → ");
  if (p && p.title) return p.title;
  const name = String(n.name || "");
  if (!name || name.startsWith("{")) return n.id;
  return cut(name, 110);
}

function pairOf(a, b) { const [x, y] = [a, b].sort(); return state.fpairs.find((p) => p.a === x && p.b === y); }

function renderFieldPanel() {
  const panel = $("fm-panel");
  const sel = state.fsel;
  if (!sel) {
    panel.innerHTML = `<p class="note">Tap a circle to see how one field connects, or a line to see what joins two fields. Drag to move the map, scroll to zoom.</p>
      <p class="note">Want every record instead? Choose <b>Every record</b> above, or search for one by name.</p>`;
    return;
  }
  if (sel.pair) {
    const p = sel.pair, q = p.p;
    const bc = q ? q.by_class : {};
    const nums = CLASS_ORDER.filter((c) => bc[c]).map((c) => `<div class="${c === "causal" ? "red" : ""}"><b>${fmt(bc[c])}</b><span>${esc(CLASS_NAME[c])}</span></div>`).join("");
    panel.innerHTML = `
      <p class="kicker">Two fields</p>
      <h3>${esc(fname(p.a))} and ${esc(fname(p.b))}</h3>
      ${p.total === 0
        ? `<p class="say">No atlas file links these two fields yet. This is a gap in the map: a place where a claim could be written and checked.</p><span class="tag unmapped">not mapped yet</span>`
        : `<p class="say">${fmt(p.total)} relation${p.total === 1 ? " is" : "s are"} written between them${p.causal ? `; ${fmt(p.causal)} say something in one brings about something in the other` : ", none of them a cause"}.${q.crosslinks ? ` ${fmt(q.crosslinks)} of them ${q.crosslinks === 1 ? "is a claim" : "are claims"} linking the two fields.` : ""}</p>
           <div class="nums">${nums}</div>
           <button type="button" class="act" data-show="${esc(p.a)}|${esc(p.b)}">Show these records</button>`}
      <p class="note" style="margin-top:1rem"><button type="button" class="t" data-field="${esc(p.a)}">About ${esc(fname(p.a))}</button> · <button type="button" class="t" data-field="${esc(p.b)}">About ${esc(fname(p.b))}</button></p>`;
  } else {
    const f = state.fById.get(sel.field);
    const fi = f.info;
    const mine = state.fpairs.filter((p) => p.a === sel.field || p.b === sel.field);
    const linked = mine.filter((p) => p.total > 0).sort((x, y) => y.causal - x.causal || y.total - x.total);
    const empty = mine.filter((p) => p.total === 0);
    const other = (p) => (p.a === sel.field ? p.b : p.a);
    panel.innerHTML = `
      <p class="kicker">${esc(FIELD_ABOUT[sel.field] || "Field")}</p>
      <h3>${esc(fname(sel.field))}</h3>
      <div class="nums">
        <div><b>${fmt(fi.nodes)}</b><span>records</span></div>
        <div><b>${fmt(fi.cross_field_relations)}</b><span>relations with other fields</span></div>
        <div class="red"><b>${fmt(fi.causal_edges)}</b><span>cause lines</span></div>
      </div>
      <h4>Linked to</h4>
      <ul class="fm-pairs">${linked.map((p) => `<li><button type="button" class="t" data-pair="${esc(p.a)}|${esc(p.b)}">${esc(fname(other(p)))}</button> ${p.causal ? `<b>${fmt(p.causal)} cause${p.causal === 1 ? "" : "s"}</b> · ` : ""}${fmt(p.total)} relation${p.total === 1 ? "" : "s"}</li>`).join("") || "<li>Nothing yet.</li>"}</ul>
      ${empty.length ? `<h4>Nothing yet with</h4><div class="fm-tags">${empty.map((p) => `<button type="button" class="tag unmapped" data-pair="${esc(p.a)}|${esc(p.b)}">${esc(fname(other(p)))}</button>`).join("")}</div>` : ""}
      <button type="button" class="act" data-show="${esc(sel.field)}">Show its records</button>`;
  }
  panel.querySelectorAll("[data-pair]").forEach((b) => b.addEventListener("click", () => {
    const [a, c] = b.dataset.pair.split("|"); state.fsel = { pair: pairOf(a, c) }; renderFieldPanel(); draw();
  }));
  panel.querySelectorAll("[data-field]").forEach((b) => b.addEventListener("click", () => { state.fsel = { field: b.dataset.field }; renderFieldPanel(); draw(); }));
  panel.querySelectorAll("[data-show]").forEach((b) => b.addEventListener("click", () => showRecordsFor(b.dataset.show.split("|"))));
}

function select(n, center) {
  if (n && state.mode !== "records") setMode("records");
  state.selected = n;
  if (state.web) {
    if (n && !state.visNodes.includes(n)) computeVisible();
    if (n && center) centerOn(n);
  }
  renderPanel(n);
  markRow();
  if (n) history.replaceState(null, "", `#${encodeURIComponent(n.id)}`);
  draw();
  // On a phone the panel sits under the list: bring it into view.
  const panel = $("fm-panel");
  if (n && !state.web && window.innerWidth <= 900 && panel.scrollIntoView) panel.scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderPanel(n) {
  const panel = $("fm-panel");
  if (!n) {
    panel.innerHTML = state.web
      ? `<p class="note">Tap a record to read what it says and what it connects to. Drag to move the map, drag a record to move it, scroll to zoom. Nothing here changes a label.</p>`
      : `<p class="note">Tap a record in the list to read what it says, what it links to, and to open its card.</p>`;
    return;
  }
  if (!state.plain) loadPlain();
  const p = state.plain ? state.plain.get(n.id) : null;
  const summary = p && p.summary ? p.summary : "";
  const edges = state.adj.get(n.id) || [];
  const groups = CLASS_ORDER.map((cls) => [cls, edges.filter((e) => e.class === cls)]).filter(([, l]) => l.length);
  const rows = [
    ["id", n.id], ["kind", n.kind], ["field", fname(n.field) + (n.field_source === "kind-default" ? " (default for this kind)" : "")],
    ["name", n.name], ["label", n.label], ["verdict", n.verdict], ["status", n.status],
    ["fields (a → b)", n.fields ? n.fields.join(" → ") : null], ["claim", n.claim ? `${n.claim} (${n.claim_class}, ${n.claim_class_basis})` : null],
    ["support", n.support], ["rival set", n.rival_set], ["A side", n.a_pattern], ["B side", n.b_pattern],
    ["condition", n.condition], ["definition", n.definition], ["source file", n.path], ["lines", String(edges.length)],
  ].filter(([, v]) => v !== null && v !== undefined && v !== "");
  const openLabel = n.page ? "Open its card" : "Open the source file";
  const mark = n.label && window.AtlasMarks ? window.AtlasMarks.html(n.label) : (n.label ? `<code>${esc(n.label)}</code>` : "");
  const kicker = `${KIND_ONE[n.kind] || n.kind}${n.kind === "crosslink" || n.field === "chain" || n.kind === "field" ? "" : ` · ${fname(n.field)}`}`;
  const lead = summary
    ? `<p class="say">${esc(summary)}</p>`
    : (state.plain ? (n.kind === "crosslink" || n.kind === "program" ? `<p class="say">${esc(cut(n.name, 240))}</p>` : "") : `<p class="note">Loading its plain-English summary…</p>`);
  panel.innerHTML = `
    <p class="kicker">${esc(kicker)}</p>
    <h3>${esc(titleFor(n))}</h3>
    ${lead}
    ${mark ? `<p style="margin:.7rem 0 0">${mark}</p>` : ""}
    ${n.kind === "field" ? `<button type="button" class="act" data-fieldview="${esc(n.field)}">How ${esc(fname(n.field))} links to other fields</button>` : `<a class="open" href="${esc(pageFor(n))}" ${n.page ? "" : 'target="_blank" rel="noopener"'}>${openLabel} →</a>`}
    ${n.degree === 0 ? `<p class="note">No relation in any file touches this record. It is a hole in the map.</p>` : ""}
    ${groups.length ? `<h4>Connected to (${edges.length})</h4>` : ""}
    ${groups.map(([cls, list]) => `
      <p class="kicker" style="margin:.6rem 0 0">${swatchHtml(cls)} ${esc(CLASS_NAME[cls])} · ${list.length}</p>
      <ul class="fm-edges">${list.slice(0, 40).map((e) => {
        const other = e.s === n ? e.t : e.s;
        const dir = e.s === n ? "→" : "←";
        return `<li>${dir} <button type="button" class="t" data-id="${esc(other.id)}">${esc(cut(titleFor(other), 70))}</button><code>${esc(e.relation)}${e.label ? " · " + esc(e.label) : ""} · ${esc(e.sources[0].file)}:${esc(e.sources[0].field)}</code></li>`;
      }).join("")}${list.length > 40 ? `<li class="note">…and ${list.length - 40} more</li>` : ""}</ul>`).join("")}
    <details><summary>The stored record</summary>
      <dl>${rows.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("")}</dl>
      <p class="note"><a href="${esc(state.doc.github_blob + "/" + n.path)}" target="_blank" rel="noopener">${esc(n.path)}</a></p>
    </details>`;
  if (!state.web) panel.insertAdjacentHTML("afterbegin", `<button type="button" class="fm-tolist" data-tolist="1">↑ Back to the list</button>`);
  panel.querySelectorAll("button[data-id]").forEach((b) => b.addEventListener("click", () => select(state.byId.get(b.dataset.id), true)));
  panel.querySelectorAll("button[data-tolist]").forEach((b) => b.addEventListener("click", () => {
    const row = $("fm-list").querySelector(`button.fm-rec[data-id="${typeof CSS !== "undefined" && CSS.escape ? CSS.escape(n.id) : n.id}"]`) || $("fm-rhead");
    if (row.scrollIntoView) row.scrollIntoView({ behavior: "smooth", block: "center" });
    if (row.focus) row.focus();
  }));
  panel.querySelectorAll("button[data-fieldview]").forEach((b) => b.addEventListener("click", () => {
    setMode("fields"); state.fsel = { field: b.dataset.fieldview }; renderFieldPanel(); draw();
  }));
}

// ---------- big numbers and gaps ----------
function renderFigs() {
  const c = state.doc.counts;
  const cov = state.doc.coverage;
  $("fm-n-fields").textContent = fmt(cov.fields.length);
  $("fm-n-rel").textContent = fmt(c.edges);
  $("fm-n-cause").textContent = fmt(state.fpairs.filter((p) => p.causal > 0).length);
  $("fm-n-gaps").textContent = fmt(cov.empty_cross_field_pairs.length);
}

function renderGaps() {
  const cov = state.doc.coverage;
  const c = state.doc.counts;
  const fields = cov.fields.map((f) => f.field);
  const cell = (a, b) => {
    const p = state.pairMap.get([a, b].sort().join("|"));
    const t = p ? p.total : 0;
    return `<td class="${t === 0 ? "zero" : ""}" title="${esc(a)} × ${esc(b)}: ${p ? `${p.crosslinks} crosslinks, ${p.edges} other edges; causal ${p.by_class.causal}, constraint ${p.by_class.constraint}, mathematical ${p.by_class.mathematical}, evidential ${p.by_class.evidential}` : "none"}">${t}</td>`;
  };
  const orphansByKind = countBy(cov.orphans, (o) => o.kind);
  const noCause = cov.fields.filter((f) => !f.causal_edges).map((f) => f.field);
  const pairChip = (x, y, cls) => `<button type="button" class="tag ${cls}" data-pair="${esc(x)}|${esc(y)}">${esc(fshort(x))} and ${esc(fshort(y))}</button>`;
  const thin = cov.thinnest_cross_field_pairs.filter((p) => p.total === 1);
  $("fm-gaps").innerHTML = `
    <p class="lede">A gap is a pair of fields that no atlas file links yet. You can help fill one: write down a claim that joins the two fields, with the source it rests on and a test that could prove it wrong.</p>
    <h3>Pairs of fields nothing links yet <span class="fm-n">${fmt(cov.empty_cross_field_pairs.length)}</span></h3>
    <div class="fm-tags fm-chips">${cov.empty_cross_field_pairs.map((p) => pairChip(p[0], p[1], "unmapped")).join("") || "<p>None.</p>"}</div>
    <h3>Thinly linked pairs <span class="fm-n">${fmt(thin.length)}</span></h3>
    <p class="note">Only one written relation joins each of these.</p>
    <div class="fm-tags fm-chips">${thin.map((p) => pairChip(p.fields[0], p.fields[1], "thin")).join("") || "<p>None.</p>"}</div>
    <p class="note fm-tapnote">Tap a pair to see it on the map.</p>
    <details class="fm-full"><summary>All the numbers</summary>
    ${noCause.length ? `<h3>Fields with no cause line at all</h3><p>${noCause.map((f) => esc(fname(f))).join(" · ")}. Nothing in the files yet says something here brings about something else.</p>` : ""}
    <h3>Records with no relation</h3>
    <p>${cov.orphans.length ? `${cov.orphans.length} records have no relation in any file (${[...orphansByKind].map(([k, n]) => `${esc(KIND_NAME[k] || k).toLowerCase()} ${n}`).join(", ")}).` : "None: every record has at least one relation in a file."} The map falls into ${c.components} separate pieces; the largest holds ${fmt(c.largest_component)} of the ${fmt(c.nodes)} records.</p>

    <h3>How the lines are counted</h3>
    <p>${c.nodes} nodes and ${c.edges} edges (${c.relations_in_files} relation mentions across the files). Of these, the ${c.edges_by_class.causal + c.edges_by_class.constraint} causal and constraint edges come from ${c.typed_links.distinct_records} distinct typed links, not that many separate claims: each atlas link adds a from edge and a to edge, and each crosslink adds two field edges. The evidential, thematic, provenance and lineage edges come from other relations in the files.</p>
    <ul>
      <li><strong>Causes</strong> (causal: A brings about B): ${c.edges_by_class.causal} edges from ${c.typed_links.causal.total} typed links (${c.typed_links.causal.crosslinks} crosslinks, ${c.typed_links.causal.atlas_links} atlas links, ${c.typed_links.causal.stage_requires} stage requirements). ${c.causal_record_edges} edges join one record to another; the other ${c.causal_hub_edges} only place a crosslink's two ends in their fields.</li>
      <li><strong>Limits</strong> (constraint: A limits B, does not produce it): ${c.edges_by_class.constraint} edges from ${c.typed_links.constraint.total} typed links (${c.typed_links.constraint.crosslinks} crosslinks typed <code>constrains</code>, ${c.typed_links.constraint.atlas_links_with_dial_limit} atlas links with a dial limit). ${c.constraint_record_edges} are dial limits on atlas links; ${c.constraint_hub_edges} are field edges.</li>
      <li><strong>Same maths</strong> (mathematical: B follows from A as a theorem, or A and B share the same equations; no process in time): ${c.edges_by_class.mathematical} edges from ${c.typed_links.mathematical.crosslinks} crosslinks typed <code>entails</code> or <code>same-mathematics</code>. ${c.mathematical_hub_edges} are field edges; ${c.mathematical_record_edges} join one record to another.</li>
      <li><strong>Tests</strong> (evidential): ${c.edges_by_class.evidential}. <strong>Related</strong> (thematic): ${c.edges_by_class.thematic}. <strong>Derived from</strong> (provenance): ${c.edges_by_class.provenance}. <strong>Family tree</strong> (lineage): ${c.edges_by_class.lineage}.</li>
    </ul>
    <p class="note">A crosslink's two ends are free-text patterns, not nodes. So a causal crosslink joins two fields, but it cannot yet chain into another crosslink unless its file lists refs. A draft for structured node references is in docs/fullmap/node-ref-proposal.md.</p>
    <h3>Field by field</h3>
    <div class="fm-matrix-wrap"><table><thead><tr><th>field</th><th>nodes</th><th>orphans</th><th>cross-field relations</th><th>causal edges</th><th>constraint edges</th><th>mathematical edges</th></tr></thead>
    <tbody>${cov.fields.map((f) => `<tr><th>${esc(fname(f.field))}</th><td>${f.nodes}</td><td class="${f.orphans ? "zero" : ""}">${f.orphans}</td><td class="${f.cross_field_relations ? "" : "zero"}">${f.cross_field_relations}</td><td class="${f.causal_edges ? "" : "zero"}">${f.causal_edges}</td><td class="${f.constraint_edges ? "" : "zero"}">${f.constraint_edges}</td><td class="${f.mathematical_edges ? "" : "zero"}">${f.mathematical_edges}</td></tr>`).join("")}</tbody></table></div>
    <h3>Relations between each pair of fields</h3>
    <div class="fm-matrix-wrap"><table><thead><tr><th></th>${fields.map((f) => `<th>${esc(fshort(f))}</th>`).join("")}</tr></thead>
    <tbody>${fields.map((a) => `<tr><th>${esc(fshort(a))}</th>${fields.map((b) => cell(a, b)).join("")}</tr>`).join("")}</tbody></table></div>
    ${cov.orphans.length ? `<h3>Orphans: ${cov.orphans.length} nodes with no relation in any file</h3>
    <ul class="fm-orphans">${cov.orphans.map((o) => `<li><a href="#${encodeURIComponent(o.id)}" data-id="${esc(o.id)}">${esc(o.id)}</a> <span class="fm-count">${esc(fname(o.field))}</span></li>`).join("")}</ul>` : ""}
    ${cov.unstructured.length ? `<h3>Relational text not parsed</h3><ul>${cov.unstructured.map((u) => `<li><code>${esc(u.file)}</code> ${esc(u.field)}: ${esc(u.value)}</li>`).join("")}</ul>` : ""}
    </details>`;
  const toMap = () => {
    const el = state.mode === "records" && !state.web ? $("fm-panel") : $("fullmap");
    if (el.scrollIntoView) el.scrollIntoView({ behavior: "smooth", block: "center" });
  };
  $("fm-gaps").querySelectorAll("[data-pair]").forEach((b) => b.addEventListener("click", () => {
    const [a, c2] = b.dataset.pair.split("|");
    setMode("fields");
    state.fsel = { pair: pairOf(a, c2) };
    renderFieldPanel(); draw(); toMap();
  }));
  $("fm-gaps").querySelectorAll("a[data-id]").forEach((a) => a.addEventListener("click", (ev) => {
    ev.preventDefault();
    const n = state.byId.get(a.dataset.id);
    state.matches = new Set([n.id]);
    select(n, true);
    toMap();
  }));
}

function renderLegend() {
  const P = pal();
  if (state.mode === "fields") {
    $("fm-legend").innerHTML = `
      <span class="k red"><i class="sw" style="border-top-width:5px"></i>a cause is written between the two fields (thicker: more)</span>
      <span class="k mute"><i class="sw thin"></i>other relations only</span>
      <span class="k grey"><i class="sw dash"></i>nothing yet</span>
      <span class="k ink"><i class="dotk"></i>a field (bigger: more records)</span>
      <span class="k red"><i class="dotk"></i>the chain</span>`;
    return;
  }
  const lines = CLASS_ORDER.filter((k) => state.classes.has(k)).map((k) => `<span class="k">${swatchHtml(k)}${esc(CLASS_NAME[k])}${k === "constraint" ? " (ends in a bar)" : ""}</span>`).join("");
  $("fm-legend").innerHTML = `${lines}
    <span class="k ink"><i class="dotk"></i>field</span>
    <span class="k red"><i class="dotk"></i>stage of the chain</span>
    <span class="k red"><i class="dotk dia"></i>chain link</span>
    <span class="k blue"><i class="dotk dia"></i>dial</span>
    <span class="k mute"><i class="dotk"></i>claim, card</span>
    <span class="k mute"><i class="dotk sq"></i>program, test, idea</span>
    <span class="k ink"><i class="dotk ring"></i>killed or failed</span>
    <span class="k" style="color:${P.blue}"><i class="dotk ring"></i>tapped or found</span>`;
}

// ---------- search ----------
function bindSearch() {
  const input = $("fm-search");
  const list = $("fm-results");
  const pick = (id) => { list.hidden = true; const n = state.byId.get(id); state.matches = new Set([id]); select(n, true); };
  const run = () => {
    const q = input.value.trim().toLowerCase();
    if (!q) { state.matches = new Set(); list.hidden = true; if (state.mode === "records") computeVisible(); draw(); return; }
    const plain = state.plain;
    const hits = state.nodes.filter((n) => {
      if (n.id.toLowerCase().includes(q) || (n.name || "").toLowerCase().includes(q)) return true;
      const p = plain && plain.get(n.id);
      return !!(p && p.title && p.title.toLowerCase().includes(q));
    }).slice(0, 40);
    if (state.mode === "records") { state.matches = new Set(hits.map((n) => n.id)); computeVisible(); }
    list.innerHTML = hits.slice(0, 12).map((n) => `<li data-id="${esc(n.id)}">${esc(cut(titleFor(n), 80))} <small>${esc(KIND_ONE[n.kind] || n.kind)} · ${esc(n.id)}</small></li>`).join("") || `<li>No match.</li>`;
    list.hidden = false;
    list.querySelectorAll("li[data-id]").forEach((li) => li.addEventListener("mousedown", (ev) => { ev.preventDefault(); pick(li.dataset.id); }));
    draw();
  };
  input.addEventListener("focus", () => loadPlain());
  input.addEventListener("input", run);
  input.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") {
      const first = list.querySelector("li[data-id]");
      if (first) pick(first.dataset.id);
    } else if (ev.key === "Escape") { input.value = ""; run(); }
  });
  input.addEventListener("blur", () => setTimeout(() => { list.hidden = true; }, 150));
}

// ---------- pointer ----------
function nodeAt(sx, sy) {
  let best = null, bestD = 12;
  for (const n of state.visNodes) {
    const [x, y] = toScreen(n.x, n.y);
    const d = Math.hypot(x - sx, y - sy);
    if (d < Math.max(bestD, radius(n) * state.view.k)) { best = n; bestD = d; }
  }
  return best;
}

function segDist(px, py, x1, y1, x2, y2) {
  const dx = x2 - x1, dy = y2 - y1;
  const l2 = dx * dx + dy * dy || 1;
  const t = Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / l2));
  return Math.hypot(px - (x1 + t * dx), py - (y1 + t * dy));
}

function fieldHit(sx, sy) {
  const k = state.view.k;
  for (const n of state.fnodes) {
    const [x, y] = toScreen(n.x, n.y);
    if (Math.hypot(x - sx, y - sy) <= Math.max(5, n.r * Math.min(1.6, Math.max(0.55, k))) + 4) return { field: n.field };
  }
  let best = null, bestD = 7;
  for (const p of state.fpairs) {
    const A = state.fById.get(p.a), B = state.fById.get(p.b);
    const [x1, y1] = toScreen(A.x, A.y), [x2, y2] = toScreen(B.x, B.y);
    const d = segDist(sx, sy, x1, y1, x2, y2) - (p.causal ? pairWidth(p) / 2 : 0);
    if (d < bestD) { best = p; bestD = d; }
  }
  return best ? { pair: best } : null;
}

function bindPointer() {
  let drag = null;
  const at = (ev) => { const rect = canvas.getBoundingClientRect(); return [ev.clientX - rect.left, ev.clientY - rect.top]; };
  canvas.addEventListener("pointerdown", (ev) => {
    const [sx, sy] = at(ev);
    const n = state.mode === "records" ? nodeAt(sx, sy) : null;
    drag = { n, sx, sy, tx: state.view.tx, ty: state.view.ty, moved: false };
    if (canvas.setPointerCapture) canvas.setPointerCapture(ev.pointerId);
    canvas.classList.add("dragging");
  });
  canvas.addEventListener("pointermove", (ev) => {
    const [sx, sy] = at(ev);
    if (!drag) {
      if (state.mode === "records") {
        const n = nodeAt(sx, sy);
        canvas.title = n ? `${titleFor(n)} · ${KIND_ONE[n.kind] || n.kind}` : "";
      } else {
        const h = fieldHit(sx, sy);
        canvas.title = !h ? "" : h.field ? fname(h.field) : (h.pair.total ? `${fname(h.pair.a)} and ${fname(h.pair.b)}: ${h.pair.total} relations, ${h.pair.causal} causes` : `${fname(h.pair.a)} and ${fname(h.pair.b)}: nothing yet`);
      }
      return;
    }
    if (Math.hypot(sx - drag.sx, sy - drag.sy) > 3) drag.moved = true;
    if (drag.n) {
      const [wx, wy] = toWorld(sx, sy);
      drag.n.x = wx; drag.n.y = wy; drag.n.fixed = true;
      state.alpha = Math.max(state.alpha, 0.2); start();
    } else {
      state.view.tx = drag.tx + (sx - drag.sx);
      state.view.ty = drag.ty + (sy - drag.sy);
    }
    draw();
  });
  canvas.addEventListener("pointerup", (ev) => {
    canvas.classList.remove("dragging");
    if (drag && !drag.moved) {
      if (state.mode === "records") select(drag.n, false);
      else { const [sx, sy] = at(ev); state.fsel = fieldHit(sx, sy); renderFieldPanel(); draw(); }
    }
    drag = null;
  });
  canvas.addEventListener("dblclick", (ev) => {
    if (state.mode !== "records") return;
    const [sx, sy] = at(ev);
    const n = nodeAt(sx, sy);
    if (n) window.open(pageFor(n), n.page ? "_self" : "_blank", "noopener");
  });
  canvas.addEventListener("wheel", (ev) => {
    ev.preventDefault();
    const [sx, sy] = at(ev);
    const [wx, wy] = toWorld(sx, sy);
    const k = Math.min(8, Math.max(0.05, state.view.k * Math.exp(-ev.deltaY * 0.0015)));
    state.view.k = k;
    state.view.tx = sx - wx * k;
    state.view.ty = sy - wy * k;
    draw();
  }, { passive: false });
}

// ---------- boot ----------
async function main() {
  try {
    await load();
  } catch (err) {
    $("fm-status").textContent = `The map failed to load. ${err.message}`;
    return;
  }
  renderFigs();
  renderFilters();
  renderGaps();
  bindSearch();
  bindList();
  bindPointer();
  $("fm-mode-fields").addEventListener("click", () => setMode("fields"));
  $("fm-mode-records").addEventListener("click", () => {
    if (state.reach) {
      // back to the whole atlas after looking at one field or one pair
      state.reach = false;
      state.pair = null;
      state.open.clear();
      setTo(state.fields, state.nodes.map((n) => n.field));
      setTo(state.classes, CLASS_DEFAULT);
      syncFilterBoxes();
      if (state.mode === "records") { refresh(); if (state.web) fit(); renderLegend(); renderPanel(state.selected); return; }
    }
    setMode("records");
  });
  $("fm-hide-loose").addEventListener("change", (e) => { state.hideLoose = e.target.checked; refresh(); });
  $("fm-cluster").addEventListener("change", (e) => { state.cluster = e.target.checked; refresh(); });
  $("fm-reheat").addEventListener("click", () => { if (state.mode !== "records") setMode("records"); state.alpha = 1; start(); });
  $("fm-fit").addEventListener("click", fit);
  window.addEventListener("resize", () => { resize(); fit(); });
  if (!ctx) $("fm-status").textContent = "This browser cannot draw the map. The gaps and numbers below still list everything.";
  renderLegend();
  layout();
  resize();
  status();
  fit();
  renderFieldPanel();
  const hashId = decodeURIComponent((location.hash || "").slice(1));
  if (hashId && state.byId.has(hashId)) {
    state.matches = new Set([hashId]);
    select(state.byId.get(hashId), true);
  } else if (hashId === "records") {
    setMode("records");
  } else if (hashId === "web") {
    state.web = true;
    setMode("records");
  }
  // Read the plain-English summaries in the background, so the first tap reads at once.
  const later = window.requestIdleCallback || ((f) => setTimeout(f, 1500));
  later(() => loadPlain());
}

main();
