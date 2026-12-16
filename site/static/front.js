// Front page: open panels for the stations, lines and dials of the metro, and for the rival-theory dots.
// The drawing is in the HTML; the texts come from data/front.json, built from the records.
(function () {
  "use strict";
  var COLORS = { "SURVIVED": "var(--green)", "REDUCES-TO-KNOWN": "var(--amber)", "OPEN": "var(--blue)", "NOT-TESTABLE-YET": "var(--grey)", "KILLED": "var(--killed)" };
  var D = null, C = null, V = null;
  var $ = function (id) { return document.getElementById(id); };
  var metro = $("metro"), sp = $("sp"), rp = $("rp");
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function row(t, v) { return v ? "<dt>" + t + "</dt><dd>" + esc(v) + "</dd>" : ""; }
  function safeUrl(u) { return /^https:\/\/github\.com\//.test(u || "") ? u : "#"; }

  function cardHTML(id) {
    var r = C[id];
    if (!r) return "";
    var draft = /field owner to check/.test(r.wb || "");
    var flag = (r.wb || "").match(/;\s*((?:thin source|check closely)[^)]*)\)/);
    return "<h3>" + esc(r.n) + "</h3><span class=\"tag " + esc(r.v) + "\">" + esc(V[r.v]) + "</span><span class=\"area\">" + esc(r.area) + (r.by ? " · " + esc(r.by) : "") + "</span>" +
      "<p style=\"margin:.4rem 0 0;font-size:1.12rem\">" + esc(r.sum) + "</p>" +
      (r.plain ? "" : "<p class=\"note\">Plain-English text for this card is not written yet.</p>") +
      (draft ? "<p class=\"note\">First draft by Claude; a field expert has not checked it yet" + (flag ? " (" + esc(flag[1]) + ")" : "") + ".</p>" : "") +
      "<dl>" + row("What it says", r.says) + row("How we know", r.ev) + row("Where it stands", r.res) + row("What would change our mind", r.chg) +
      (r.ex && r.ex.length ? "<dt>Tries to explain</dt><dd>" + esc(r.ex.join(", ")) + "</dd>" : "") + "</dl>" +
      "<a class=\"more\" href=\"" + esc(safeUrl(r.url)) + "\" target=\"_blank\" rel=\"noopener\">Open the full card</a>";
  }

  function linkHTML(l, open) {
    var tag = l.label === "CONTESTED" ? "disputed" : l.label === "CONJECTURE" ? "guess" : "";
    return "<div class=\"lk\"><b>" + esc(l.from) + " to " + esc(l.to) + "</b><br><span class=\"tag " + tag + "\">" + esc(l.word) + "</span>" +
      "<p style=\"margin:.1rem 0 0\">" + esc(l.sum) + "</p>" +
      (l.dials.length ? "<p class=\"note\">Depends on the dials: " + esc(l.dials.join(", ")) + "</p>" : "") +
      "<details" + (open ? " open" : "") + "><summary>Explain it</summary><dl>" + row("What it says", l.says) + row("How we know", l.ev) + row("Where it stands", l.res) + row("What would change our mind", l.chg) + "</dl>" +
      "<a class=\"more\" href=\"" + esc(safeUrl(l.url)) + "\" target=\"_blank\" rel=\"noopener\">Open the full link card</a></details></div>";
  }

  function highlight(test) {
    metro.classList.toggle("hl", !!test);
    metro.querySelectorAll("path.th").forEach(function (p) { p.classList.toggle("hi", !!test && test(p)); });
  }
  function mark(sel) {
    metro.querySelectorAll("g.st, g.seg").forEach(function (g) { g.classList.remove("on"); });
    if (sel) metro.querySelectorAll(sel).forEach(function (g) { g.classList.add("on"); });
  }

  function showStation(id) {
    var d = D[id];
    if (!d) return;
    mark('g.st[data-id="' + id + '"]');
    highlight(d.kind === "dial" ? function (p) { return p.dataset.d === id; } : function (p) { return p.dataset.s === id; });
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
  }

  function showLine(to, from) {
    var d = D[to], f = D[from];
    if (!d || !f) return;
    mark('g.seg[data-to="' + to + '"]');
    highlight(null);
    if (d.state === "unmapped" || f.state === "unmapped") {
      sp.innerHTML = "<h3>From " + esc(f.name) + " to " + esc(d.name) + "</h3><span class=\"tag unmapped\">Not in the atlas yet</span><p style=\"margin:.2rem 0 0;max-width:70ch\">" + esc((d.state === "unmapped" ? d : f).s) + "</p>";
      return;
    }
    var ls = d.links;
    sp.innerHTML = "<h3>How we get to " + esc(d.name) + "</h3><p style=\"margin:.2rem 0 0;max-width:70ch\">" + ls.length + " link" + (ls.length > 1 ? "s lead" : " leads") + " here. Each one says what must be true for " + esc(d.name.toLowerCase()) + " to happen.</p>" +
      ls.map(function (l) { return linkHTML(l, ls.length === 1); }).join("");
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
    metro.querySelectorAll("g.st").forEach(function (g) { activate(g, function () { showStation(g.dataset.id); }); });
    metro.querySelectorAll("g.seg").forEach(function (g) { activate(g, function () { showLine(g.dataset.to, g.dataset.from); }); });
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
    sp.innerHTML = "<p class=\"note\">The details could not load. The full records are on <a href=\"registry.html\">the Registry</a>.</p>";
  });
})();
