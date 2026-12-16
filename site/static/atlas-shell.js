/* Atlas presentation. Status colours and copy only. The engine stays in site/engine/. */
import { formatNumber, pill as markPill } from "./views.js";

const STATUS_CHAR = { PASS: "P", WEAK: "W", OPEN: "O", CONTESTED: "C", FAIL: "F", BLOCKED: "B" };
const CHAR_STATUS = { P: "PASS", W: "WEAK", O: "OPEN", C: "CONTESTED", F: "FAIL", B: "BLOCKED" };
const RANK = { PASS: 0, OPEN: 1, WEAK: 2, CONTESTED: 3, FAIL: 4, BLOCKED: 5 };
const REGION_OF = { PASS: "ok", WEAK: "weak", OPEN: "open", CONTESTED: "contested", FAIL: "fail", BLOCKED: "blocked" };
const REGION_VAR = {
  ok: "--status-pass",
  weak: "--status-weak",
  open: "--status-open",
  contested: "--status-contested",
  fail: "--status-fail",
  blocked: "--status-blocked",
};
// White page: green works, amber works weakly, light red disputed, black breaks,
// mid grey cut off by an earlier break, light grey not settled yet. The page CSS repaints
// these through classes, so dark mode follows the theme; these are the fallbacks.
const REGION_FALLBACK = {
  ok: "#00a05a",
  weak: "#ffb400",
  open: "#dfe2e6",
  contested: "#f6b8b3",
  fail: "#111111",
  blocked: "#9aa0a8",
};
// Plain words first; the stored status code stays beside them, small.
const STATUS_WORDS = {
  PASS: "Works",
  WEAK: "Works, weakly",
  OPEN: "Not settled yet",
  CONTESTED: "Disputed",
  FAIL: "Breaks",
  BLOCKED: "Cut off",
};

function statusWords(status) {
  return STATUS_WORDS[status] || (status ? String(status) : "No status");
}

function cssVar(name, fallback) {
  if (typeof document !== "undefined") {
    const node = document.body || document.documentElement;
    if (node && typeof getComputedStyle === "function") {
      const value = getComputedStyle(node).getPropertyValue(name).trim();
      if (value) return value;
    }
  }
  return fallback;
}

function regionColor(region) {
  const key = REGION_VAR[region];
  return (key && cssVar(key, "")) || REGION_FALLBACK[region] || "#9aa0a8";
}

const LEGEND_KEY = "toeatlas.legend.dismissed.v1";

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function svgEl(name) {
  return document.createElementNS("http://www.w3.org/2000/svg", name);
}

function worstStatus(statuses) {
  let worst = "PASS";
  let rank = -1;
  (statuses || []).forEach((status) => {
    if (!status) return;
    const next = RANK[status] ?? -1;
    if (next > rank) { rank = next; worst = status; }
  });
  return worst;
}

function nearest(values, target) {
  let best = 0;
  let err = Infinity;
  values.forEach((value, index) => {
    const d = Math.abs(Number(value) - Number(target));
    if (d < err) { err = d; best = index; }
  });
  return best;
}

function readPreview() {
  const node = document.getElementById("preview");
  if (!node || !node.textContent) return null;
  try {
    const data = JSON.parse(node.textContent);
    if (!data || !data.maps || !data.stages) return null;
    return data;
  } catch (err) {
    return null;
  }
}

function cellStatus(cell, stageId, featured) {
  if (stageId && cell.stageStatus && cell.stageStatus[stageId]) return cell.stageStatus[stageId];
  const ids = featured && featured.length ? featured : Object.keys(cell.stageStatus || {});
  return worstStatus(ids.map((id) => cell.stageStatus && cell.stageStatus[id]));
}

