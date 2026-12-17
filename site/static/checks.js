// Check my theory: the Latest verdicts list (newest reviewed first) and one theory's own view.
// Reads data/checks.json, written by site/build.py from theory-checks/. Every submitted text is
// shown as text, never as HTML.

const PAGE = 20;
const NAMES = {
  "ruled-out": "Ruled out",
  "not-testable-yet": "Not testable yet",
  "worth-testing": "Worth testing",
  "reviewers-disagree": "Reviewers disagree",
};
const BENCH = {
  FAILS: "Breaks at least one of the bench's measured limits.",
  "SURVIVES-SO-FAR": "Breaks none of the limits it could be checked against; some could not be checked from what it says.",
  "PASSES-ALL-HARD": "Passes every hard limit on the bench.",
  INCOHERENT: "The pieces it names contradict each other, so the bench could not run.",
  "NOT-RUN": "It names no quantities or catalog pieces, so the bench had nothing to check.",
};

const $ = (id) => document.getElementById(id);
let data = { intake: { open: false, url: null }, verdicts: [], repository: "" };
let filter = "";
let page = 0;

function el(tag, attrs = {}, ...kids) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "text") node.textContent = v;
    else node.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids) if (kid) node.append(kid);
  return node;
}

function day(iso) {
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? String(iso || "") : d.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}

function verdictTag(v) {
  return el("span", { class: "c-v", "data-v": v, text: NAMES[v] || v });
}

function setupSend() {
  const intake = data.intake || {};
  const btn = $("c-send-btn");
  if (intake.open && typeof intake.url === "string" && intake.url.startsWith("https://")) {
    btn.href = intake.url;
    btn.hidden = false;
    btn.rel = "noopener";
    $("c-send-state").textContent = "Open now. The form asks for each field below.";
  }
}

function shown() {
  return data.verdicts.filter((r) => !filter || r.verdict === filter);
}

function renderList() {
  const rows = shown();
  const pages = Math.max(1, Math.ceil(rows.length / PAGE));
  page = Math.min(page, pages - 1);
  const list = $("c-rows");
  list.replaceChildren();
  if (!data.verdicts.length) {
    $("c-status").textContent = "No verdicts yet. The first reviewed theories will appear here, newest on top.";
  } else if (!rows.length) {
    $("c-status").textContent = "No verdicts of this kind yet.";
  } else {
    $("c-status").textContent = `${rows.length} reviewed ${rows.length === 1 ? "theory" : "theories"}, newest first.`;
  }
  for (const r of rows.slice(page * PAGE, page * PAGE + PAGE)) {
    const n = (r.reviewers || []).length;
    list.append(
      el("li", { class: "c-row" },
        el("a", { href: `#t/${encodeURIComponent(r.id)}`, class: "c-title", text: r.title }),
        el("span", { class: "c-by", text: `by ${r.name_to_show}` }),
        el("span", { class: "c-meta" },
          verdictTag(r.verdict),
          el("span", { class: "c-quiet", text: ` Reviewed ${day(r.reviewed)} · ${n} ${n === 1 ? "reviewer" : "reviewers"}` }))));
  }
  $("c-prev").hidden = page === 0;
  $("c-next").hidden = page >= pages - 1;
  $("c-page").textContent = pages > 1 ? `Page ${page + 1} of ${pages}` : "";
}

function section(title, ...kids) {
  return el("section", { class: "c-part" }, el("h2", { text: title }), ...kids);
}

