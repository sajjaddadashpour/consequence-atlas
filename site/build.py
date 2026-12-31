#!/usr/bin/env python3
"""Build the static TOE Consequences Atlas site from repository data.

Reads cards, dead-ends, atlas links, crosslinks and stages. Excludes examples/.
Writes plain HTML, CSS, JS and a compact JSON index to --out.

Usage:
    python3 site/build.py --out dist/site
    python3 site/build.py --out dist/site --cname toeatlas.si
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

from ruamel.yaml import YAML

SITE_DIR = Path(__file__).resolve().parent
REPO_ROOT = SITE_DIR.parent
if str(SITE_DIR) not in sys.path:
    sys.path.insert(0, str(SITE_DIR))
from plain_display import display_name, status_sentences
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
from verify.teams import badge as confirm_badge, team_names as load_team_names
from source_display import format_source_labels, load_source_catalog
GITHUB_BLOB = "https://github.com/sajjaddadashpour/consequence-atlas/blob/main"
GITHUB_REPO = "https://github.com/sajjaddadashpour/consequence-atlas"

# Wording taken from README.md and docs/CARD_SCHEMA_v0.md. Do not invent new meanings.
CARD_LABEL_MEANINGS = [
    ("CONJECTURE", "Agent claim, nothing checked (default)."),
    ("REPRODUCED", "Server rerun matches the raw output hashes for >=3 seeds."),
    ("DIFFERS", "|z| > 3 vs the fair control at the locked size."),
    ("ROBUST", "DIFFERS in the same direction at half size AND at 2x size (or 2x steps)."),
    (
        "KNOWN-MECHANISM",
        "ROBUST effect checked against the library of known mechanisms (annihilation scaling, coarsening, clustering under attraction, conservation, localization, etc.).",
    ),
    (
        "NOVEL-CANDIDATE",
        "ROBUST effect checked against the library of known mechanisms. NOVEL-CANDIDATE needs human+Physicist review before any 'new physics' wording.",
    ),
    ("FAILED", "Hypothesis locked and not met. Kept; not a promotion."),
    ("DEAD-END", "Branch abandoned with reason. Kept; not a promotion."),
    (
        "INERT-BY-CONSTRUCTION",
        "The control was identical by construction. It is not a promotion and it is not DIFFERS.",
    ),
]

LINK_LABEL_MEANINGS = [
    ("DERIVED", "A derived claim, with its sources."),
    ("DERIVED-UNDER-ASSUMPTION", "Derived, with the assumptions stated (non-empty assumptions array)."),
    ("IMPORTED", "Cites at least one source, and every cited id must exist under sources/."),
    ("ASSUMED", "An assumed claim, labelled as such."),
    ("CONJECTURE", "A conjectural link, not yet derived or imported."),
    ("CONTESTED", "A contested claim; disagreement is marked rather than hidden."),
]

# Wording taken from schema/label.schema.json and verify/validate.py. Do not invent new meanings.
CROSSLINK_LABEL_MEANINGS = [
    (
        "ESTABLISHED",
        "Evidence label for a cross-field link in atlas/crosslinks/. Separate from stage-to-stage atlas labels. Strongest of the four; a chain's label cannot be stronger than its weakest step.",
    ),
    (
        "MAINSTREAM-HYPOTHESIS",
        "Evidence label for a cross-field link in atlas/crosslinks/. Weaker than ESTABLISHED and stronger than CONJECTURE. A chain's label cannot be stronger than its weakest step.",
    ),
    (
        "CONJECTURE",
        "Evidence label for a cross-field link in atlas/crosslinks/. Weaker than MAINSTREAM-HYPOTHESIS and stronger than ANALOGY-ONLY. A chain's label cannot be stronger than its weakest step.",
    ),
    (
        "ANALOGY-ONLY",
        "Evidence label for a cross-field link in atlas/crosslinks/. Required when support is analogy (with claim=pattern). Weakest of the four; a chain's label cannot be stronger than its weakest step.",
    ),
]


def _yaml() -> YAML:
    loader = YAML(typ="safe")
    return loader


def git_commit(root: Path) -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return out.strip() or None
    except (OSError, subprocess.CalledProcessError):
        return None


def is_legacy(null_settings: object) -> bool:
    return str(null_settings or "").startswith("NOT-RUN")


def load_stages(root: Path) -> dict[str, dict]:
    stages: dict[str, dict] = {}
    folder = root / "atlas" / "stages"
    if not folder.is_dir():
        return stages
    loader = _yaml()
    for path in sorted(folder.glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8")) or {}
        if isinstance(data, dict) and data.get("id"):
            stages[data["id"]] = {
                "id": data["id"],
                "name": data.get("name") or data["id"],
                "order": data.get("order"),
                "requires": list(data.get("requires") or []),
                "path": str(path.relative_to(root)).replace("\\", "/"),
            }
            if data.get("summary"):
                stages[data["id"]]["summary"] = str(data["summary"])
    return stages


def load_cards(root: Path) -> list[dict]:
    records: list[dict] = []
    for bucket, kind in (("cards", "card"), ("dead-ends", "dead-end")):
        base = root / bucket
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("card.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            rel = str(path.relative_to(root)).replace("\\", "/")
            control = data.get("control") or {}
            hypothesis = data.get("hypothesis") or {}
            engine = data.get("engine") or {}
            start = data.get("start") or {}
            result = data.get("result")
            compact_result = None
            if isinstance(result, dict):
                compact_result = {
                    "effect": result.get("effect"),
                    "se": result.get("se"),
                    "z": result.get("z"),
                    "deterministic": result.get("deterministic"),
                    "half_size_z": result.get("half_size_z"),
                    "double_size_z": result.get("double_size_z"),
                    "fdr_q": result.get("fdr_q"),
                }
            replications = data.get("replications") or []
            compact_reps = [
                {
                    "agent": item.get("agent"),
                    "lineage": item.get("lineage"),
                    "match": item.get("match"),
                }
                for item in replications
                if isinstance(item, dict)
            ]
            records.append(
                {
                    "type": "card",
                    "kind": kind,
                    "id": data["id"],
                    # The card file is the only label. A gate-prototype
                    # result (for example DIFFERS) is not copied here.
                    "label": data["label"],
                    "path": rel,
                    "github": f"{GITHUB_BLOB}/{rel}",
                    "author": data.get("author"),
                    "engine": engine.get("name"),
                    "engine_version": engine.get("version"),
                    "family": data.get("family"),
                    "factor": control.get("changed_factor"),
                    "topic": control.get("changed_factor"),
                    "measure": hypothesis.get("measure"),
                    "direction": hypothesis.get("direction"),
                    "sizes": hypothesis.get("sizes"),
                    "steps": hypothesis.get("steps"),
                    "n_seeds": hypothesis.get("n_seeds"),
                    "extra_measures": hypothesis.get("extra_measures") or [],
                    "start": start.get("kind"),
                    "settings": control.get("settings"),
                    "null_settings": control.get("null_settings"),
                    "legacy": is_legacy(control.get("null_settings")),
                    "lock": data.get("lock"),
                    "gate": data.get("gate"),
                    "label_set_by": data.get("label_set_by"),
                    "result": compact_result,
                    "replications": compact_reps,
                    "novelty": data.get("novelty"),
                    "parents": data.get("parents") or [],
                    "meanings": data.get("meanings") or [],
                    "notes": data.get("notes"),
                    "dead_end_reason": data.get("dead_end_reason"),
                    "schema_version": data.get("schema_version"),
                    "n_runs": len(data.get("runs") or []),
                    "plain": data.get("plain"),
                    "confirmed": data.get("confirmed") or [],
                }
            )
    return records


def load_crosslinks(root: Path) -> list[dict]:
    records: list[dict] = []
    folder = root / "atlas" / "crosslinks"
    if not folder.is_dir():
        return records
    loader = _yaml()
    for path in sorted(folder.glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(data, dict) or not data.get("id"):
            continue
        rel = str(path.relative_to(root)).replace("\\", "/")
        a = data.get("a") or {}
        b = data.get("b") or {}
        a_field = a.get("field") if isinstance(a, dict) else None
        b_field = b.get("field") if isinstance(b, dict) else None
        a_pattern = a.get("pattern") if isinstance(a, dict) else None
        b_pattern = b.get("pattern") if isinstance(b, dict) else None
        records.append(
            {
                "type": "crosslink",
                "kind": "crosslink",
                "id": data["id"],
                "label": data["label"],
                "path": rel,
                "github": f"{GITHUB_BLOB}/{rel}",
                "a_field": a_field,
                "b_field": b_field,
                "a_pattern": a_pattern,
                "b_pattern": b_pattern,
                "topic": " → ".join([part for part in (a_field, b_field) if part]) or data["id"],
                "connection": data.get("connection"),
                "support": data.get("support"),
                "claim": data.get("claim"),
                "link_type": data.get("link_type"),
                "breaks_if": data.get("breaks_if"),
                "sources": data.get("sources") or [],
                "status": data.get("status"),
                "notes": data.get("notes"),
                "evidence_rung": data.get("evidence_rung"),
                "proposed_by": data.get("proposed_by"),
                "model_exists": data.get("model_exists"),
                "model_refs": data.get("model_refs") or [],
                "plain": data.get("plain"),
                "rival_set": data.get("rival_set"),
                "rival_role": data.get("rival_role"),
                "relation": data.get("relation"),
                "related": data.get("related") or [],
                "confirmed": data.get("confirmed") or [],
            }
        )
    return records


def load_links(root: Path, stages: dict[str, dict]) -> list[dict]:
    records: list[dict] = []
    folder = root / "atlas" / "links"
    if not folder.is_dir():
        return records
    loader = _yaml()
    for path in sorted(folder.glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(data, dict) or not data.get("id"):
            continue
        rel = str(path.relative_to(root)).replace("\\", "/")
        src = data.get("from")
        dst = data.get("to")
        records.append(
            {
                "type": "link",
                "kind": "link",
                "id": data["id"],
                "label": data["label"],
                "path": rel,
                "github": f"{GITHUB_BLOB}/{rel}",
                "from": src,
                "to": dst,
                "from_name": (stages.get(src) or {}).get("name") or src,
                "to_name": (stages.get(dst) or {}).get("name") or dst,
                "topic": f"{src} → {dst}",
                "condition": data.get("condition"),
                "assumptions": data.get("assumptions") or [],
                "window": data.get("window"),
                "sources": data.get("sources") or [],
                "status": data.get("status"),
                "notes": data.get("notes"),
                "plain": data.get("plain"),
                "confirmed": data.get("confirmed") or [],
            }
        )
    return records


def attach_confirmed(records: list[dict], names: dict[str, str]) -> None:
    """Add the gardener mark: the latest confirmation (team display name from TEAMS.yaml, date), or None.

    None is shown as "Not checked yet". This reads the confirmed list only; it never touches the label.
    """
    for item in records:
        item["confirmed_badge"] = confirm_badge(item.get("confirmed"), names)


def attach_plain_display(records: list[dict]) -> None:
    """Add the plain status sentences, a readable title, and a list summary."""
    for item in records:
        plain = item.get("plain") if isinstance(item.get("plain"), dict) else None
        item["plain"] = plain
        item["summary"] = plain.get("summary") if plain else None
        item["status_sentences"] = status_sentences(item)
        item["display_name"] = display_name(item)


def count_labels(records: list[dict]) -> dict[str, int]:
    return dict(Counter(item["label"] for item in records))


def attach_source_display(records: list[dict], catalog: dict) -> None:
    for item in records:
        item["sources_display"] = format_source_labels(item.get("sources") or [], catalog)


def plain_counts(cards: list[dict], links: list[dict], crosslinks: list[dict]) -> dict:
    out = {}
    for name, records in (("cards_and_dead_ends", cards), ("links", links), ("crosslinks", crosslinks)):
        out[name] = {"total": len(records), "with_plain": sum(1 for r in records if r.get("plain"))}
    return out


def build_index(root: Path) -> dict:
    commit = git_commit(root)
    stages = load_stages(root)
    cards = load_cards(root)
    links = load_links(root, stages)
    crosslinks = load_crosslinks(root)
    dials = load_dials(root)
    catalog = load_source_catalog(root)
    attach_source_display(links, catalog)
    attach_plain_display(cards)
    attach_plain_display(links)
    attach_plain_display(crosslinks)
    team_names = load_team_names(root)
    for records in (cards, links, crosslinks):
        attach_confirmed(records, team_names)
    attach_source_display(crosslinks, catalog)
    attach_source_display(dials, catalog)
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    card_labels = count_labels(cards)
    link_labels = count_labels(links)
    crosslink_labels = count_labels(crosslinks)
    kind_counts = dict(Counter(item["kind"] for item in cards))
    return {
        "format": "consequence-atlas-site-index",
        "format_version": "0.2.0",
        "generated_at": generated_at,
        "source_commit": commit,
        "repository": GITHUB_REPO,
        "note": (
            "Generated from cards/ and dead-ends/ (card.json only), atlas/links/, "
            "atlas/crosslinks/, atlas/stages/, and dials/*.yaml. examples/ are excluded. "
            "The repository files are the source of record. "
            "Runs and outputs.json are omitted from this compact index. "
            "Dial records are copied, not evaluated, by this index. "
            "The playground evaluates pass or fail in the browser using site/engine/atlas.js "
            "and does not change any stored label."
        ),
        "counts": {
            "cards": sum(1 for item in cards if item["kind"] == "card"),
            "dead_ends": sum(1 for item in cards if item["kind"] == "dead-end"),
            "cards_and_dead_ends": len(cards),
            "links": len(links),
            "crosslinks": len(crosslinks),
            "legacy": sum(1 for item in cards if item.get("legacy")),
            "with_gate": sum(1 for item in cards if item.get("gate")),
            "card_labels": card_labels,
            "link_labels": link_labels,
            "crosslink_labels": crosslink_labels,
            "kinds": kind_counts,
            "plain": plain_counts(cards, links, crosslinks),
        },
        "stages": list(stages.values()),
        "dials": dials,
        "cards": cards,
        "links": links,
        "crosslinks": crosslinks,
    }


def load_dials(root: Path) -> list[dict]:
    records: list[dict] = []
    folder = root / "dials"
    if not folder.is_dir():
        return records
    loader = _yaml()
    for path in sorted(folder.glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(data, dict) or not data.get("id"):
            continue
        rel = str(path.relative_to(root)).replace("\\", "/")
        rng = data.get("range") or [None, None]
        records.append(
            {
                "id": data["id"],
                "name": data.get("name") or data["id"],
                "symbol": data.get("symbol"),
                "units": data.get("units"),
                "ours": data.get("ours"),
                "range": [rng[0], rng[1]] if isinstance(rng, (list, tuple)) and len(rng) >= 2 else [],
                "scale": data.get("scale"),
                "sources": data.get("sources") or [],
                "notes": data.get("notes"),
                "plain": data.get("plain"),
                "path": rel,
                "github": f"{GITHUB_BLOB}/{rel}",
            }
        )
    return records


def render_count_pills(counts: dict[str, int], order: list[str]) -> str:
    parts: list[str] = []
    for label in order:
        n = counts.get(label)
        if not n:
            continue
        parts.append(f"<li>{mark_html(label, n)}</li>")
    return "\n            ".join(parts)


def render_meaning_list(pairs: list[tuple[str, str]], css: str) -> str:
    items: list[str] = []
    for label, meaning in pairs:
        items.append(
            f"<dt>{mark_html(label)}</dt>\n"
            f"          <dd>{_escape(meaning)}</dd>"
        )
    return "\n          ".join(items)


# Confidence marks: one visual grammar for every label on every page (Board 0006 follow-up,
# presentation plan PR 1). Words are plain English for the stored label; the label code is
# always shown beside them. Line styles: heavy > solid > thin; double = disputed; dashed = a
# guess; dotted = likeness only; red only for failure. A guess is never a solid line.
MARKS: dict[str, tuple[str, str]] = {
    # cross-field evidence strength
    "ESTABLISHED": ("Strongly supported", "heavy"),
    "MAINSTREAM-HYPOTHESIS": ("Leading view", "solid"),
    "CONTESTED": ("Disputed", "double"),
    "CONJECTURE": ("Guess", "dashed"),
    "ANALOGY-ONLY": ("Likeness only", "dotted"),
    # how a chain step was obtained
    "DERIVED": ("Worked out", "solid"),
    "DERIVED-UNDER-ASSUMPTION": ("Worked out, with assumptions", "solid"),
    "IMPORTED": ("From a cited source", "solid"),
    "ASSUMED": ("Assumed", "thin"),
    # experiment ladder (only the gate checker moves these)
    "REPRODUCED": ("Rerun matches", "thin"),
    "DIFFERS": ("Differs from control", "solid"),
    "ROBUST": ("Robust", "heavy"),
    "KNOWN-MECHANISM": ("Known mechanism", "heavy"),
    "NOVEL-CANDIDATE": ("Novel candidate", "heavy"),
    "FAILED": ("Failed", "fail"),
    "DEAD-END": ("Abandoned", "fail-dashed"),
    "INERT-BY-CONSTRUCTION": ("Control identical by design", "thin"),
}


def mark_html(label: str, n: int | None = None, code: bool = True) -> str:
    words, style = MARKS.get(label, (label or "No label", "none"))
    slug = (label or "").lower().replace("_", "-")
    count = f'<span class="pill-n">{n}</span> ' if n is not None else ""
    code_html = f' <span class="mark-code">{_escape(label)}</span>' if code and label in MARKS else ""
    return (
        f'<span class="pill pill-{slug} mark mark-{style}" title="{_escape(label)}">'
        f'<i class="mark-line" aria-hidden="true"></i>{count}'
        f'<span class="mark-words">{_escape(words)}</span>{code_html}</span>'
    )


def marks_js() -> str:
    """Browser copy of MARKS, so pages that draw labels in JS use the same words and lines."""
    table = json.dumps({k: list(v) for k, v in MARKS.items()}, ensure_ascii=False)
    return (
        "/* Generated by site/build.py from MARKS. Do not edit by hand. */\n"
        "(function () {\n"
        f"  const MARKS = {table};\n"
        "  function esc(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\"/g, '&quot;'); }\n"
        "  function style(label) { return (MARKS[label] || [label, 'none'])[1]; }\n"
        "  function words(label) { return (MARKS[label] || [label || 'No label', 'none'])[0]; }\n"
        "  function html(label, opts) {\n"
        "    opts = opts || {};\n"
        "    const known = Object.prototype.hasOwnProperty.call(MARKS, label);\n"
        "    const slug = String(label || '').toLowerCase().replace(/[^a-z0-9-]+/g, '-');\n"
        "    const code = known && opts.code !== false ? ' <span class=\"mark-code\">' + esc(label) + '</span>' : '';\n"
        "    return '<span class=\"pill pill-' + esc(slug) + ' mark mark-' + style(label) + '\" title=\"' + esc(label || '') + '\">' +\n"
        "      '<i class=\"mark-line\" aria-hidden=\"true\"></i><span class=\"mark-words\">' + esc(words(label)) + '</span>' + code + '</span>';\n"
        "  }\n"
        "  window.AtlasMarks = { MARKS: MARKS, html: html, words: words, style: style };\n"
        "})();\n"
    )


# Front-door axes. Plain wording; the exact definitions above stay on the Labels page.
PROVENANCE_AXIS = [
    ("DERIVED", "Worked out from earlier steps."),
    ("DERIVED-UNDER-ASSUMPTION", "Worked out, with its assumptions written down."),
    ("IMPORTED", "Taken from a cited source, such as textbook physics."),
    ("ASSUMED", "Taken as a starting point and labelled as such."),
]
STRENGTH_AXIS = [
    ("ESTABLISHED", "Strongly supported by evidence."),
    ("MAINSTREAM-HYPOTHESIS", "The leading view, not yet settled."),
    ("CONTESTED", "Evidence-backed rivals disagree; the disagreement is shown."),
    ("CONJECTURE", "A proposal that has not been checked yet."),
    ("ANALOGY-ONLY", "A likeness of pattern, not evidence."),
]


def render_stage_chain(stages: list[dict]) -> str:
    rows = sorted(stages, key=lambda s: (s.get("order") is None, s.get("order") or 0, s["id"]))
    return "\n".join(
        f'        <li><span class="st-name">{_escape(str(s["name"]))}</span>'
        f'<span class="st-id">{_escape(s["id"])}</span></li>'
        for s in rows
    )


def render_axes(counts: dict) -> tuple[str, str]:
    links = counts.get("link_labels") or {}
    cross = counts.get("crosslink_labels") or {}
    prov = "\n".join(
        f'            <li>{mark_html(label)}<span></span>'
        f'<span class="count">{links.get(label, 0)} chain links</span><p>{_escape(text)}</p></li>'
        for label, text in PROVENANCE_AXIS
    )
    strength_rows = []
    for rank, (label, text) in enumerate(STRENGTH_AXIS, start=1):
        n = cross.get(label, 0) + (links.get(label, 0) if label in ("CONTESTED", "CONJECTURE") else 0)
        meter = "".join(f'<i class="on"></i>' if i < 6 - rank else "<i></i>" for i in range(5))
        strength_rows.append(
            f'            <li>{mark_html(label)}'
            f'<span class="meter" aria-label="strength {6 - rank} of 5">{meter}</span>'
            f'<span class="count">{n}</span><p>{_escape(text)}</p></li>'
        )
    return prov, "\n".join(strength_rows)


def _escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


# One header and one footer for every page. Four pages in the menu, so a visitor never has to choose
# between near-duplicates; the 3D chain view stays reachable from the footer.
SITE_NAV = (
    ("index", "./", "The chain"),
    ("lab", "lab.html", "Build a universe"),
    ("fullmap", "fullmap.html", "Map of fields"),
    ("registry", "registry.html", "All cards"),
    ("checks", "checks.html", "Check my theory"),
)
FAMILY = (
    ("https://toeatlas.si/", "TOE Atlas"),
    ("https://chronoglobe.si/", "Chronoglobe"),
    ("https://serai.one/", "Serai"),
    ("https://theagora.one/", "Agora"),
    ("https://civilcompass.one/", "Civil Compass"),
)


def site_header(page: str) -> str:
    cur = ' aria-current="page"'
    fam = "".join(f'<a href="{href}"{cur if name == "TOE Atlas" else ""}>{name}</a>' for href, name in FAMILY)
    nav = "".join(f'<a href="{href}"{cur if key == page else ""}>{name}</a>' for key, href, name in SITE_NAV)
    check = "#check" if page == "index" else "./#check"
    return (
        '<nav class="family" aria-label="Sister projects" data-family-strip>'
        f'<div class="wrap family-inner">{fam}</div></nav>\n'
        '<header class="top"><div class="wrap bar">'
        '<a class="brand" href="./"><img src="favicon.svg" width="24" height="24" alt="">TOE Atlas</a>'
        f'<nav class="main-nav" aria-label="Site">{nav}<a class="check-link" href="{check}">Check our work</a></nav>'
        "</div></header>"
    )


def site_footer(commit_short: str) -> str:
    repo = GITHUB_REPO
    return (
        '<footer class="foot wrap">'
        '<p class="review"><strong>Reviewed by an AI team, not externally human-refereed.</strong> '
        "Read it as a carefully labelled working map, not peer-reviewed science. "
        "Plain-English texts are first drafts for field owners to check.</p>"
        '<p class="review">Tested or broken a step? <a href="https://serai.one/">Tell the courtyard at Serai</a>. '
        'Want to see what it changed in you? <a href="https://civilcompass.one/">Go to your compass</a>.</p>'
        f"<span>TOE Consequences Atlas · code MIT, data CC BY 4.0 · built from commit <code>{_escape(commit_short)}</code></span>"
        f'<span><a href="{repo}/issues/new">Report a problem</a> · <a href="{repo}/blob/main/CONTRIBUTING.md">Contribute</a> · '
        '<a href="graph.html">3D view of the chain</a> · <a href="data/index.json">Data</a> · '
        f'<a href="llms.txt">llms.txt</a> · <a href="{repo}">GitHub</a></span>'
        "</footer>"
    )


def render_html(template: str, index: dict) -> str:
    card_order = [name for name, _ in CARD_LABEL_MEANINGS]
    link_order = [name for name, _ in LINK_LABEL_MEANINGS]
    cross_order = [name for name, _ in CROSSLINK_LABEL_MEANINGS]
    counts = index["counts"]
    commit = index.get("source_commit") or ""
    short = commit[:7] if commit else "local"
    axis_prov, axis_strength = render_axes(counts)
    card_labels = counts["card_labels"]
    replacements = {
        "{{STAGE_CHAIN}}": render_stage_chain(index.get("stages") or []),
        "{{AXIS_PROVENANCE}}": axis_prov,
        "{{AXIS_STRENGTH}}": axis_strength,
        "{{N_FAILED}}": str(card_labels.get("FAILED", 0)),
        "{{N_ABANDONED}}": str(card_labels.get("DEAD-END", 0)),
        "{{N_INERT}}": str(card_labels.get("INERT-BY-CONSTRUCTION", 0)),
        "{{GENERATED_AT}}": _escape(index["generated_at"]),
        "{{SOURCE_COMMIT}}": _escape(commit),
        "{{SOURCE_COMMIT_SHORT}}": _escape(short),
        "{{ASSET_VERSION}}": _escape(commit[:12] if commit else index["generated_at"].replace(":", "").replace("-", "")),
        "{{REPO_URL}}": GITHUB_REPO,
        "{{N_CARDS}}": str(counts["cards"]),
        "{{N_DEAD_ENDS}}": str(counts["dead_ends"]),
        "{{N_TOTAL_CARDS}}": str(counts["cards_and_dead_ends"]),
        "{{N_LINKS}}": str(counts["links"]),
        "{{N_CROSSLINKS}}": str(counts["crosslinks"]),
        "{{N_LEGACY}}": str(counts["legacy"]),
        "{{N_GATE_RECORDS}}": str(counts["with_gate"]),
        "{{N_CONJECTURE}}": str(counts["card_labels"].get("CONJECTURE", 0)),
        "{{N_REPRODUCED}}": str(counts["card_labels"].get("REPRODUCED", 0)),
        "{{CARD_LABEL_PILLS}}": render_count_pills(counts["card_labels"], card_order),
        "{{LINK_LABEL_PILLS}}": render_count_pills(counts["link_labels"], link_order),
        "{{CROSSLINK_LABEL_PILLS}}": render_count_pills(counts.get("crosslink_labels") or {}, cross_order),
        "{{CARD_LABEL_MEANINGS}}": render_meaning_list(CARD_LABEL_MEANINGS, "card"),
        "{{LINK_LABEL_MEANINGS}}": render_meaning_list(LINK_LABEL_MEANINGS, "link"),
        "{{CROSSLINK_LABEL_MEANINGS}}": render_meaning_list(CROSSLINK_LABEL_MEANINGS, "crosslink"),
        "{{BOOT_JSON}}": json.dumps(
            {
                "generated_at": index["generated_at"],
                "source_commit": commit,
                "counts": counts,
                "repository": index["repository"],
            },
            separators=(",", ":"),
        ),
        "{{PREVIEW_JSON}}": json.dumps(index.get("_preview") or {}, separators=(",", ":")).replace("<", "\\u003c"),
        "{{FOOT_NOTE}}": _escape(index.get("_foot") or ""),
    }
    if index.get("_front"):
        from front import render_front_parts

        replacements.update(render_front_parts(index["_front"], GITHUB_REPO))
    html = template
    for key, value in replacements.items():
        html = html.replace(key, value)
    html = re.sub(r"\{\{SITE_HEADER:(\w+)\}\}", lambda m: site_header(m.group(1)), html)
    html = html.replace("{{SITE_FOOTER}}", site_footer(short))
    return html


def build_preview() -> dict:
    """Cache of the locked-dial engine views. Not a stored claim."""
    script = SITE_DIR / "precompute.mjs"
    try:
        raw = subprocess.check_output(
            ["node", str(script)],
            cwd=REPO_ROOT,
            stderr=subprocess.PIPE,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        sys.stderr.write(exc.stderr or "")
        raise SystemExit("atlas preview precompute failed") from exc
    except OSError as exc:
        raise SystemExit(f"node is required to precompute the atlas map: {exc}") from exc
    preview = json.loads(raw)
    if preview.get("format") != "consequence-atlas-preview":
        raise SystemExit("precompute.mjs did not return an atlas preview")
    if not preview.get("maps") or not preview.get("stages"):
        raise SystemExit("atlas preview is missing maps or stages")
    return preview


def foot_note(preview: dict) -> str:
    stages = preview.get("stages") or []
    first = stages[0]["name"] if stages else "Chosen rules"
    last = stages[-1]["name"] if stages else "Beings who can care"
    engine = preview.get("engine") or {}
    token = f"{engine.get('name', 'atlas')}@{engine.get('version', '')}"
    return (
        f"Dials covered: fine-structure α, mass ratio β, strong-force change s, "
        f"cosmological constant Λ, space dimensions n, arrow of time. "
        f"Stages covered: {first} through {last}. "
        f"Active engine: {token}. It reports stage status under the locked rules at the dials on this page. "
        f"It cannot promote a card, and it is not a prediction of our universe's history. "
        f"Live verdicts never promote cards. "
        f"The map shows relative consequences under the stated assumptions."
    )


def copy_llms(root: Path, out: Path) -> None:
    src = (root / "llms.txt").read_text(encoding="utf-8")
    header = (
        "# Consequence Atlas — public site\n\n"
        "> Live site: https://toeatlas.si\n"
        "> Compact machine-readable index: https://toeatlas.si/data/index.json\n"
        "> Source repository: https://github.com/sajjaddadashpour/consequence-atlas\n\n"
        "The index lists every real card, atlas link, and dial, excluding examples/. "
        "The repository files are the source of record. Do not treat local verdicts "
        "in card notes as gate-signed promotions. A DIFFERS or other result from the local gate prototype is an unsigned prototype check, not a label. The label is the one stored in the card file. A prototype note cannot establish a promotion. See the generated registry and index for the current labels and gate-record count.\n\n"
        "The front page is an atlas. It calls the modules in site/engine/. "
        "data/preview.json is a build-time cache of that engine at the locked dials. "
        "It is not a source of record and it does not promote a card. "
        "How to add a model: site/MODELS.md.\n\n"
        "---\n\n"
    )
    (out / "llms.txt").write_text(header + src, encoding="utf-8")


def copy_models(out: Path) -> None:
    src_dir = SITE_DIR / "models"
    dest = out / "models"
    dest.mkdir(parents=True, exist_ok=True)
    order = json.loads((src_dir / "order.json").read_text(encoding="utf-8"))
    if not isinstance(order, list) or not order:
        raise SystemExit("site/models/order.json must be a non-empty list of model ids")
    manifest = []
    for model_id in order:
        if not isinstance(model_id, str) or not model_id:
            raise SystemExit(f"bad model id in order.json: {model_id!r}")
        filename = f"{model_id}.js"
        file = src_dir / filename
        if not file.is_file():
            raise SystemExit(f"missing model module {file}")
        text = file.read_text(encoding="utf-8")
        if "mirror ratio" in text.lower():
            raise SystemExit(f"{filename} must not label anything 'mirror ratio'")
        (dest / filename).write_text(text, encoding="utf-8")
        manifest.append(
            {
                "id": model_id,
                "src": f"models/{filename}",
                "title": _js_string(text, "title") or model_id,
                "summary": _js_string(text, "summary"),
                "family": _js_string(text, "family"),
            }
        )
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def _js_string(text: str, name: str) -> str:
    match = re.search(rf'const {name} = "([^"]*)"', text)
    return match.group(1) if match else ""


def copy_engine(out: Path) -> None:
    """Copy the physicist's site/engine tree as-is. Do not rewrite those files."""
    src = SITE_DIR / "engine"
    dest = out / "engine"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)


