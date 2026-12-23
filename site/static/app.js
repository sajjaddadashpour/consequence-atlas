/* TOE Consequences Atlas, "All cards" page (registry.html). Find any card and read it in plain English.
   No framework. A row shows the plain summary first, then the name and the confidence mark; tapping it
   opens the full plain-English block in place, with the stored record smaller below. */
(function () {
  "use strict";

  const LABEL_ORDER = [
    "ESTABLISHED", "MAINSTREAM-HYPOTHESIS", "CONJECTURE", "ANALOGY-ONLY",
    "REPRODUCED", "DIFFERS", "ROBUST",
    "KNOWN-MECHANISM", "NOVEL-CANDIDATE", "FAILED", "DEAD-END",
    "INERT-BY-CONSTRUCTION", "DERIVED", "DERIVED-UNDER-ASSUMPTION",
    "IMPORTED", "ASSUMED", "CONTESTED"
  ];
  const PAGE = 40;
  const TYPE_ORDER = ["link", "crosslink", "card"];

  const state = {
    index: null,
    items: [],
    selected: null,
    shown: PAGE,
  };

  const $ = (id) => document.getElementById(id);

  // Confidence mark (line + plain words + label code) from marks.js, which site/build.py writes.
  function mark(label, opts) {
    if (window.AtlasMarks) return window.AtlasMarks.html(label, opts);
    return '<span class="pill"><span class="mark-code">' + escapeHtml(label || "") + "</span></span>";
  }

  // Gardener mark, beside the label mark. Built from item.confirmed_badge (site/build.py, team names from TEAMS.yaml).
  // b.mark says how it was checked (Proved, Sourced, Modelled by us); without it the kind was not recorded.
  function confirmBadge(item) {
    const b = item && item.confirmed_badge;
    if (b && b.team) {
      return '<span class="confirm yes">' + (b.mark ? "<b>" + escapeHtml(b.mark) + "</b> · checked by " : "Checked by ") + escapeHtml(b.team) +
        (b.date ? ' <time datetime="' + escapeHtml(b.date) + '">' + escapeHtml(b.date) + "</time>" : "") +
        (b.checked && b.checked.length ? ": " + escapeHtml(b.checked.join(", ")) : "") + "</span>";
    }
    return '<span class="confirm">Not checked yet</span>';
  }

  function markWords(label) {
    return window.AtlasMarks ? window.AtlasMarks.words(label) : String(label || "");
  }

  function fmtNum(value) {
    if (value === null || value === undefined || value === "") return "—";
    if (typeof value === "number") {
      if (!Number.isFinite(value)) return String(value);
      const abs = Math.abs(value);
      if (abs !== 0 && (abs < 1e-3 || abs >= 1e4)) return value.toExponential(3);
      return Number.isInteger(value) ? String(value) : String(Math.round(value * 1e6) / 1e6);
    }
    return String(value);
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function safeUrl(u) {
    return /^https:\/\/github\.com\//.test(u || "") ? u : "#";
  }

  function cap(text) {
    text = String(text || "");
    return text ? text.charAt(0).toUpperCase() + text.slice(1) : "";
  }

  function topicOf(item) {
    if (item.type === "link" || item.type === "crosslink") return item.topic || (item.from + " → " + item.to);
    return item.factor || item.family || "";
  }

  // The name of a record in words: the display name, the two stages of a link, or the two fields of a cross-field link.
  function nameOf(item) {
    if (item.display_name) return item.display_name;
    if (item.type === "link") return "From " + (item.from_name || item.from) + " to " + (item.to_name || item.to);
    if (item.type === "crosslink") {
      if (item.a_field && item.b_field) return item.a_field === item.b_field ? cap(item.a_field) : cap(item.a_field) + " and " + item.b_field;
      return topicOf(item) || item.id;
    }
    return item.id;
  }

  function kindWords(item) {
    if (item.type === "crosslink") return "Cross-field link";
    if (item.type === "link") return "Step of the chain";
    return item.kind === "dead-end" ? "Abandoned experiment" : "Experiment card";
  }

  function recordView(item) {
    if (item.type === "link") return "link";
    if (item.type === "crosslink") return "crosslink";
    return "card";
  }

  function parseHash() {
    const raw = (location.hash || "#top").replace(/^#/, "");
    const [path, query] = raw.split("?");
    const params = new URLSearchParams(query || "");
    if (path.startsWith("card/")) return { view: "card", id: decodeURIComponent(path.slice(5)), params };
    if (path.startsWith("link/")) return { view: "link", id: decodeURIComponent(path.slice(5)), params };
    if (path.startsWith("crosslink/")) return { view: "crosslink", id: decodeURIComponent(path.slice(10)), params };
    if (path === "browse" || path === "labels" || path === "contribute" || path === "top" || path === "") {
      return { view: path || "top", id: null, params };
    }
    return { view: "browse", id: null, params };
  }

  function writeHash(view, id, params, replace) {
    let path = view;
    if (view === "card" || view === "link" || view === "crosslink") path = view + "/" + encodeURIComponent(id);
    const q = params && String(params);
    const hash = "#" + path + (q ? "?" + q : "");
    if (replace) history.replaceState(null, "", hash);
    else if (location.hash !== hash) location.hash = hash;
  }

  function filterParams() {
    const params = new URLSearchParams();
    const q = $("q").value.trim();
    const kind = $("kind").value;
    const label = $("label").value;
    const topic = $("topic").value;
    const stage = $("stage").value;
    const engine = $("engine").value;
    const plain = $("plain") ? $("plain").value : "";
    const sort = $("sort").value;
    if (plain) params.set("plain", plain);
    if (q) params.set("q", q);
    if (kind) params.set("kind", kind);
    if (label) params.set("label", label);
    if (topic) params.set("topic", topic);
    if (stage) params.set("stage", stage);
    if (engine) params.set("engine", engine);
    if (sort && sort !== "plain") params.set("sort", sort);
    return params;
  }

  function applyParams(params) {
    $("q").value = params.get("q") || "";
    $("kind").value = params.get("kind") || "";
    $("label").value = params.get("label") || "";
    $("topic").value = params.get("topic") || "";
    if ($("stage")) $("stage").value = params.get("stage") || "";
    if ($("engine")) $("engine").value = params.get("engine") || "";
    if ($("plain")) $("plain").value = params.get("plain") || "";
    $("sort").value = params.get("sort") || "plain";
    // Open "More filters" when one of the filters inside it is set, so a shared address shows why the list is short.
    const more = document.querySelector(".more-filters");
    if (more && ["topic", "stage", "engine", "plain"].some(function (k) { return params.get(k); })) more.open = true;
  }

  function matches(item, q, kind, label, topic, stage, engine, plain) {
    if (kind && item.kind !== kind) return false;
    if (plain === "has" && !item.plain) return false;
    if (plain === "missing" && item.plain) return false;
    if (label && item.label !== label) return false;
    if (topic && topicOf(item) !== topic) return false;
    if (stage) {
      if (item.type !== "link") return false;
      if (item.from !== stage && item.to !== stage) return false;
    }
    if (engine) {
      if (item.type === "link" || item.type === "crosslink") return false;
      if (item.engine !== engine) return false;
    }
    if (!q) return true;
    if (!item._hay) {
      item._hay = [
        item.id, item.label, markWords(item.label), item.kind, kindWords(item), item.path, item.notes,
        item.author, item.engine, item.family, item.factor, item.measure,
        item.from, item.to, item.from_name, item.to_name, item.condition,
        item.a_field, item.b_field, item.a_pattern, item.b_pattern, item.connection,
        item.support, item.claim, item.breaks_if, item.proposed_by,
        item.status, item.dead_end_reason, (item.sources || []).join(" "),
        (item.assumptions || []).join(" "), (item.parents || []).join(" "),
        (item.model_refs || []).join(" "),
        item.summary, item.display_name, nameOf(item), plainText(item),
      ].join(" ").toLowerCase();
    }
    return item._hay.includes(q);
  }

  function plainText(item) {
    const p = item.plain;
    if (!p) return "";
    return [p.summary, p.says, p.evidence, p.result, p.would_change_mind, p.why_matters].join(" ");
  }

  function sortItems(items, sort) {
    const copy = items.slice();
    copy.sort(function (a, b) {
      if (sort === "label") {
        const da = LABEL_ORDER.indexOf(a.label);
        const db = LABEL_ORDER.indexOf(b.label);
        if (da !== db) return (da < 0 ? 99 : da) - (db < 0 ? 99 : db);
      } else if (sort === "topic") {
        const cmp = topicOf(a).localeCompare(topicOf(b));
        if (cmp) return cmp;
      } else if (sort === "z") {
        const za = Math.abs((a.result && a.result.z) || 0);
        const zb = Math.abs((b.result && b.result.z) || 0);
        if (za !== zb) return zb - za;
      } else if (sort === "plain") {
        // Default: cards with a plain-English text first, the steps of the chain before the rest.
        const pa = a.plain ? 0 : 1, pb = b.plain ? 0 : 1;
        if (pa !== pb) return pa - pb;
        const ta = TYPE_ORDER.indexOf(a.type), tb = TYPE_ORDER.indexOf(b.type);
        if (ta !== tb) return ta - tb;
      }
      return String(a.id).localeCompare(String(b.id));
    });
    return copy;
  }

  function isSelected(item) {
    return !!state.selected && state.selected.id === item.id && state.selected.type === item.type;
  }

  function currentFiltered() {
    const q = $("q").value.trim().toLowerCase();
    const kind = $("kind").value;
    const label = $("label").value;
    const topic = $("topic").value;
    const stage = $("stage") ? $("stage").value : "";
    const engine = $("engine") ? $("engine").value : "";
    const plain = $("plain") ? $("plain").value : "";
    return sortItems(
      state.items.filter(function (item) { return matches(item, q, kind, label, topic, stage, engine, plain); }),
      $("sort").value
    );
  }

  function rowHtml(item) {
    const name = nameOf(item);
    const lead = item.summary
      ? '<span class="row-sum">' + escapeHtml(item.summary) + "</span>"
      : '<span class="row-sum">' + escapeHtml(name) + '</span><span class="row-none">Plain-English summary not written yet</span>';
    return lead +
      '<span class="row-meta">' + mark(item.label) + confirmBadge(item) +
      '<span class="row-kind">' + escapeHtml(kindWords(item)) + (item.legacy ? " · legacy" : "") + "</span>" +
      (item.summary ? '<span class="row-name">' + escapeHtml(name) + "</span>" : "") +
      "</span>";
  }

  function renderList() {
    if (!state.index) return;
    const filtered = currentFiltered();
    const total = state.items.length;
    if (state.selected) {
      const at = filtered.findIndex(isSelected);
      if (at >= state.shown) state.shown = Math.ceil((at + 1) / PAGE) * PAGE;
    }
    const visible = filtered.slice(0, state.shown);
    $("status").textContent = filtered.length === total
      ? total.toLocaleString("en") + " cards. Tap one to read it."
      : filtered.length.toLocaleString("en") + " of " + total.toLocaleString("en") + " cards match.";

    const frag = document.createDocumentFragment();
    visible.forEach(function (item) {
      const li = document.createElement("li");
      li.className = "item";
      const open = isSelected(item);
      if (open) li.classList.add("open");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "row";
      btn.dataset.type = item.type;
      btn.dataset.id = item.id;
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) btn.setAttribute("aria-current", "true");
      btn.innerHTML = rowHtml(item);
      btn.addEventListener("click", function () {
        if (isSelected(item)) writeHash("browse", null, filterParams());
        else writeHash(recordView(item), item.id, filterParams());
      });
      li.appendChild(btn);
      if (open) {
        const block = document.createElement("div");
        block.className = "card-open";
        block.id = "detail";
        block.innerHTML = renderRecord(item);
        li.appendChild(block);
      }
      frag.appendChild(li);
    });
    const results = $("results");
    results.innerHTML = "";
    results.appendChild(frag);
    if (!filtered.length) {
      results.innerHTML = '<li class="item empty">No cards match. Try fewer words, or clear a filter.</li>';
    }
    const more = $("more");
    const left = filtered.length - visible.length;
    more.hidden = left <= 0;
    more.textContent = "Show " + Math.min(PAGE, left) + " more (" + left.toLocaleString("en") + " left)";
  }

  function row(label, valueHtml) {
    if (valueHtml === null || valueHtml === undefined || valueHtml === "") return "";
    return "<tr><th>" + escapeHtml(label) + "</th><td>" + valueHtml + "</td></tr>";
  }

  function textRow(label, value) {
    if (value === null || value === undefined || value === "" || (Array.isArray(value) && !value.length)) return "";
    if (Array.isArray(value)) return row(label, escapeHtml(value.join(", ")));
    if (typeof value === "object") return row(label, "<code>" + escapeHtml(JSON.stringify(value)) + "</code>");
    return row(label, escapeHtml(String(value)));
  }

  function linkToItem(type, id) {
    const prefix = type === "link" ? "link/" : type === "crosslink" ? "crosslink/" : "card/";
    const href = "#" + prefix + encodeURIComponent(id);
    return '<a href="' + href + '"><code>' + escapeHtml(id) + "</code></a>";
  }

  function prototypeMentions(notes) {
    if (!notes) return [];
    var found = [];
    var re = /F1 local verdict:?\s*([A-Z][A-Z-]*)/g;
    var match;
    while ((match = re.exec(notes))) {
      if (found.indexOf(match[1]) < 0) found.push(match[1]);
    }
    return found;
  }

  function prototypeCallout(item) {
    var mentions = prototypeMentions(item.notes);
    if (!mentions.length) return "";
    return '<p class="prototype-check">unsigned prototype check, not a label. The notes mention ' +
      escapeHtml(mentions.join(", ")) +
      ". The label on this card is " + escapeHtml(item.label) + ", the value stored in the card file.</p>";
  }

  // Full stored fields, folded under "Every stored field". Kept close to the files.
  function renderCard(item) {
    const result = item.result || {};
    const lock = item.lock || {};
    const novelty = item.novelty || {};
    const parents = (item.parents || []).map(function (id) { return linkToItem("card", id); }).join(", ");
    return (
      '<table class="kv"><tbody>' +
      textRow("Author", item.author) +
      textRow("Engine", item.engine + (item.engine_version ? " " + item.engine_version : "")) +
      textRow("Family", item.family) +
      textRow("Changed factor", item.factor) +
      textRow("Measure", item.measure + (item.direction ? " · " + item.direction : "")) +
      textRow("Sizes", item.sizes) +
      textRow("Steps", item.steps) +
      textRow("Seeds", item.n_seeds) +
      textRow("Extra measures", item.extra_measures) +
      textRow("Start", item.start) +
      textRow("Settings", item.settings) +
      textRow("Null settings", item.null_settings) +
      row("Lock hash", lock.hash ? "<code>" + escapeHtml(lock.hash) + "</code>" : "—") +
      textRow("Lock time", lock.server_timestamp) +
      textRow("Gate", item.gate ? JSON.stringify(item.gate) : "none") +
      textRow("Label set by", item.label_set_by || "—") +
      textRow("Effect", fmtNum(result.effect)) +
      textRow("SE", fmtNum(result.se)) +
      textRow("z", fmtNum(result.z)) +
      textRow("Half-size z", fmtNum(result.half_size_z)) +
      textRow("Double-size z", fmtNum(result.double_size_z)) +
      textRow("FDR q", fmtNum(result.fdr_q)) +
      textRow("Deterministic", result.deterministic === true ? "yes" : result.deterministic === false ? "no" : "") +
      textRow("Runs in card", item.n_runs) +
      row("Parents", parents || "—") +
      textRow("Meanings", item.meanings) +
      textRow("Nearest cards", novelty.nearest_cards) +
      textRow("Known mechanism", novelty.known_mechanism) +
      textRow("Dead-end reason", item.dead_end_reason) +
      textRow("Schema", item.schema_version) +
      "</tbody></table>" +
      (item.replications && item.replications.length
        ? "<h4>Replications</h4><p>" + escapeHtml(item.replications.map(function (r) {
            return (r.agent || "") + (r.lineage ? " (" + r.lineage + ")" : "") + (r.match === true ? " · match" : r.match === false ? " · no match" : "");
          }).join("; ")) + "</p>"
        : "") +
      (item.notes ? '<h4>Notes</h4><p class="notes">' + escapeHtml(item.notes) + "</p>" : "")
    );
  }

  function renderLink(item) {
    const assumptions = (item.assumptions || []).map(function (line) {
      return "<li>" + escapeHtml(line) + "</li>";
    }).join("");
    return (
      '<table class="kv"><tbody>' +
      row("From", escapeHtml(item.from_name || item.from) + " (<code>" + escapeHtml(item.from) + "</code>)") +
      row("To", escapeHtml(item.to_name || item.to) + " (<code>" + escapeHtml(item.to) + "</code>)") +
      textRow("Condition", item.condition) +
      textRow("Status", item.status) +
      textRow("Window", item.window) +
      "</tbody></table>" +
      (assumptions ? '<h4>Assumptions</h4><ul class="assumptions">' + assumptions + "</ul>" : "") +
      (item.notes ? '<h4>Notes</h4><p class="notes">' + escapeHtml(item.notes) + "</p>" : "")
    );
  }

  function renderCrosslink(item) {
    return (
      '<p class="sub">Label stored in the crosslink file. This is not a stage-to-stage atlas link.</p>' +
      '<table class="kv"><tbody>' +
      textRow("From field", item.a_field) +
      textRow("From pattern", item.a_pattern) +
      textRow("To field", item.b_field) +
      textRow("To pattern", item.b_pattern) +
      textRow("Connection", item.connection) +
      textRow("Support", item.support) +
      textRow("Claim", item.claim) +
      textRow("Link type", item.link_type) +
      textRow("Breaks if", item.breaks_if) +
      textRow("Evidence rung", item.evidence_rung) +
      textRow("Status", item.status) +
      textRow("Proposed by", item.proposed_by) +
      textRow("Model exists", item.model_exists === true ? "yes" : item.model_exists === false ? "no" : "") +
      textRow("Model refs", item.model_refs) +
      "</tbody></table>" +
      (item.notes ? '<h4>Notes</h4><p class="notes">' + escapeHtml(item.notes) + "</p>" : "")
    );
  }

  const PLAIN_SECTIONS = [
    ["says", "What it says"],
    ["evidence", "How we know"],
    ["result", "What came out"],
    ["would_change_mind", "What would change our mind"],
    ["why_matters", "Why it matters"],
  ];

  function anyLink(id) {
    const hit = state.items.find(function (item) { return item.id === id; });
    return hit ? linkToItem(hit.type, id) : "<code>" + escapeHtml(id) + "</code>";
  }

  // Who wrote the plain text. A first draft for a field owner to check says so, as on the front page.
  function creditLine(plain) {
    const wb = plain.written_by || "";
    const tail = " If this text and the stored record ever disagree, the record is right.";
    if (/field owner to check/.test(wb)) {
      const flag = wb.match(/;\s*((?:thin source|check closely)[^)]*)\)/);
      const who = /^Claude/.test(wb) ? "Claude" : wb.replace(/\s*\(.*$/, "");
      return '<p class="credit">First draft by ' + escapeHtml(who) + "; a field expert has not checked it yet" +
        (flag ? " (" + escapeHtml(flag[1]) + ")" : "") + "." + tail + "</p>";
    }
    return '<p class="credit">' + (wb ? "Written in plain words by " + escapeHtml(wb) + "." : "Written in plain words from this record and its sources.") + tail + "</p>";
  }

  function plainBlock(item) {
    if (!item.plain) {
      return '<p class="plain-missing">The plain-English text for this card is not written yet. Its stored record is below.</p>';
    }
    const rows = PLAIN_SECTIONS.map(function (pair) {
      const text = item.plain[pair[0]];
      return text ? "<dt>" + escapeHtml(pair[1]) + "</dt><dd>" + escapeHtml(text) + "</dd>" : "";
    }).join("");
    return '<dl class="plain">' + rows + "</dl>" + creditLine(item.plain);
  }

  function relatedBlock(item) {
    const bits = [];
    if (item.rival_set) bits.push("<p><strong>Open question it belongs to:</strong> " + anyLink(item.rival_set) + (item.rival_role ? " (role: " + escapeHtml(item.rival_role) + (item.relation ? ", " + escapeHtml(item.relation) : "") + ")" : "") + "</p>");
    if (item.related && item.related.length) bits.push("<p><strong>Linked cards:</strong> " + item.related.map(anyLink).join(", ") + "</p>");
    return bits.length ? '<div class="related">' + bits.join("") + "</div>" : "";
  }

  // The small print: stored id, label code, kind, sources and the file on GitHub.
  function factsBlock(item) {
    const sources = item.sources_display || item.sources || [];
    return '<dl class="facts">' +
      "<dt>Stored id</dt><dd><code>" + escapeHtml(item.id) + "</code></dd>" +
      "<dt>Label in the file</dt><dd><code>" + escapeHtml(item.label || "") + "</code>" +
        (item.legacy ? ' <span class="badge-legacy">legacy, unverified</span>' : "") + "</dd>" +
      "<dt>Kind</dt><dd>" + escapeHtml(kindWords(item)) + " (<code>" + escapeHtml(item.kind || "") + "</code>)</dd>" +
      (sources.length ? "<dt>Sources</dt><dd>" + escapeHtml(sources.join(", ")) + "</dd>" : "") +
      '<dt>File</dt><dd><a href="' + escapeHtml(safeUrl(item.github)) + '" target="_blank" rel="noopener">' + escapeHtml(item.path || "") + " on GitHub</a></dd>" +
      "</dl>";
  }

  function renderRecord(item) {
    const sentences = (item.status_sentences || []).map(function (line) { return "<p>" + escapeHtml(line) + "</p>"; }).join("");
    const tech = item.type === "link" ? renderLink(item) : item.type === "crosslink" ? renderCrosslink(item) : renderCard(item);
    return '<div class="sure">' + mark(item.label) + " " + confirmBadge(item) + sentences + "</div>" +
      prototypeCallout(item) +
      plainBlock(item) +
      relatedBlock(item) +
      factsBlock(item) +
      '<details class="tech"' + (item.plain ? "" : " open") + "><summary>Every stored field</summary>" +
      tech +
      "</details>";
  }

  function findItem(type, id) {
    return state.items.find(function (item) { return item.type === type && item.id === id; }) || null;
  }

  function openFold(id) {
    const el = $(id);
    if (!el) return;
    el.open = true;
    el.scrollIntoView({ block: "start" });
  }

  function onRoute(fromClick) {
    const route = parseHash();
    applyParams(route.params);
    if (route.view === "card" || route.view === "link" || route.view === "crosslink") {
      state.selected = findItem(route.view, route.id);
      renderList();
      const current = document.querySelector('.row[aria-current="true"]');
      if (current) current.scrollIntoView({ block: fromClick ? "nearest" : "start" });
      if (!state.selected) $("status").textContent = "No card has the id " + route.id + ". " + $("status").textContent;
    } else {
      state.selected = null;
      renderList();
      if (route.view === "labels" || route.view === "contribute") openFold(route.view);
    }
  }

  function populateFilters(index) {
    const labels = new Set();
    const topics = new Set();
    index.cards.forEach(function (c) { labels.add(c.label); if (c.factor) topics.add(c.factor); });
    index.links.forEach(function (l) { labels.add(l.label); topics.add(topicOf(l)); });
    (index.crosslinks || []).forEach(function (x) { labels.add(x.label); topics.add(topicOf(x)); });
    const labelSel = $("label");
    LABEL_ORDER.concat(Array.from(labels).sort()).forEach(function (label) {
      if (!labels.has(label)) return;
      if (labelSel.querySelector('option[value="' + label + '"]')) return;
      const opt = document.createElement("option");
      opt.value = label;
      const words = markWords(label);
      opt.textContent = words && words !== label ? words + " (" + label + ")" : label;
      labelSel.appendChild(opt);
    });
    const topicSel = $("topic");
    Array.from(topics).sort().forEach(function (topic) {
      const opt = document.createElement("option");
      opt.value = topic;
      opt.textContent = topic;
      topicSel.appendChild(opt);
    });
    const stageSel = $("stage");
    if (stageSel) {
      (index.stages || []).slice().sort(function (a, b) {
        return (a.order == null ? 0 : a.order) - (b.order == null ? 0 : b.order);
      }).forEach(function (stage) {
        const opt = document.createElement("option");
        opt.value = stage.id;
        opt.textContent = stage.name || stage.id;
        stageSel.appendChild(opt);
      });
    }
    const engineSel = $("engine");
    if (engineSel) {
      const engines = new Set();
      index.cards.forEach(function (card) { if (card.engine) engines.add(card.engine); });
      Array.from(engines).sort().forEach(function (engine) {
        const opt = document.createElement("option");
        opt.value = engine;
        opt.textContent = engine;
        engineSel.appendChild(opt);
      });
    }
  }

  function bindFilters() {
    $("filters").addEventListener("submit", function (e) { e.preventDefault(); });
    ["q", "kind", "label", "topic", "stage", "engine", "plain", "sort"].forEach(function (id) {
      const node = $(id);
      if (!node) return;
      const ev = id === "q" ? "input" : "change";
      node.addEventListener(ev, function () {
        const route = parseHash();
        const view = (route.view === "card" || route.view === "link" || route.view === "crosslink") ? route.view : "browse";
        const idVal = (view === "card" || view === "link" || view === "crosslink") ? route.id : null;
        state.shown = PAGE;
        writeHash(view, idVal, filterParams(), true);
        renderList();
      });
    });
    $("more").addEventListener("click", function () {
      state.shown += PAGE;
      renderList();
    });
  }

  function dataVersion() {
    try {
      var b = JSON.parse(document.getElementById("boot").textContent || "{}");
      return (b.source_commit || "").slice(0, 12) || String(Date.now());
    } catch (e) { return String(Date.now()); }
  }

  function boot() {
    bindFilters();
    window.addEventListener("hashchange", function () { onRoute(true); });
    const route = parseHash();
    if (route.view === "labels" || route.view === "contribute") openFold(route.view);
    $("status").textContent = "Loading the cards…";
    fetch("data/index.json?v=" + encodeURIComponent(dataVersion()), { credentials: "same-origin", cache: "no-cache" })
      .then(function (res) {
        if (!res.ok) throw new Error("Could not load data/index.json (" + res.status + ")");
        return res.json();
      })
      .then(function (index) {
        state.index = index;
        state.items = (index.cards || []).concat(index.links || []).concat(index.crosslinks || []);
        populateFilters(index);
        onRoute(false);
      })
      .catch(function (err) {
        $("status").textContent = "The cards failed to load. " + err.message;
      });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
