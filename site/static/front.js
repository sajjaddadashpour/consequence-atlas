// Front page: open panels for the stations, lines and dials of the metro, and for the dots, one per attempt.
// The drawing is in the HTML; the texts come from data/front.json, built from the records.
(function () {
  "use strict";
  var COLORS = { "SURVIVED": "var(--green)", "REDUCES-TO-KNOWN": "var(--amber)", "OPEN": "var(--blue)", "NOT-TESTABLE-YET": "var(--grey)", "KILLED": "var(--killed)" };
  var D = null, C = null, V = null;
  var $ = function (id) { return document.getElementById(id); };
  var metro = $("metro"), sp = $("sp"), rp = $("rp");
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function row(t, v) { return v ? "<dt>" + t + "</dt><dd>" + esc(v) + "</dd>" : ""; }
  // Gardener mark: {team, date, checked, mark?} of the latest confirmation, or null. Shown beside the label or verdict tag.
  // mark is how it was checked (Proved, Sourced, Modelled by us); without it the kind was not recorded.
  function confirmHTML(cf) {
    if (cf && cf.team) return "<span class=\"confirm yes\">" + (cf.mark ? "<b>" + esc(cf.mark) + "</b> · checked by " : "Checked by ") + esc(cf.team) + (cf.date ? " <time datetime=\"" + esc(cf.date) + "\">" + esc(cf.date) + "</time>" : "") + (cf.checked && cf.checked.length ? ": " + esc(cf.checked.join(", ")) : "") + "</span>";
    return "<span class=\"confirm\">Not checked yet</span>";
  }
  function safeUrl(u) { return /^https:\/\/github\.com\//.test(u || "") ? u : "#"; }

  function cardHTML(id) {
    var r = C[id];
    if (!r) return "";
    var draft = /field owner to check/.test(r.wb || "");
    var flag = (r.wb || "").match(/;\s*((?:thin source|check closely)[^)]*)\)/);
    return "<h3>" + esc(r.n) + "</h3><span class=\"tag " + esc(r.v) + "\">" + esc(V[r.v]) + "</span> " + confirmHTML(r.cf) + "<span class=\"area\">" + esc(r.area) + (r.by ? " · " + esc(r.by) : "") + "</span>" +
      "<p style=\"margin:.4rem 0 0;font-size:1.12rem\">" + esc(r.sum) + "</p>" +
      (r.plain ? "" : "<p class=\"note\">Plain-English text for this card is not written yet.</p>") +
      (draft ? "<p class=\"note\">First draft by Claude; a field expert has not checked it yet" + (flag ? " (" + esc(flag[1]) + ")" : "") + ".</p>" : "") +
      "<dl>" + row("What it says", r.says) + row("How we know", r.ev) + row("Where it stands", r.res) + row("What would change our mind", r.chg) +
      row("What kind of entry", r.role) +
      (r.qs && r.qs.length ? "<dt>The question it takes on</dt><dd>" + esc(r.qs.join(" · ")) + "</dd>" : "") +
      (r.ex && r.ex.length ? "<dt>Where it sits in the chain</dt><dd>" + esc(r.ex.join(", ")) + "</dd>" : "") +
      (r.tie && r.tie.length ? "<dt>Tied to other attempts</dt><dd>" + r.tie.map(esc).join("<br>") + "</dd>" : "") +
      (r.cx && r.cx.length ? "<dt>Linked claims in other fields</dt><dd>" + r.cx.map(esc).join("<br>") + "</dd>" : "") + "</dl>" +
      "<a class=\"more\" href=\"" + esc(safeUrl(r.url)) + "\" target=\"_blank\" rel=\"noopener\">Open the full card</a>";
  }

  function linkHTML(l, open) {
    var tag = l.label === "CONTESTED" ? "disputed" : l.label === "CONJECTURE" ? "guess" : "";
    return "<div class=\"lk\"><b>" + esc(l.from) + " to " + esc(l.to) + "</b><br><span class=\"tag " + tag + "\">" + esc(l.word) + "</span> " + confirmHTML(l.cf) +
      "<p style=\"margin:.1rem 0 0\">" + esc(l.sum) + "</p>" +
      (l.dials.length ? "<p class=\"note\">Depends on the dials: " + esc(l.dials.join(", ")) + "</p>" : "") +
      "<details" + (open ? " open" : "") + "><summary>Explain it</summary><dl>" + row("What it says", l.says) + row("How we know", l.ev) + row("Where it stands", l.res) + row("What would change our mind", l.chg) + "</dl>" +
      "<a class=\"more\" href=\"" + esc(safeUrl(l.url)) + "\" target=\"_blank\" rel=\"noopener\">Open the full link card</a></details></div>";
  }

  function light(dialId) {
    metro.classList.toggle("hl", !!dialId);
    metro.querySelectorAll("i.dd").forEach(function (i) { i.classList.toggle("hi", !!dialId && i.dataset.d === dialId); });
    metro.querySelectorAll("button.st").forEach(function (b) { b.classList.toggle("lit", !!dialId && !!b.querySelector('i.dd[data-d="' + dialId + '"]')); });
  }
  function mark(sel) {
    document.querySelectorAll("#metro .on, #dials .on").forEach(function (g) { g.classList.remove("on"); });
    if (sel) document.querySelectorAll(sel).forEach(function (g) { g.classList.add("on"); });
  }
  function reveal(byUser) {
    if (byUser && window.matchMedia && window.matchMedia("(max-width: 860px)").matches && sp.scrollIntoView) sp.scrollIntoView({ block: "start", behavior: "smooth" });
  }

  function showStation(id, byUser) {
    var d = D[id];
    if (!d) return;
    mark('#metro [data-id="' + id + '"], #dials [data-id="' + id + '"]');
    light(d.kind === "dial" ? id : null);
    var n = d.att.length, c = {};
    d.att.forEach(function (a) { c[a.v] = (c[a.v] || 0) + 1; });
    var ks = Object.keys(V).filter(function (k) { return c[k]; });
    var tag = d.kind === "dial" ? "dial" : d.state;
    var html = "<h3>" + esc(d.name) + "</h3><span class=\"tag " + esc(tag) + "\">" + esc(d.word) + "</span><p style=\"margin:.2rem 0 0;max-width:70ch\">" + esc(d.s) + "</p>";
    if (d.kind === "dial") {
      html += d.links.length
        ? "<p style=\"font-weight:700;margin:1rem 0 0\">Shapes " + d.links.length + " step" + (d.links.length > 1 ? "s" : "") + " of the chain</p>" + d.links.map(function (l) { return linkHTML(l, false); }).join("")
        : "<p class=\"note\">No step of the chain uses this dial yet.</p>";
    } else {
      var ds = [];
      d.links.forEach(function (l) { l.dials.forEach(function (x) { if (ds.indexOf(x) < 0) ds.push(x); }); });
      if (ds.length) html += "<p class=\"note\">Dials that shape it: " + esc(ds.join(", ")) + "</p>";
      if (d.needs && d.needs.length) html += "<p class=\"note\">Also needs, first: " + esc(d.needs.map(function (x) { return x.name; }).join(", ")) + ". No link card says how yet.</p>";
    }
    if (n) {
      html += "<p style=\"font-weight:700;margin:1rem 0 0\">" + n + " theor" + (n === 1 ? "y tries" : "ies try") + " to explain it</p>" +
        "<div class=\"bar-v\">" + ks.map(function (k) { return "<i style=\"width:" + (100 * c[k] / n) + "%;background:" + COLORS[k] + "\"></i>"; }).join("") + "</div>" +
        "<div class=\"note\">" + esc(ks.map(function (k) { return c[k] + " " + V[k].toLowerCase(); }).join(" · ")) + "</div>" +
        "<details><summary>Show them</summary><ul class=\"list\">" + d.att.map(function (a) { return "<li><button class=\"t\" data-c=\"" + esc(a.id) + "\">" + esc(a.n) + "</button></li>"; }).join("") + "</ul></details><div id=\"spc\"></div>";
    } else if (d.state !== "unmapped" && d.kind !== "dial") {
      html += "<p class=\"note\">No theory points here yet.</p>";
    }
    sp.innerHTML = html;
    reveal(byUser);
  }

  function showLine(to, from, kind, byUser) {
    var d = D[to], f = D[from];
    if (!d || !f) return;
    mark('#metro g.seg[data-to="' + to + '"][data-from="' + from + '"]');
    light(null);
    var head = "<h3>From " + esc(f.name) + " to " + esc(d.name) + "</h3>";
    if (kind === "end" || d.state === "unmapped" || f.state === "unmapped") {
      sp.innerHTML = head + "<span class=\"tag unmapped\">Not in the atlas yet</span><p style=\"margin:.2rem 0 0;max-width:70ch\">" + esc((d.state === "unmapped" ? d : f).s) + "</p>";
    } else if (kind === "need") {
      sp.innerHTML = head + "<span class=\"tag unmapped\">Needed first, no link card yet</span><p style=\"margin:.2rem 0 0;max-width:70ch\">The atlas lists " + esc(f.name) + " as needed before " + esc(d.name) + ", but no link card yet says how one leads to the other. It is a gap anyone can help fill.</p>";
    } else {
      var ls = d.links.filter(function (l) { return l.fid === from; });
      sp.innerHTML = head + "<p style=\"margin:.2rem 0 0;max-width:70ch\">" + (ls.length > 1 ? ls.length + " links say" : "This link says") + " what must be true for this step to happen.</p>" +
        ls.map(function (l) { return linkHTML(l, ls.length === 1); }).join("");
    }
    reveal(byUser);
  }

  function showDot(btn) {
    document.querySelectorAll("#dots .dot").forEach(function (b) { b.classList.toggle("on", b === btn); });
    rp.innerHTML = cardHTML(btn.dataset.id);
  }

  function activate(el, fn) {
    el.addEventListener("click", fn);
    el.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fn(); } });
  }

  function wire() {
    metro.querySelectorAll("button.st, circle.stop").forEach(function (g) { g.addEventListener("click", function () { showStation(g.dataset.id, true); }); });
    document.querySelectorAll("#dials button.dial").forEach(function (b) { b.addEventListener("click", function () { showStation(b.dataset.id, true); }); });
    metro.querySelectorAll("g.seg").forEach(function (g) { activate(g, function () { showLine(g.dataset.to, g.dataset.from, g.dataset.kind, true); }); });
    sp.addEventListener("click", function (e) {
      var b = e.target.closest("button.t");
      if (!b) return;
      var box = $("spc");
      box.className = "cardbox";
      box.innerHTML = cardHTML(b.dataset.c);
      if (box.scrollIntoView) box.scrollIntoView({ block: "nearest", behavior: "smooth" });
    });
    document.querySelectorAll("#dots .dot").forEach(function (b) { b.addEventListener("click", function () { showDot(b); }); });
    var filter = null, dots = $("dots");
    document.querySelectorAll(".k").forEach(function (k) {
      k.addEventListener("click", function () {
        filter = filter === k.dataset.v ? null : k.dataset.v;
        document.querySelectorAll(".k").forEach(function (x) { x.classList.toggle("on", x.dataset.v === filter); });
        dots.classList.toggle("filt", !!filter);
        dots.querySelectorAll(".dot").forEach(function (b) { b.classList.toggle("show", b.classList.contains(filter)); });
      });
    });
    showStation("s11.life");
    var first = document.querySelector('#dots .dot[data-id="a.prog.bohmian"]') || document.querySelector("#dots .dot");
    if (first) showDot(first);
  }

  // The zero: opens the "help check the atlas" panel. Works without the data file.
  var open = $("check-open"), check = $("check");
  if (open && check) {
    var setOpen = function (on) { check.hidden = !on; open.setAttribute("aria-expanded", on ? "true" : "false"); };
    open.addEventListener("click", function () { setOpen(check.hidden); if (!check.hidden) check.scrollIntoView({ block: "nearest", behavior: "smooth" }); });
    if (location.hash === "#check") setOpen(true);
  }

  fetch("data/front.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (j) {
    D = j.stations; C = j.cards; V = j.verdicts;
    wire();
  }).catch(function () {
    sp.innerHTML = "<p class=\"note\">The details could not load. The full records are on the <a href=\"registry.html\">All cards</a> page.</p>";
  });
})();