function gridFromPreview(preview, xId, yId, stageId) {
  if (!preview || !preview.maps) return null;
  let stored = null;
  let swap = false;
  for (const map of preview.maps) {
    if (map.x.id === xId && map.y.id === yId) { stored = map; break; }
    if (map.x.id === yId && map.y.id === xId) { stored = map; swap = true; }
  }
  if (!stored) return null;
  const nx = stored.x.values.length;
  const ny = stored.y.values.length;
  const stageIds = stored.stageIds;
  const stride = stageIds.length;
  const cells = [];
  for (let j = 0; j < ny; j++) {
    for (let i = 0; i < nx; i++) {
      const k = j * nx + i;
      const stageStatus = {};
      stageIds.forEach((id, s) => {
        stageStatus[id] = CHAR_STATUS[stored.codes[k * stride + s]] || null;
      });
      const displayI = swap ? j : i;
      const displayJ = swap ? i : j;
      const x = swap ? stored.y.values[j] : stored.x.values[i];
      const y = swap ? stored.x.values[i] : stored.y.values[j];
      const status = cellStatus({ stageStatus }, stageId, preview.featured);
      cells.push({
        i: displayI,
        j: displayJ,
        x,
        y,
        stageStatus,
        status,
        region: REGION_OF[status] || "blocked",
      });
    }
  }
  const xMeta = swap ? stored.y : stored.x;
  const yMeta = swap ? stored.x : stored.y;
  const ours = stored.ours || {};
  return {
    x: xMeta,
    y: yMeta,
    ours: swap ? { x: ours.y, y: ours.x, on_plane: ours.on_plane } : ours,
    cells,
    sample: xMeta.values.length + "×" + yMeta.values.length,
    lockedSample: true,
  };
}

function packEngineStrip(strip) {
  const stageIds = strip.points && strip.points[0] ? Object.keys(strip.points[0].stages) : [];
  let codes = "";
  (strip.points || []).forEach((point) => {
    stageIds.forEach((id) => {
      codes += STATUS_CHAR[point.stages[id]] || "?";
    });
  });
  const switches = [];
  stageIds.forEach((stageId) => {
    if (stageId === "s00.rules") return;
    ((strip.switches && strip.switches[stageId]) || []).forEach((sw) => {
      switches.push({
        stage: stageId,
        from: sw.from,
        to: sw.to,
        was: sw.was,
        now: sw.now,
        links: [],
      });
    });
  });
  return {
    id: strip.id,
    symbol: strip.symbol || "",
    scale: strip.scale,
    values: strip.values,
    ours: strip.ours,
    stageIds,
    codes,
    switches,
  };
}

const LINK_LABEL_RANK = {
  DERIVED: 0,
  "DERIVED-UNDER-ASSUMPTION": 1,
  IMPORTED: 2,
  ASSUMED: 3,
  CONJECTURE: 4,
  CONTESTED: 5,
};

function coverageOf(status) {
  return (status === "OPEN" || status === "CONTESTED" || !status) ? "open" : "locked";
}

function dominantLabel(stage) {
  const links = (stage && stage.links) || [];
  let worst = null;
  let worstRank = -1;
  links.forEach((link) => {
    const label = link && link.label;
    if (!label) return;
    const rank = Object.prototype.hasOwnProperty.call(LINK_LABEL_RANK, label) ? LINK_LABEL_RANK[label] : 6;
    if (rank > worstRank) {
      worstRank = rank;
      worst = label;
    }
  });
  return worst;
}

function paintSpine(root, stages, opts) {
  if (!root) return;
  const selected = opts && opts.selectedId;
  const onSelect = (opts && opts.onSelect) || function () {};
  root.innerHTML = "";
  const heading = document.createElement("p");
  heading.className = "spine-heading";
  heading.textContent = (opts && opts.heading) || "Stages";
  root.appendChild(heading);
  const list = document.createElement("ol");
  list.className = "spine-list";
  (stages || []).forEach((stage) => {
    const li = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "spine-node";
    button.dataset.status = stage.status || "";
    button.dataset.coverage = coverageOf(stage.status);
    button.setAttribute("aria-pressed", selected === stage.id ? "true" : "false");
    const label = dominantLabel(stage);
    const pill = label
      ? (window.AtlasMarks && window.AtlasMarks.MARKS[label] ? window.AtlasMarks.html(label, { code: false }) : markPill(label))
      : '<span class="spine-no-pill">No stored link label</span>';
    button.title = statusWords(stage.status) + (stage.status ? " (" + stage.status + ")" : "") + ". Tap to colour the map by this step and open its records.";
    button.innerHTML =
      '<i class="spine-dot" aria-hidden="true"></i>' +
      '<span class="spine-name">' + escapeHtml(stage.name || stage.id) + "</span>" +
      '<span class="spine-status">' + escapeHtml(stage.status ? statusWords(stage.status) : "—") +
      (stage.status ? ' <code class="st-code">' + escapeHtml(stage.status) + "</code>" : "") + "</span>" +
      pill;
    button.addEventListener("click", function () { onSelect(stage.id); });
    li.appendChild(button);
    list.appendChild(li);
  });
  root.appendChild(list);
}

