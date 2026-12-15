// Full map: every node and every relation already written in the atlas files.
// Read-only and vanilla: no library, no CDN. Filters never change a stored label.

const CLASS_ORDER = ["causal", "constraint", "mathematical", "evidential", "thematic", "provenance", "lineage"];
const CLASS_DEFAULT = new Set(["causal", "mathematical"]);
const KIND_ORDER = ["field", "stage", "atlas-link", "dial", "crosslink", "program", "test", "idea", "card", "dead-end", "meaning"];
const FIELD_COLORS = [
  "#e0b15a", "#7eb4e0", "#8fd18b", "#e08ab8", "#b39ee0", "#6fbfa3",
  "#e07a72", "#c4c878", "#f0c36a", "#c4937a", "#9fb7c9", "#d9a3e0", "#a3d9c6", "#e0cf9f",
];
// Fixed colours per field, so a colour never shifts when a new field arrives. mathematics gets its own
// neutral tone: before this, list order gave it #c4c878, the same colour as the DERIVED-UNDER-ASSUMPTION label.
const FIELD_FIXED = {
  biology: "#8fd18b", chain: "#e0b15a", chemistry: "#6fbfa3", climate: "#7eb4e0", computing: "#b39ee0",
  economics: "#c4937a", history: "#e07a72", mathematics: "#f2f2ee", neuroscience: "#d9a3e0", philosophy: "#9fb7c9",
  physics: "#f0c36a", prr: "#a3d9c6", religion: "#e0cf9f",
};
const KILLED = new Set(["KILLED", "FAILED", "DEAD-END"]);

const boot = (() => {
  try { return JSON.parse(document.getElementById("boot").textContent || "{}"); } catch (e) { return {}; }
})();
const version = (boot.source_commit || "").slice(0, 12) || String(Date.now());
const DATA_URL = `data/fullmap.json?v=${encodeURIComponent(version)}`;

const $ = (id) => document.getElementById(id);
const canvas = $("fm-canvas");
const ctx = canvas.getContext("2d");

const state = {
  doc: null,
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
  hover: null,
  matches: new Set(),
  view: { k: 1, tx: 0, ty: 0 },
  alpha: 1,
  running: false,
  fieldColor: new Map(),
  anchors: new Map(),
};