function renderOne(id) {
  const r = data.verdicts.find((x) => x.id === id);
  const box = $("c-one");
  box.replaceChildren();
  if (!r) {
    box.append(el("p", { text: "No reviewed theory with this address. It may not be reviewed yet." }),
      el("p", {}, el("a", { href: "#", text: "Back to the latest verdicts" })));
    return;
  }
  box.append(el("p", {}, el("a", { href: "#", text: "← Latest verdicts" })));
  box.append(el("h1", { text: r.title }));
  box.append(el("p", { class: "c-by", text: `by ${r.name_to_show}` }));
  box.append(el("p", { class: "c-meta" }, verdictTag(r.verdict),
    el("span", { class: "c-quiet", text: ` Reviewed ${day(r.reviewed)} · sent ${day(r.submitted)}` })));

  const said = el("div", { class: "c-said" },
    el("p", { class: "c-warn", text: "Submitted text, not checked by the atlas" }),
    el("p", { class: "c-text", text: r.statement }),
    el("p", {}, el("b", { text: "What would show it wrong, in the author's words: " }), document.createTextNode(r.falsifier)));
  if (r.ai_helped) said.append(el("p", { class: "c-quiet", text: `AI that helped: ${r.ai_helped}` }));
  if (r.link) said.append(el("p", {}, el("a", { href: r.link, rel: "nofollow noopener ugc", text: "The author's longer write-up" })));
  box.append(section("The theory", said));

  const reviews = el("ul", { class: "c-reviews" });
  for (const rv of r.reviewers || []) {
    const li = el("li", {}, el("p", {}, el("b", { text: rv.model }), document.createTextNode(" "), verdictTag(rv.verdict)),
      el("p", { class: "c-text", text: rv.reasons }));
    const ms = rv.measurements || [];
    if (ms.length) {
      const ul = el("ul", { class: "c-ms" });
      for (const m of ms) {
        const src = String(m.source || "");
        const href = src.startsWith("https://") ? src : src.startsWith("doi:") ? `https://doi.org/${src.slice(4)}` : src.startsWith("arxiv:") ? `https://arxiv.org/abs/${src.slice(6)}` : null;
        ul.append(el("li", {}, document.createTextNode(`${m.what} `), href ? el("a", { href, rel: "noopener", text: src }) : el("code", { text: src })));
      }
      li.append(ul);
    }
    reviews.append(li);
  }
  box.append(section("What each reviewer found", el("p", { class: "c-quiet", text: "Each reviewer read the theory on its own before seeing the others." }), reviews));

  const b = r.bench || {};
  const bench = el("div", {}, el("p", { text: BENCH[b.result] || "" }));
  if ((b.fails || []).length) {
    const ul = el("ul", {});
    for (const f of b.fails) {
      ul.append(el("li", {}, el("a", { href: `${data.repository}/tree/main/bench/ledger`, rel: "noopener" }, el("code", { text: f }))));
    }
    bench.append(el("p", { text: "Limits it breaks:" }), ul);
  }
  if (b.undecided) bench.append(el("p", { class: "c-quiet", text: `${b.undecided} limits could not be decided from what it says.` }));
  box.append(section("The atlas's measured limits", bench));

  if ((r.similar || []).length) {
    const ul = el("ul", {});
    for (const s of r.similar) ul.append(el("li", {}, el("code", { text: s })));
    box.append(section("Similar entries in the atlas", el("p", { class: "c-quiet", text: "Found by overlapping wording, to help readers compare. Not a judgement." }), ul));
  }
  if (r.joined_atlas) box.append(el("p", { class: "c-quiet", text: `Joined the atlas as ${r.joined_atlas}, at CONJECTURE.` }));
  box.append(el("p", { class: "c-quiet", text: "Published under CC BY 4.0 with the author's consent. An automated check by AI models, not peer review." }));
}

function route() {
  const m = location.hash.match(/^#t\/(.+)$/);
  const one = $("c-one");
  const list = $("c-list-view");
  if (m) {
    renderOne(decodeURIComponent(m[1]));
    one.hidden = false;
    list.hidden = true;
    window.scrollTo(0, 0);
  } else {
    one.hidden = true;
    list.hidden = false;
    renderList();
  }
}

for (const b of document.querySelectorAll(".c-filter")) {
  b.addEventListener("click", () => {
    filter = b.dataset.filter;
    page = 0;
    for (const o of document.querySelectorAll(".c-filter")) o.setAttribute("aria-pressed", String(o === b));
    renderList();
  });
}
$("c-prev").addEventListener("click", () => { page -= 1; renderList(); $("c-list").focus(); });
$("c-next").addEventListener("click", () => { page += 1; renderList(); $("c-list").focus(); });
window.addEventListener("hashchange", route);

fetch("data/checks.json")
  .then((res) => (res.ok ? res.json() : Promise.reject(new Error(res.status))))
  .then((json) => { data = json; setupSend(); route(); })
  .catch(() => { $("c-status").textContent = "The verdicts could not be loaded. Try reloading the page."; });