function paintAxes(root, dials, xId, yId, onX, onY) {
  if (!root) return;
  root.innerHTML = "";
  root.appendChild(axisSelect("Across", "pg-axis-x", dials, xId, onX));
  root.appendChild(axisSelect("Up", "pg-axis-y", dials, yId, onY));
}

function axisSelect(caption, id, dials, value, onChange) {
  const label = document.createElement("label");
  label.className = "pg-axis";
  const span = document.createElement("span");
  span.textContent = caption;
  label.appendChild(span);
  const select = document.createElement("select");
  select.id = id;
  (dials || []).forEach((dial) => {
    const option = document.createElement("option");
    option.value = dial.id;
    option.textContent = dial.symbol ? dial.label + " (" + dial.symbol + ")" : dial.label;
    if (dial.id === value) option.selected = true;
    select.appendChild(option);
  });
  select.addEventListener("change", function () { onChange(select.value); });
  label.appendChild(select);
  return label;
}

function paintMap(host, grid, opts) {
  if (!host) return;
  host.innerHTML = "";
  const readout = opts && opts.readout;
  const onPick = (opts && opts.onPick) || function () {};
  const onHover = (opts && opts.onHover) || function () {};
  if (!grid || !grid.cells || !grid.cells.length) {
    if (readout) readout.textContent = "The map appears when the locked sample or a live sample is ready.";
    return;
  }
  const frame = document.createElement("div");
  frame.className = "map-frame";
  const svg = svgEl("svg");
  svg.setAttribute("viewBox", "0 0 640 560");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Possible universes. Each square is one setting of the two dials on the axes. Green works, amber works weakly, light red is disputed, black breaks, grey is cut off by an earlier break, light grey is not settled yet. The red ring marks our universe when the other dials are at ours. Colour is stage status under the locked rules, not a prediction.");
  svg.classList.add("map-svg");
  const padL = 74;
  const padB = 34;
  const padT = 10;
  const padR = 10;
  const W = 640;
  const H = 560;
  const pw = W - padL - padR;
  const ph = H - padT - padB;
  const xs = grid.x.values;
  const ys = grid.y.values;
  const nx = xs.length;
  const ny = ys.length;
  const cw = pw / nx;
  const ch = ph / ny;
  const pos = (i, j) => [padL + i * cw, padT + (ny - 1 - j) * ch];
  const byKey = new Map();
  grid.cells.forEach((cell) => { byKey.set(cell.i + "," + cell.j, cell); });
  grid.cells.forEach((cell) => {
    const [x, y] = pos(cell.i, cell.j);
    const rect = svgEl("rect");
    rect.setAttribute("x", x);
    rect.setAttribute("y", y);
    rect.setAttribute("width", cw + 0.35);
    rect.setAttribute("height", ch + 0.35);
    rect.setAttribute("fill", regionColor(cell.region));
    rect.setAttribute("class", "cell r-" + (cell.region || "blocked"));
    svg.appendChild(rect);
  });
  const edge = svgEl("rect");
  edge.setAttribute("x", padL);
  edge.setAttribute("y", padT);
  edge.setAttribute("width", pw);
  edge.setAttribute("height", ph);
  edge.setAttribute("fill", "none");
  edge.setAttribute("class", "map-edge");
  svg.appendChild(edge);
  if (grid.ours && grid.ours.on_plane) {
    const xi = nearest(xs, grid.ours.x);
    const yi = nearest(ys, grid.ours.y);
    const [x, y] = pos(xi, yi);
    const cx = x + cw / 2;
    const cy = y + ch / 2;
    const r = Math.max(8, Math.min(cw, ch) * 0.8);
    const halo = svgEl("circle");
    halo.setAttribute("cx", cx);
    halo.setAttribute("cy", cy);
    halo.setAttribute("r", String(r));
    halo.setAttribute("fill", "none");
    halo.setAttribute("stroke", cssVar("--bg", "#fff"));
    halo.setAttribute("stroke-width", "6");
    halo.setAttribute("class", "ours-halo");
    svg.appendChild(halo);
    const ring = svgEl("circle");
    ring.setAttribute("cx", cx);
    ring.setAttribute("cy", cy);
    ring.setAttribute("r", String(r));
    ring.setAttribute("fill", "none");
    ring.setAttribute("stroke", cssVar("--ours-ring", "#e6261f"));
    ring.setAttribute("stroke-width", "3");
    ring.setAttribute("class", "ours-ring");
    svg.appendChild(ring);
    const label = svgEl("text");
    const right = cx + r + 52 < padL + pw;
    label.setAttribute("x", right ? cx + r + 6 : cx - r - 6);
    label.setAttribute("y", cy + 5);
    label.setAttribute("text-anchor", right ? "start" : "end");
    label.setAttribute("fill", cssVar("--ink", "#111"));
    label.setAttribute("font-size", "15");
    label.setAttribute("font-weight", "800");
    label.setAttribute("class", "ours-label");
    label.textContent = "ours";
    svg.appendChild(label);
  }
  const axisInk = cssVar("--mute", "#5b616b");
  const axisText = function (x, y, text, anchor) {
    const node = svgEl("text");
    node.setAttribute("x", x);
    node.setAttribute("y", y);
    node.setAttribute("fill", axisInk);
    node.setAttribute("font-size", "13");
    node.setAttribute("class", "axis-text");
    if (anchor) node.setAttribute("text-anchor", anchor);
    node.textContent = text;
    svg.appendChild(node);
  };
  axisText(padL, H - 14, formatNumber(xs[0]));
  axisText(padL + pw, H - 14, formatNumber(xs[xs.length - 1]), "end");
  axisText(padL + pw / 2, H - 14, (grid.x.symbol || grid.x.id) + " →", "middle");
  axisText(padL - 6, padT + ph, formatNumber(ys[0]), "end");
  axisText(padL - 6, padT + 12, formatNumber(ys[ys.length - 1]), "end");
  axisText(padL - 6, padT + ph / 2, (grid.y.symbol || grid.y.id) + " ↑", "end");
  frame.appendChild(svg);
  host.appendChild(frame);

  function cellAt(event) {
    const bounds = svg.getBoundingClientRect();
    if (!bounds.width || !bounds.height) return null;
    const px = ((event.clientX - bounds.left) / bounds.width) * W;
    const py = ((event.clientY - bounds.top) / bounds.height) * H;
    const i = Math.floor((px - padL) / cw);
    const j = ny - 1 - Math.floor((py - padT) / ch);
    return byKey.get(i + "," + j) || null;
  }

  const standing = (grid.lockedSample ? "Locked sample " : "Live sample ") + grid.sample +
    ". Point at a square to read it; tap it for the records. The red ring is ours when the other dials are at ours.";
  if (readout) readout.textContent = standing;

  svg.addEventListener("pointermove", function (event) {
    const cell = cellAt(event);
    if (!cell) return;
    onHover(cell);
    if (readout) {
      readout.textContent = (grid.x.symbol || grid.x.id) + " " + formatNumber(cell.x) +
        " · " + (grid.y.symbol || grid.y.id) + " " + formatNumber(cell.y) +
        " · " + (cell.status ? statusWords(cell.status) + " (" + cell.status + ")" : cell.region);
    }
  });
  svg.addEventListener("pointerleave", function () {
    if (readout) readout.textContent = standing;
  });
  svg.addEventListener("click", function (event) {
    const cell = cellAt(event);
    if (cell) onPick(cell);
  });
}