function esc(value) {
  if (value === null || value === undefined || value === "") return "—";
  return String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function cssColor(name, fallback) {
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return v || fallback;
}

const CLASS_COLOR = {
  causal: cssColor("--accent", "#e0b15a"),
  constraint: cssColor("--reproduced", "#6fbfa3"),
  mathematical: "#e08ab8",
  evidential: cssColor("--imported", "#7eb4e0"),
  thematic: "#5d5b50",
  provenance: cssColor("--known-mechanism", "#b39ee0"),
  lineage: "#c98f5a",
};

function labelKey(node) { return node.label || "(none)"; }

function hash(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
  return (h >>> 0) / 4294967296;
}

function pageFor(node) {
  if (node.page) return node.page;
  return `${state.doc.github_blob}/${node.path}`;
}

// ---------- data ----------
async function load() {
  $("fm-status").textContent = "Loading the full map…";
  const res = await fetch(DATA_URL, { cache: "no-cache", credentials: "same-origin" });
  if (!res.ok) throw new Error(`data/fullmap.json (${res.status})`);
  const doc = await res.json();
  if (doc.format !== "consequence-atlas-fullmap") throw new Error("data/fullmap.json is not a full map");
  state.doc = doc;
  const fields = [...new Set(doc.nodes.map((n) => n.field))].sort();
  fields.forEach((f, i) => state.fieldColor.set(f, FIELD_FIXED[f] || FIELD_COLORS[Math.floor(hash(String(f)) * FIELD_COLORS.length)]));
  fields.forEach((f, i) => {
    const a = (i / fields.length) * Math.PI * 2;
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
}

// ---------- filters ----------
function checkboxRow(container, items, set, onChange, colorFor) {
  const legend = container.querySelector("legend");
  container.innerHTML = "";
  container.appendChild(legend);
  for (const [value, count] of items) {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "checkbox";
    input.checked = set.has(value);
    input.addEventListener("change", () => {
      if (input.checked) set.add(value); else set.delete(value);
      onChange();
    });
    label.appendChild(input);
    if (colorFor) {
      const sw = document.createElement("span");
      sw.className = "node-swatch";
      sw.style.background = colorFor(value);
      label.appendChild(sw);
    }
    const text = document.createElement("span");
    text.innerHTML = `${esc(value)} <span class="fm-count">${count}</span>`;
    label.appendChild(text);
    container.appendChild(label);
  }
}

function countBy(list, key) {
  const m = new Map();
  for (const x of list) { const k = key(x); m.set(k, (m.get(k) || 0) + 1); }
  return m;
}

function renderFilters() {
  const c = state.doc.counts;
  checkboxRow($("fm-class-filters"), CLASS_ORDER.map((k) => [k, c.edges_by_class[k] || 0]), state.classes, refresh, (k) => CLASS_COLOR[k]);
  const kinds = countBy(state.nodes, (n) => n.kind);
  checkboxRow($("fm-kind-filters"), KIND_ORDER.filter((k) => kinds.has(k)).map((k) => [k, kinds.get(k)]), state.kinds, refresh);
  const fields = countBy(state.nodes, (n) => n.field);
  checkboxRow($("fm-field-filters"), [...fields.keys()].sort().map((f) => [f, fields.get(f)]), state.fields, refresh, (f) => state.fieldColor.get(f));
  const labels = countBy(state.nodes, labelKey);
  checkboxRow($("fm-label-filters"), [...labels.keys()].sort().map((l) => [l, labels.get(l)]), state.labels, refresh);
}

function computeVisible() {
  const pass = (n) => state.kinds.has(n.kind) && state.fields.has(n.field) && state.labels.has(labelKey(n));
  const candidates = new Set(state.nodes.filter(pass));
  const edges = state.edges.filter((e) => state.classes.has(e.class) && candidates.has(e.s) && candidates.has(e.t));
  let nodes = [...candidates];
  if (state.hideLoose) {
    const touched = new Set();
    for (const e of edges) { touched.add(e.s); touched.add(e.t); }
    nodes = nodes.filter((n) => touched.has(n) || n === state.selected || state.matches.has(n.id));
  }
  state.visNodes = nodes;
  state.visEdges = edges;
  const cls = CLASS_ORDER.filter((k) => state.classes.has(k)).join(", ") || "none";
  $("fm-status").textContent =
    `Showing ${nodes.length} of ${state.nodes.length} nodes and ${edges.length} of ${state.edges.length} edges (classes: ${cls}). ` +
    `${state.doc.counts.orphans} nodes have no edge at all. Built from ${(state.doc.source_commit || "local").slice(0, 7)}.`;
}

function refresh() {
  computeVisible();
  state.alpha = Math.max(state.alpha, 0.6);
  start();
}

// ---------- layout ----------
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
  if (state.running) return;
  state.running = true;
  const tick = () => {
    if (state.alpha > 0.02) { step(); step(); }
    draw();
    if (state.alpha > 0.02) requestAnimationFrame(tick);
    else state.running = false;
  };
  requestAnimationFrame(tick);
}

// ---------- drawing ----------
function resize() {
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(1, Math.round(rect.width * dpr));
  canvas.height = Math.max(1, Math.round(rect.height * dpr));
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
  if (!state.doc) return;
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.width / dpr, h = canvas.height / dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  const sel = state.selected;
  const near = new Set();
  if (sel) { near.add(sel); for (const e of state.adj.get(sel.id)) { near.add(e.s); near.add(e.t); } }
  // edges, thematic first so causal sits on top
  const order = ["thematic", "provenance", "lineage", "mathematical", "evidential", "constraint", "causal"];
  for (const cls of order) {
    for (const e of state.visEdges) {
      if (e.class !== cls) continue;
      const lit = sel && (e.s === sel || e.t === sel);
      const [x1, y1] = toScreen(e.s.x, e.s.y);
      const [x2, y2] = toScreen(e.t.x, e.t.y);
      ctx.strokeStyle = CLASS_COLOR[cls];
      ctx.globalAlpha = sel ? (lit ? 0.95 : 0.08) : (cls === "thematic" ? 0.35 : 0.7);
      ctx.lineWidth = lit ? 1.8 : (cls === "causal" || cls === "constraint" ? 1.1 : 0.7);
      ctx.setLineDash(cls === "provenance" ? [3, 3] : []);
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
      if (cls === "constraint" && state.view.k > 0.5) {
        // A limit ends in a bar, not an arrow: it blocks outcomes, it does not produce one.
        const a = Math.atan2(y2 - y1, x2 - x1);
        const r = radius(e.t) * Math.min(2, state.view.k) + 2;
        const hx = x2 - Math.cos(a) * r, hy = y2 - Math.sin(a) * r;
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
        ctx.closePath(); ctx.fillStyle = CLASS_COLOR[cls]; ctx.fill();
      }
    }
  }
  ctx.setLineDash([]);
  // nodes
  for (const n of state.visNodes) {
    const [x, y] = toScreen(n.x, n.y);
    if (x < -40 || y < -40 || x > w + 40 || y > h + 40) continue;
    const r = radius(n) * Math.min(2, Math.max(0.6, state.view.k));
    ctx.globalAlpha = sel && !near.has(n) ? 0.2 : 1;
    ctx.fillStyle = state.fieldColor.get(n.field) || "#999";
    ctx.beginPath();
    if (n.kind === "dial" || n.kind === "atlas-link") {
      ctx.moveTo(x, y - r); ctx.lineTo(x + r, y); ctx.lineTo(x, y + r); ctx.lineTo(x - r, y); ctx.closePath();
    } else if (n.kind === "test" || n.kind === "program" || n.kind === "idea") {
      ctx.rect(x - r, y - r, r * 2, r * 2);
    } else {
      ctx.arc(x, y, r, 0, Math.PI * 2);
    }
    ctx.fill();
    const killed = KILLED.has(n.verdict) || KILLED.has(n.label) || n.status === "killed";
    if (killed || n === sel || state.matches.has(n.id) || n.degree === 0) {
      ctx.lineWidth = n === sel ? 2.5 : 1.4;
      ctx.strokeStyle = n === sel || state.matches.has(n.id) ? "#ffffff" : (killed ? cssColor("--failed", "#e07a72") : "#737065");
      ctx.stroke();
    }
    if (n.kind === "field" || (n.kind === "stage" && state.view.k > 1.1) || n === sel || (state.view.k > 1.6 && near.has(n))) {
      ctx.globalAlpha = 1;
      ctx.fillStyle = "#f3efe4";
      ctx.font = n.kind === "field" ? "600 13px Source Sans 3, sans-serif" : "11px IBM Plex Mono, monospace";
      ctx.fillText(n.kind === "field" ? n.name : n.id, x + r + 3, y + 4);
    }
  }
  ctx.globalAlpha = 1;
}

function fit() {
  const nodes = state.visNodes.length ? state.visNodes : state.nodes;
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const n of nodes) { minX = Math.min(minX, n.x); maxX = Math.max(maxX, n.x); minY = Math.min(minY, n.y); maxY = Math.max(maxY, n.y); }
  const rect = canvas.getBoundingClientRect();
  const k = Math.min(rect.width / (maxX - minX + 80), rect.height / (maxY - minY + 80), 3);
  state.view.k = k;
  state.view.tx = rect.width / 2 - ((minX + maxX) / 2) * k;
  state.view.ty = rect.height / 2 - ((minY + maxY) / 2) * k;
  draw();
}

function centerOn(n) {
  const rect = canvas.getBoundingClientRect();
  state.view.k = Math.max(state.view.k, 1.4);
  state.view.tx = rect.width / 2 - n.x * state.view.k;
  state.view.ty = rect.height / 2 - n.y * state.view.k;
}

// ---------- panel ----------
function select(n, center) {
  state.selected = n;
  if (n && !state.visNodes.includes(n)) computeVisible();
  if (n && center) centerOn(n);
  renderPanel(n);
  if (n) history.replaceState(null, "", `#${encodeURIComponent(n.id)}`);
  draw();
}

function renderPanel(n) {
  const panel = $("fm-panel");
  if (!n) {
    panel.innerHTML = `<p class="quiet">Click a node to read its stored record and its edges. Drag to pan, scroll to zoom, drag a node to move it. Nothing here changes a label.</p>`;
    return;
  }
  const edges = state.adj.get(n.id) || [];
  const groups = CLASS_ORDER.map((cls) => [cls, edges.filter((e) => e.class === cls)]).filter(([, l]) => l.length);
  const rows = [
    ["kind", n.kind], ["field", n.field + (n.field_source === "kind-default" ? " (default for this kind)" : "")],
    ["label", n.label], ["verdict", n.verdict], ["status", n.status],
    ["fields (a → b)", n.fields ? n.fields.join(" → ") : null], ["claim", n.claim ? `${n.claim} (${n.claim_class}, ${n.claim_class_basis})` : null],
    ["support", n.support], ["rival set", n.rival_set], ["A side", n.a_pattern], ["B side", n.b_pattern],
    ["condition", n.condition], ["definition", n.definition], ["edges", String(edges.length)],
  ].filter(([, v]) => v !== null && v !== undefined && v !== "");
  const openLabel = n.page ? "Open its page" : "Open the source file";
  panel.innerHTML = `
    <h2>${esc(n.name)}</h2>
    <p><code>${esc(n.id)}</code></p>
    <p><a href="${esc(pageFor(n))}" ${n.page ? "" : 'target="_blank" rel="noopener"'}>${openLabel}</a> · <a href="${esc(state.doc.github_blob + "/" + n.path)}" target="_blank" rel="noopener">${esc(n.path)}</a></p>
    <dl>${rows.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("")}</dl>
    ${n.degree === 0 ? `<p class="quiet">No relation in any file touches this node. It is a hole in the map.</p>` : ""}
    ${groups.map(([cls, list]) => `
      <h3 style="color:${CLASS_COLOR[cls]};font-size:0.85rem;margin:0.8rem 0 0">${esc(cls)} (${list.length})</h3>
      <ul class="fm-edges">${list.slice(0, 60).map((e) => {
        const other = e.s === n ? e.t : e.s;
        const dir = e.s === n ? "→" : "←";
        return `<li>${dir} <button type="button" data-id="${esc(other.id)}">${esc(other.id)}</button> <code>${esc(e.relation)}${e.label ? " · " + esc(e.label) : ""} · ${esc(e.sources[0].file)}:${esc(e.sources[0].field)}</code></li>`;
      }).join("")}${list.length > 60 ? `<li class="quiet">…and ${list.length - 60} more</li>` : ""}</ul>`).join("")}`;
  panel.querySelectorAll("button[data-id]").forEach((b) => b.addEventListener("click", () => select(state.byId.get(b.dataset.id), true)));
}

// ---------- gaps ----------
function renderGaps() {
  const cov = state.doc.coverage;
  const c = state.doc.counts;
  const fields = cov.fields.map((f) => f.field);
  const pairMap = new Map(cov.field_pairs.map((p) => [p.fields.join("|"), p]));
  const cell = (a, b) => {
    const p = pairMap.get([a, b].sort().join("|"));
    const t = p ? p.total : 0;
    return `<td class="${t === 0 ? "zero" : ""}" title="${esc(a)} × ${esc(b)}: ${p ? `${p.crosslinks} crosslinks, ${p.edges} other edges; causal ${p.by_class.causal}, constraint ${p.by_class.constraint}, mathematical ${p.by_class.mathematical}, evidential ${p.by_class.evidential}` : "none"}">${t}</td>`;
  };
  const orphansByKind = countBy(cov.orphans, (o) => o.kind);
  $("fm-gaps").innerHTML = `
    <p>${c.nodes} nodes and ${c.edges} edges (${c.relations_in_files} relation mentions across the files). Of these, the ${c.edges_by_class.causal + c.edges_by_class.constraint} causal and constraint edges come from ${c.typed_links.distinct_records} distinct typed links, not that many separate claims: each atlas link adds a from edge and a to edge, and each crosslink adds two field edges. The evidential, thematic, provenance and lineage edges come from other relations in the files.</p>
    <ul>
      <li><strong>Causal</strong> (A brings about B): ${c.edges_by_class.causal} edges from ${c.typed_links.causal.total} typed links (${c.typed_links.causal.crosslinks} crosslinks, ${c.typed_links.causal.atlas_links} atlas links, ${c.typed_links.causal.stage_requires} stage requirements). ${c.causal_record_edges} edges join one record to another; the other ${c.causal_hub_edges} only place a crosslink's two ends in their fields.</li>
      <li><strong>Constraint</strong> (A limits B, does not produce it): ${c.edges_by_class.constraint} edges from ${c.typed_links.constraint.total} typed links (${c.typed_links.constraint.crosslinks} crosslinks typed <code>constrains</code>, ${c.typed_links.constraint.atlas_links_with_dial_limit} atlas links with a dial limit). ${c.constraint_record_edges} are dial limits on atlas links; ${c.constraint_hub_edges} are field edges.</li>
      <li><strong>Mathematical</strong> (B follows from A as a theorem, or A and B share the same equations; no process in time): ${c.edges_by_class.mathematical} edges from ${c.typed_links.mathematical.crosslinks} crosslinks typed <code>entails</code> or <code>same-mathematics</code>. ${c.mathematical_hub_edges} are field edges; ${c.mathematical_record_edges} join one record to another.</li>
      <li><strong>Evidential</strong>: ${c.edges_by_class.evidential}. <strong>Thematic</strong>: ${c.edges_by_class.thematic}. <strong>Provenance</strong>: ${c.edges_by_class.provenance}. <strong>Lineage</strong>: ${c.edges_by_class.lineage}.</li>
    </ul>
    <p>The map falls into ${c.components} separate pieces; the largest holds ${c.largest_component} nodes.</p>
    <p class="quiet">A crosslink's two ends are free-text patterns, not nodes. So a causal crosslink joins two fields, but it cannot yet chain into another crosslink unless its file lists refs. A draft for structured node references is in docs/fullmap/node-ref-proposal.md.</p>
    <h3>Thinnest field pairs (at least one relation)</h3>
    <ul>${cov.thinnest_cross_field_pairs.map((p) => `<li>${esc(p.fields.join(" × "))}: ${p.total} (${p.crosslinks} crosslinks, ${p.edges} other edges)</li>`).join("")}</ul>
    <h3>Field pairs with no relation at all (${cov.empty_cross_field_pairs.length})</h3>
    <p>${cov.empty_cross_field_pairs.map((p) => esc(p.join(" × "))).join(" · ") || "None."}</p>
    <h3>Field by field</h3>
    <table><thead><tr><th>field</th><th>nodes</th><th>orphans</th><th>cross-field relations</th><th>causal edges</th><th>constraint edges</th><th>mathematical edges</th></tr></thead>
    <tbody>${cov.fields.map((f) => `<tr><th>${esc(f.field)}</th><td>${f.nodes}</td><td class="${f.orphans ? "zero" : ""}">${f.orphans}</td><td class="${f.cross_field_relations ? "" : "zero"}">${f.cross_field_relations}</td><td class="${f.causal_edges ? "" : "zero"}">${f.causal_edges}</td><td class="${f.constraint_edges ? "" : "zero"}">${f.constraint_edges}</td><td class="${f.mathematical_edges ? "" : "zero"}">${f.mathematical_edges}</td></tr>`).join("")}</tbody></table>
    <h3>Relations between each pair of fields</h3>
    <div class="fm-matrix-wrap"><table><thead><tr><th></th>${fields.map((f) => `<th>${esc(f)}</th>`).join("")}</tr></thead>
    <tbody>${fields.map((a) => `<tr><th>${esc(a)}</th>${fields.map((b) => cell(a, b)).join("")}</tr>`).join("")}</tbody></table></div>
    <h3>Orphans: ${cov.orphans.length} nodes with no relation in any file</h3>
    <p class="quiet">${[...orphansByKind].map(([k, n]) => `${esc(k)} ${n}`).join(" · ")}</p>
    <ul class="fm-orphans">${cov.orphans.map((o) => `<li><a href="#${encodeURIComponent(o.id)}" data-id="${esc(o.id)}">${esc(o.id)}</a> <span class="fm-count">${esc(o.field)}</span></li>`).join("")}</ul>
    ${cov.unstructured.length ? `<h3>Relational text not parsed</h3><ul>${cov.unstructured.map((u) => `<li><code>${esc(u.file)}</code> ${esc(u.field)}: ${esc(u.value)}</li>`).join("")}</ul>` : ""}`;
  $("fm-gaps").querySelectorAll("a[data-id]").forEach((a) => a.addEventListener("click", (ev) => {
    ev.preventDefault();
    const n = state.byId.get(a.dataset.id);
    state.matches = new Set([n.id]);
    select(n, true);
    $("fullmap").scrollIntoView({ behavior: "smooth" });
  }));
}

function renderLegend() {
  const kinds = [["circle", "card, dead-end, crosslink, meaning, field"], ["square", "program, test, idea"], ["diamond", "dial, atlas link"]];
  $("fm-legend").innerHTML = `<h2>Edges</h2><ul>${CLASS_ORDER.map((k) => `<li><span class="swatch${k === "provenance" ? " dashed" : ""}" style="color:${CLASS_COLOR[k]}"></span>${k}${k === "constraint" ? " (ends in a bar)" : ""}</li>`).join("")}</ul>
    <h2 style="margin-top:0.5rem">Nodes</h2><ul>${kinds.map(([s, t]) => `<li>${s}: ${t}</li>`).join("")}
    <li>colour: field</li><li>red ring: killed or failed</li><li>grey ring: no edge</li></ul>`;
}

// ---------- search ----------
function bindSearch() {
  const input = $("fm-search");
  const list = $("fm-results");
  const run = () => {
    const q = input.value.trim().toLowerCase();
    if (!q) { state.matches = new Set(); list.hidden = true; computeVisible(); draw(); return; }
    const hits = state.nodes.filter((n) => n.id.toLowerCase().includes(q) || (n.name || "").toLowerCase().includes(q)).slice(0, 40);
    state.matches = new Set(hits.map((n) => n.id));
    list.innerHTML = hits.slice(0, 12).map((n) => `<li data-id="${esc(n.id)}">${esc(n.name)} <small>${esc(n.kind)} · ${esc(n.id)}</small></li>`).join("") || `<li>No match.</li>`;
    list.hidden = false;
    list.querySelectorAll("li[data-id]").forEach((li) => li.addEventListener("mousedown", (ev) => {
      ev.preventDefault();
      list.hidden = true;
      select(state.byId.get(li.dataset.id), true);
    }));
    computeVisible();
    draw();
  };
  input.addEventListener("input", run);
  input.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") {
      const first = list.querySelector("li[data-id]");
      if (first) { list.hidden = true; select(state.byId.get(first.dataset.id), true); }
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

function bindPointer() {
  let drag = null;
  canvas.addEventListener("pointerdown", (ev) => {
    const rect = canvas.getBoundingClientRect();
    const sx = ev.clientX - rect.left, sy = ev.clientY - rect.top;
    const n = nodeAt(sx, sy);
    drag = { n, sx, sy, tx: state.view.tx, ty: state.view.ty, moved: false };
    canvas.setPointerCapture(ev.pointerId);
    canvas.classList.add("dragging");
  });
  canvas.addEventListener("pointermove", (ev) => {
    const rect = canvas.getBoundingClientRect();
    const sx = ev.clientX - rect.left, sy = ev.clientY - rect.top;
    if (!drag) {
      const n = nodeAt(sx, sy);
      canvas.title = n ? `${n.id} · ${n.kind} · ${n.field}${n.label ? " · " + n.label : ""}` : "";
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
  canvas.addEventListener("pointerup", () => {
    canvas.classList.remove("dragging");
    if (drag && !drag.moved) select(drag.n, false);
    drag = null;
  });
  canvas.addEventListener("dblclick", (ev) => {
    const rect = canvas.getBoundingClientRect();
    const n = nodeAt(ev.clientX - rect.left, ev.clientY - rect.top);
    if (n) window.open(pageFor(n), n.page ? "_self" : "_blank", "noopener");
  });
  canvas.addEventListener("wheel", (ev) => {
    ev.preventDefault();
    const rect = canvas.getBoundingClientRect();
    const sx = ev.clientX - rect.left, sy = ev.clientY - rect.top;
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
    $("fm-status").textContent = `The full map failed to load. ${err.message}`;
    return;
  }
  renderFilters();
  renderLegend();
  renderGaps();
  bindSearch();
  bindPointer();
  $("fm-hide-loose").addEventListener("change", (e) => { state.hideLoose = e.target.checked; refresh(); });
  $("fm-cluster").addEventListener("change", (e) => { state.cluster = e.target.checked; refresh(); });
  $("fm-reheat").addEventListener("click", () => { state.alpha = 1; start(); });
  $("fm-fit").addEventListener("click", fit);
  window.addEventListener("resize", resize);
  computeVisible();
  resize();
  for (let i = 0; i < 120; i++) step();
  fit();
  start();
  const hashId = decodeURIComponent((location.hash || "").slice(1));
  if (hashId && state.byId.has(hashId)) {
    state.matches = new Set([hashId]);
    select(state.byId.get(hashId), true);
  }
}

main();