# Fields of a published theory check that the site may show. Anything else in a record stays out.
CHECK_FIELDS = (
    "id", "title", "name_to_show", "submitted", "reviewed", "statement", "falsifier", "areas", "pieces",
    "predictions", "ai_helped", "link", "verdict", "bench", "reviewers", "similar", "joined_atlas", "receipt",
)


def checks_json(root: Path) -> str:
    """data/checks.json for checks.html: published verdicts, newest reviewed first, and the intake state."""
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from verify.theory_checks import load_published

    def plain(value):
        if isinstance(value, (datetime, date)):
            return value.isoformat().replace("+00:00", "Z")
        if isinstance(value, dict):
            return {k: plain(v) for k, v in value.items()}
        if isinstance(value, list):
            return [plain(v) for v in value]
        return value

    records = [{k: plain(r[k]) for k in CHECK_FIELDS if k in r} for r in load_published(root / "theory-checks" / "verdicts")]
    intake_path = root / "theory-checks" / "intake.yaml"
    intake = _yaml().load(intake_path.read_text(encoding="utf-8")) if intake_path.is_file() else {}
    endpoint = (intake or {}).get("endpoint")
    good = isinstance(endpoint, str) and endpoint.startswith("https://") and " " not in endpoint
    payload = {
        "intake": {"open": bool((intake or {}).get("open")) and good,
                   "endpoint": endpoint.rstrip("/") if good else None},
        "repository": GITHUB_REPO,
        "verdicts": records,
    }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def write_site(root: Path, out: Path, cname: str | None) -> dict:
    index = build_index(root)
    preview = build_preview()
    index["_preview"] = preview
    index["_foot"] = foot_note(preview)
    from front import build_front, front_json

    index["_front"] = build_front(root, index)
    out.mkdir(parents=True, exist_ok=True)
    (out / "data").mkdir(exist_ok=True)
    template = (SITE_DIR / "templates" / "index.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(render_html(template, index), encoding="utf-8")
    lab = (SITE_DIR / "templates" / "lab.html").read_text(encoding="utf-8")
    (out / "lab.html").write_text(render_html(lab, index), encoding="utf-8")
    registry = (SITE_DIR / "templates" / "registry.html").read_text(encoding="utf-8")
    (out / "registry.html").write_text(render_html(registry, index), encoding="utf-8")
    graph_page = (SITE_DIR / "templates" / "graph.html").read_text(encoding="utf-8")
    (out / "graph.html").write_text(render_html(graph_page, index), encoding="utf-8")
    fullmap_page = (SITE_DIR / "templates" / "fullmap.html").read_text(encoding="utf-8")
    (out / "fullmap.html").write_text(render_html(fullmap_page, index), encoding="utf-8")
    checks_page = (SITE_DIR / "templates" / "checks.html").read_text(encoding="utf-8")
    (out / "checks.html").write_text(render_html(checks_page, index), encoding="utf-8")
    (out / "data" / "checks.json").write_text(checks_json(root), encoding="utf-8")
    for name in ("styles.css", "app.js", "playground.js", "views.js", "engine-views.js", "atlas-shell.js", "run-record.js", "storage.js", "favicon.svg", "graph.js", "graph.css", "fullmap.js", "fullmap.css", "home.css", "site.css", "cards.css", "builder.js", "builder-path.js", "builder.css", "checks.js", "checks.css"):
        src = SITE_DIR / "static" / name
        (out / name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    (out / "marks.js").write_text(marks_js(), encoding="utf-8")
    (out / "front.js").write_text((SITE_DIR / "static" / "front.js").read_text(encoding="utf-8"), encoding="utf-8")
    front = index.pop("_front")
    (out / "data" / "front.json").write_text(front_json(front), encoding="utf-8")
    from builder_data import build_builder, builder_json

    (out / "data" / "builder.json").write_text(builder_json(build_builder(root, index)), encoding="utf-8")
    copy_models(out)
    copy_engine(out)
    preview = index.pop("_preview", None)
    index.pop("_foot", None)
    (out / "data" / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from verify.gen_graph import build_graph, dumps as dumps_graph
    (out / "data" / "graph.json").write_text(dumps_graph(build_graph(root)), encoding="utf-8")
    from verify.gen_fullmap import build_fullmap, dumps as dumps_fullmap

    (out / "data" / "fullmap.json").write_text(dumps_fullmap(build_fullmap(root)), encoding="utf-8")
    if preview is not None:
        (out / "data" / "preview.json").write_text(
            json.dumps(preview, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
    copy_llms(root, out)
    (out / ".nojekyll").write_text("", encoding="utf-8")
    if cname:
        (out / "CNAME").write_text(cname.strip() + "\n", encoding="utf-8")
    # Hash routes are client-side; a 404 should still load the app.
    (out / "404.html").write_text((out / "index.html").read_text(encoding="utf-8"), encoding="utf-8")
    return index


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the static TOE Consequences Atlas site.")
    parser.add_argument("--root", type=Path, default=None, help="Repository root (default: parent of site/).")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for the generated site.")
    parser.add_argument("--cname", default=None, help="Write a CNAME file (e.g. toeatlas.si) into the output.")
    args = parser.parse_args(argv)
    root = (args.root or REPO_ROOT).resolve()
    out = args.out.resolve()
    index = write_site(root, out, args.cname)
    counts = index["counts"]
    print(
        f"Wrote site to {out} — "
        f"{counts['cards']} cards, {counts['dead_ends']} dead-ends, {counts['links']} links, "
        f"{counts['crosslinks']} crosslinks, "
        f"commit {index.get('source_commit') or 'local'}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