function focusIds(strip, stageId) {
  if (stageId && strip.stageIds.includes(stageId)) return [stageId];
  return strip.stageIds.filter((id) => id !== "s00.rules");
}

function barTitle(strip, stageId, stages) {
  const caveat = strip.caveat ||
    "Holds only while the other dials stay at the values on this board, under the locked atlas rules. A change of status is not a range that unconditionally breaks a stage.";
  const focus = focusIds(strip, stageId);
  const switches = (strip.switches || []).filter((sw) => focus.includes(sw.stage));
  const bits = [caveat];
  switches.slice(0, 3).forEach((sw) => {
    const name = stageName(stages, sw.stage);
    const labels = (sw.links || []).map((link) => link.id + " (" + link.label + ")").join(", ");
    bits.push(name + " " + sw.was + " → " + sw.now + (labels ? " · " + labels : "") + ".");
  });
  if (!switches.length) bits.push("In this sample, with the other dials held, no later stage changes status.");
  bits.push("Open the bar for the link label and the assumptions stored on it.");
  let text = bits.join(" ");
  if (text.length > 420) text = text.slice(0, 417) + "…";
  return text;
}

function paintStripBar(host, strip, stageId, stages, onOpen) {
  if (!host) return;
  host.innerHTML = "";
  if (!strip || !strip.values || !strip.values.length) return;
  const button = document.createElement("button");
  button.type = "button";
  button.className = "sens-bar";
  const n = strip.values.length;
  const stride = strip.stageIds.length;
  const focus = focusIds(strip, stageId);
  for (let i = 0; i < n; i++) {
    const statuses = focus.map((id) => {
      const s = strip.stageIds.indexOf(id);
      return CHAR_STATUS[strip.codes[i * stride + s]];
    });
    const seg = document.createElement("span");
    seg.className = "sens-seg r-" + (REGION_OF[worstStatus(statuses)] || "blocked");
    button.appendChild(seg);
  }
  const tick = document.createElement("span");
  tick.className = "sens-ours";
  tick.style.left = ((nearest(strip.values, strip.ours) + 0.5) / n * 100) + "%";
  tick.title = "ours";
  button.appendChild(tick);
  const title = barTitle(strip, stageId, stages);
  button.title = title;
  button.setAttribute("aria-label", title);
  button.addEventListener("click", function () { onOpen(strip); });
  host.appendChild(button);
}

function stageName(stages, id) {
  const found = (stages || []).find((stage) => stage.id === id);
  return found ? found.name : id;
}

function assumptionsFor(index, id) {
  if (!index || !index.links) return null;
  const link = index.links.find((item) => item.id === id);
  if (!link) return null;
  return link.assumptions || [];
}

function linkBlock(link, index) {
  const label = link.label || "—";
  const assumptions = assumptionsFor(index, link.id);
  let assume = "";
  if (assumptions === null) {
    assume = "<p class=\"quiet\">Assumptions are stored on the link. The index is not on this page yet.</p>";
  } else if (!assumptions.length) {
    assume = "<p class=\"quiet\">This link records no assumptions.</p>";
  } else {
    assume = "<p class=\"quiet\">Assumptions stored on this link:</p><ul class=\"assume\">" +
      assumptions.map((line) => "<li>" + escapeHtml(line) + "</li>").join("") + "</ul>";
  }
  const sourceLabels = (link.sources_display && link.sources_display.length)
    ? link.sources_display
    : (link.sources || []);
  const sources = sourceLabels.length
    ? "<p class=\"mono quiet\">" + escapeHtml(sourceLabels.join(", ")) + "</p>"
    : "";
  const status = link.was
    ? "<p class=\"mono\">" + escapeHtml(link.was) + " → " + escapeHtml(link.now || "") + "</p>"
    : (link.status ? "<p class=\"mono\">" + escapeHtml(link.status) + "</p>" : "");
  const reason = link.reason
    ? "<details class=\"link-fold\"><summary>Rule note</summary><p class=\"quiet\">" + escapeHtml(link.reason) + "</p></details>"
    : "";
  return "<div class=\"link-block\"><p>" + markPill(label) + " <code>" + escapeHtml(link.id) + "</code></p>" +
    status + assume + sources + reason + "</div>";
}

function openDrawer(title, html) {
  const dialog = document.getElementById("drawer");
  if (!dialog) return;
  const heading = dialog.querySelector("[data-drawer-title]");
  const body = dialog.querySelector("[data-drawer-body]");
  if (heading) heading.textContent = title || "";
  if (body) body.innerHTML = html || "";
  if (typeof dialog.showModal === "function" && !dialog.open) dialog.showModal();
  else dialog.setAttribute("open", "");
}

function initDrawer() {
  const dialog = document.getElementById("drawer");
  if (!dialog || dialog.dataset.bound) return;
  dialog.dataset.bound = "1";
  dialog.addEventListener("click", function (event) {
    if (event.target === dialog) dialog.close();
  });
  const close = dialog.querySelector("[data-drawer-close]");
  if (close) close.addEventListener("click", function () { dialog.close(); });
}

function openStageDrawer(stage, index) {
  const parts = [
    "<p class=\"drawer-status\" data-status=\"" + escapeHtml(stage.status || "") + "\"><i class=\"spine-dot\" aria-hidden=\"true\"></i>" + escapeHtml(statusWords(stage.status)) + " <code>" + escapeHtml(stage.status || "—") + "</code></p>",
    "<p class=\"quiet\">Status from the locked rules at the dials on the board. The line marks are the honesty labels stored on the links. A status is not a label. Opening this does not promote a link.</p>",
  ];
  (stage.links || []).forEach((link) => { parts.push(linkBlock(link, index)); });
  if (!stage.links || !stage.links.length) {
    parts.push("<p class=\"quiet\">This stage has no incoming link in the engine result.</p>");
  }
  openDrawer(stage.name || stage.id, parts.join(""));
}

function openCellDrawer(cell, ev, stageId, featured, index, axes) {
  const xLabel = (axes && axes.xLabel) || "x";
  const yLabel = (axes && axes.yLabel) || "y";
  const parts = [
    "<p class=\"mono\">" + escapeHtml(xLabel) + " " + escapeHtml(formatNumber(cell.x)) +
      " · " + escapeHtml(yLabel) + " " + escapeHtml(formatNumber(cell.y)) + "</p>",
    "<p class=\"quiet\">These two dials are the cell. The other dials stay at the values on the board. Status is the engine's, under those settings and the locked rules. It is not a prediction, and it does not promote a link.</p>",
  ];
  const ids = stageId ? [stageId] : (featured || []);
  const stages = (ev && ev.stages || []).filter((stage) => !ids.length || ids.indexOf(stage.id) >= 0);
  stages.forEach((stage) => {
    parts.push("<h3 class=\"drawer-h\" data-status=\"" + escapeHtml(stage.status || "") + "\"><i class=\"spine-dot\" aria-hidden=\"true\"></i>" + escapeHtml(stage.name) + " <span class=\"drawer-words\">" + escapeHtml(statusWords(stage.status)) + " <code>" + escapeHtml(stage.status) + "</code></span></h3>");
    (stage.links || []).forEach((link) => { parts.push(linkBlock(link, index)); });
  });
  openDrawer("This cell", parts.join(""));
}

function openDialDrawer(label, strip, index, stageId, stages) {
  const focus = focusIds(strip, stageId);
  const switches = (strip.switches || []).filter((sw) => focus.includes(sw.stage));
  const caveat = strip.caveat || ((strip.switches && strip.switches.length) || strip.stageIds
    ? "Holds only while the other dials stay at the values on this board, under the locked atlas rules. A change of status is not a range that unconditionally breaks a stage. The link keeps the honesty label and the assumptions stored on that link."
    : "");
  const parts = [
    strip.help ? "<p class=\"quiet\">" + escapeHtml(strip.help) + "</p>" : "",
  ];
  if (caveat) {
    parts.push("<p>" + escapeHtml(caveat) + "</p>");
    parts.push("<p class=\"quiet\">The bar samples this dial with the other dials held. A mark is where a later stage's reported status changes between neighbouring samples. It is not a range that unconditionally breaks a stage.</p>");
  }
  if (!switches.length) {
    parts.push("<p>In this sample, no later stage changes status.</p>");
  }
  switches.forEach((sw) => {
    parts.push("<h3 class=\"drawer-h\">" + escapeHtml(stageName(stages, sw.stage)) + "</h3>");
    parts.push("<p class=\"mono\">" + escapeHtml(sw.was || "—") + " → " + escapeHtml(sw.now || "—") +
      " · " + escapeHtml(formatNumber(sw.from)) + " … " + escapeHtml(formatNumber(sw.to)) + "</p>");
    if (sw.via === "upstream") {
      parts.push("<p class=\"quiet\">No link into this stage changed status between these samples. The stage can still change when a required earlier stage is FAIL or BLOCKED. The earlier links that changed are below, each with the label and assumptions stored on it.</p>");
    } else if (sw.links && sw.links.length) {
      parts.push("<p class=\"quiet\">Under these dials, these links changed status. Each keeps the label and assumptions stored on it.</p>");
    }
    (sw.links || []).forEach((link) => { parts.push(linkBlock(link, index)); });
    if (sw.via === "upstream" && sw.stageLinks && sw.stageLinks.length) {
      parts.push("<p class=\"quiet\">Links into this stage at the right-hand sample. Their stored labels did not have to change for the stage status to move.</p>");
      sw.stageLinks.forEach((link) => { parts.push(linkBlock(link, index)); });
    } else if (!sw.links || !sw.links.length) {
      parts.push("<p class=\"quiet\">Links recorded into this stage:</p>");
      (sw.stageLinks || []).forEach((link) => { parts.push(linkBlock(link, index)); });
    }
  });
  openDrawer(label || "This dial", parts.join(""));
}

function paintLinked(root, index, stageId, stageNameText, onOpen) {
  if (!root) return;
  root.innerHTML = "";
  if (!stageId) {
    root.hidden = true;
    return;
  }
  root.hidden = false;
  const heading = document.createElement("h2");
  heading.className = "linked-heading";
  heading.textContent = "Linked records";
  root.appendChild(heading);
  const note = document.createElement("p");
  note.className = "quiet";
  note.textContent = (stageNameText || "This stage") + ". These are the atlas links that name the stage. Their labels are the stored records.";
  root.appendChild(note);
  const list = document.createElement("div");
  list.className = "linked-list";
  const links = ((index && index.links) || []).filter((link) => link.from === stageId || link.to === stageId);
  if (!index) {
    const wait = document.createElement("p");
    wait.className = "quiet";
    wait.textContent = "The link list loads with the index.";
    root.appendChild(wait);
    return;
  }
  if (!links.length) {
    const empty = document.createElement("p");
    empty.className = "quiet";
    empty.textContent = "No atlas link names this stage.";
    root.appendChild(empty);
    return;
  }
  links.forEach((link) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "linked-chip";
    button.innerHTML = markPill(link.label) + ' <code>' + escapeHtml(link.id) + "</code>";
    button.addEventListener("click", function () { onOpen(link); });
    list.appendChild(button);
  });
  root.appendChild(list);
}

function openLinkDrawer(link, index) {
  const parts = [
    "<p>" + markPill(link.label) + "</p>",
    "<p class=\"quiet\">Label stored on the link. The map does not change it.</p>",
    "<p class=\"mono\">" + escapeHtml(link.from_name || link.from || "") + " → " + escapeHtml(link.to_name || link.to || "") + "</p>",
    linkBlock(link, index),
    '<p><a href="registry.html#link/' + encodeURIComponent(link.id) + '">Open the full record</a></p>',
  ];
  openDrawer(link.id, parts.join(""));
}

function initLegend() {
  const el = document.getElementById("first-legend");
  if (!el || el.dataset.bound) return;
  el.dataset.bound = "1";
  // Folded by default on the white page; it opens again only if the visitor left it open.
  let kept = false;
  try { kept = window.localStorage.getItem(LEGEND_KEY) === "0"; } catch (err) { kept = false; }
  el.open = kept;
  el.addEventListener("toggle", function () {
    try { window.localStorage.setItem(LEGEND_KEY, el.open ? "0" : "1"); } catch (err) { /* session only */ }
  });
}

function stripById(strips, paramName) {
  const id = paramName === "cosmological-constant" ? "cosmological_constant" : paramName;
  return (strips || []).find((strip) => strip.id === id) || null;
}

export {
  readPreview,
  gridFromPreview,
  packEngineStrip,
  paintSpine,
  paintAxes,
  paintMap,
  paintStripBar,
  paintLinked,
  openStageDrawer,
  openCellDrawer,
  openDialDrawer,
  openLinkDrawer,
  openDrawer,
  initDrawer,
  initLegend,
  stripById,
  escapeHtml,
  dominantLabel,
  coverageOf,
  regionColor,
  statusWords,
};
