"""The front page: one chain drawn as a metro line, the dials under it, and every rival theory as a dot.

Everything here is read from the repository at build time (stages, links, dials, attempts, the
attempts register and the bench report). Nothing is a stored claim: the page only redraws what
the records already say, and every panel links back to the record it came from.
"""

from __future__ import annotations

import csv
import html
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

from ruamel.yaml import YAML

GITHUB_BLOB = "https://github.com/sajjaddadashpour/consequence-atlas/blob/main/"

# Nobody outside the project has signed off on a card yet. There is no record field for an outside
# review, so this is the one number kept by hand: raise it when a named outside expert signs a card.
OUTSIDE_CHECKS = 0

SHORT = {
    "s00.rules": "Rules", "s01.predictable-laws": "Laws", "s02.sharp-signals": "Light & sound",
    "s03.orbits-atoms-gravity": "Gravity", "s04.stable-atoms": "Atoms", "s05.hydrogen-table": "Elements",
    "s06.chemistry": "Chemistry", "s07g.galaxies": "Galaxies", "s07.stars": "Stars", "s08.fusion-hoyle": "Carbon",
    "s09.planets": "Planets", "s10.records": "Memory", "s11.life": "Life", "s12.minds": "Minds", "s13.carers": "Care",
}
DSHORT = {
    "alpha": "Electric strength α", "beta": "Mass ratio β", "strong": "Strong force", "arrow": "Arrow of time",
    "cosmological-constant": "Dark energy Λ", "dimensions": "Dimensions", "baryon-asymmetry": "Matter left over",
    "fluctuation-amplitude": "Early ripples", "spatial-curvature": "Flatness", "strong-cp-angle": "Strong CP angle",
    "weak-scale": "Weak scale", "neutrino-mass": "Neutrino masses",
}
# Names a dial goes by inside a link's condition.
DIAL_VARS = {"cosmological_constant": "cosmological-constant"}

RANK = {"DERIVED": 0, "IMPORTED": 0, "DERIVED-UNDER-ASSUMPTION": 1, "CONTESTED": 2, "CONJECTURE": 3}
STATE_OF_RANK = {0: "solid", 1: "solid", 2: "disputed", 3: "guess"}
WORD = {"start": "Starting point", "solid": "Worked out", "disputed": "Disputed", "guess": "A guess so far",
        "unmapped": "Not in the atlas yet"}
LINK_WORD = {"DERIVED": "Worked out here", "IMPORTED": "Taken from published work",
             "DERIVED-UNDER-ASSUMPTION": "Worked out, with an assumption", "CONTESTED": "Disputed",
             "CONJECTURE": "A guess so far", "ASSUMED": "Assumed"}
VERDICTS = [
    ("SURVIVED", "Survived every test so far"),
    ("REDUCES-TO-KNOWN", "Turned out to be known physics"),
    ("OPEN", "Still open"),
    ("NOT-TESTABLE-YET", "Can't be tested yet"),
    ("KILLED", "Ruled out"),
]
VERDICT_WORD = dict(VERDICTS)
ENDS = {
    "math": {"name": "Math / zero", "full": "Mathematics, or nothing at all",
             "s": "The atlas starts at the rules a universe could have. How those rules come from mathematics, or from nothing, is not mapped yet."},
    "beyond": {"name": "Beyond", "full": "What comes after beings who care",
               "s": "What beings who care go on to build, such as societies and a shared future, is not mapped yet."},
}

RED, BLUE, INK, MUTE, GREY = "#e6261f", "#0a5cff", "#111", "#5b616b", "#c4c8ce"


def _yaml() -> YAML:
    y = YAML(typ="safe", pure=True)
    return y


def _attr(text: str) -> str:
    return html.escape(text, quote=True)


def load_attempts(root: Path, crosslinks: list[dict]) -> dict[str, dict]:
    """Every attempt program as a small card for the page, with its plain text if it has one."""
    y = _yaml()
    register = {}
    reg_path = root / "atlas" / "attempts" / "register.csv"
    if reg_path.exists():
        with reg_path.open(encoding="utf-8") as fh:
            register = {row["card_id"]: row for row in csv.DictReader(fh)}
    cx = {c["id"]: c for c in crosslinks}
    out: dict[str, dict] = {}
    for path in sorted((root / "atlas" / "attempts" / "programs").glob("*.yaml")):
        doc = y.load(path.read_text(encoding="utf-8")) or {}
        cid = doc.get("id")
        if not cid:
            continue
        row = register.get(cid, {})
        verdict = row.get("verdict") or doc.get("verdict") or "OPEN"
        if verdict not in VERDICT_WORD:
            verdict = "OPEN"
        plain = doc.get("plain") if isinstance(doc.get("plain"), dict) else None
        if plain is None:
            for ref in doc.get("related") or []:
                card = cx.get(ref)
                if card and ref.startswith("x.attempt.") and ref.split("x.attempt.", 1)[1] in cid and isinstance(card.get("plain"), dict):
                    plain = card["plain"]
                    break
        plain = plain or {}
        out[cid] = {
            "id": cid,
            "n": doc.get("title") or cid,
            "v": verdict,
            "role": row.get("role") or "",
            "area": str(doc.get("area") or "").replace("-", " "),
            "by": str((doc.get("origin") or {}).get("by") or ""),
            "sum": plain.get("summary") or doc.get("statement") or "",
            "says": plain.get("says") or "",
            "ev": plain.get("evidence") or "",
            "res": plain.get("result") or "",
            "chg": plain.get("would_change_mind") or doc.get("changes_if") or "",
            "wb": plain.get("written_by") or "",
            "plain": bool(plain),
            "explains": [e.get("target") for e in doc.get("explains") or [] if isinstance(e, dict) and e.get("target")],
            "url": GITHUB_BLOB + path.relative_to(root).as_posix(),
        }
    return out


def bench_numbers(root: Path) -> tuple[int, int] | None:
    """(combinations, survivors) from the bench report, which `python3 -m bench report` writes."""
    path = root / "bench" / "REPORT.md"
    if not path.exists():
        return None
    m = re.search(r"Combination run: ([\d,]+) combinations.*?\*\*([\d,]+) survive\*\*", path.read_text(encoding="utf-8"))
    if not m:
        return None
    return int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))


def _million(n: int) -> str:
    return f"{n / 1e6:.1f} million" if n >= 1_000_000 else f"{n:,}"


def build_front(root: Path, index: dict) -> dict:
    stages = sorted(index["stages"], key=lambda s: s["order"])
    dials = index["dials"]
    links = index["links"]
    attempts = load_attempts(root, index.get("crosslinks") or [])

    names: dict[str, str] = {s["id"]: SHORT.get(s["id"], s["name"]) for s in stages}
    names.update({d["id"]: DSHORT.get(d["id"], d["name"]) for d in dials})
    names.update({k: v["name"] for k, v in ENDS.items()})

    att = defaultdict(list)
    for a in attempts.values():
        for target in a["explains"]:
            att[target].append({"id": a["id"], "n": a["n"], "v": a["v"]})

    into = defaultdict(list)
    for link in links:
        into[link["to"]].append(link)

    def state(sid: str) -> str:
        ls = into.get(sid)
        if not ls:
            return "start"
        return STATE_OF_RANK[min(RANK.get(l["label"], 3) for l in ls)]

    dial_ids = {d["id"] for d in dials}
    var_to_dial = {d["id"].replace("-", "_"): d["id"] for d in dials}
    var_to_dial.update(DIAL_VARS)

    def link_entry(link: dict) -> dict:
        p = link.get("plain") or {}
        used = []
        for var, did in var_to_dial.items():
            if did in dial_ids and re.search(rf"\b{re.escape(var)}\b", str(link.get("condition") or "")) and did not in used:
                used.append(did)
        return {
            "id": link["id"], "from": names.get(link["from"], link["from"]), "to": names.get(link["to"], link["to"]),
            "label": link["label"], "word": LINK_WORD.get(link["label"], link["label"]),
            "sum": p.get("summary") or link.get("notes") or "", "says": p.get("says") or "", "ev": p.get("evidence") or "",
            "res": p.get("result") or "", "chg": p.get("would_change_mind") or "",
            "dials": [names[d] for d in used], "dial_ids": used, "url": link.get("github") or "",
        }

    entries = [link_entry(l) for l in links]
    dial_links = defaultdict(list)
    touch = set()
    for link, e in zip(links, entries):
        for did in e["dial_ids"]:
            dial_links[did].append(e)
            touch.add((did, link["to"]))

    data: dict[str, dict] = {}
    for s in stages:
        ls = into.get(s["id"], [])
        best = min(ls, key=lambda l: RANK.get(l["label"], 3)) if ls else None
        summ = ((best or {}).get("plain") or {}).get("summary") or ""
        st = state(s["id"])
        data[s["id"]] = {"name": names[s["id"]], "full": s["name"], "kind": "stage", "state": st, "word": WORD[st], "s": summ,
                         "att": att.get(s["id"], []), "links": [e for l, e in zip(links, entries) if l["to"] == s["id"]]}
    for d in dials:
        data[d["id"]] = {"name": names[d["id"]], "full": d["name"], "kind": "dial", "state": "dial",
                         "word": "A number that tunes the chain", "s": (d.get("plain") or {}).get("summary") or "",
                         "att": att.get(d["id"], []), "links": dial_links.get(d["id"], [])}
    for k, v in ENDS.items():
        data[k] = {"name": v["name"], "full": v["full"], "kind": "stage", "state": "unmapped", "word": WORD["unmapped"],
                   "s": v["s"], "att": [], "links": []}

    svg = _metro_svg(stages, dials, data, touch)

    rivals = sorted((a for a in attempts.values() if a["role"] == "rival"),
                    key=lambda a: ([k for k, _ in VERDICTS].index(a["v"]), a["n"].lower()))
    vcount = Counter(a["v"] for a in rivals)

    chain = [data[s["id"]] for s in stages[1:]]
    n_steps = len(chain)
    n_solid = sum(1 for d in chain if d["state"] == "solid")
    disputed = [d["name"] for d in chain if d["state"] == "disputed"]
    guesses = [d["name"] for d in chain if d["state"] == "guess"]

    def plain_name(d: dict) -> str:
        return re.sub(r"\s*\(.*?\)", "", d["full"]).strip()

    first_weak = next((i for i, d in enumerate(chain) if d["state"] != "solid"), None)
    if first_weak is None:
        head = "Every step from the first rules to beings who can care is worked out."
    else:
        last = plain_name(chain[first_weak - 1]).lower() if first_weak > 0 else "the rules"
        weak = []
        dnames = [plain_name(d).lower() for d in chain if d["state"] == "disputed"]
        gnames = [plain_name(d).lower() for d in chain if d["state"] == "guess"]
        if dnames:
            weak.append(_join(dnames) + (" is disputed" if len(dnames) == 1 else " are disputed"))
        if gnames:
            weak.append(_join(gnames) + (" is still a guess" if len(gnames) == 1 else " are still guesses"))
        tail = ", and ".join(weak)
        head = f"Physics is worked out from the first rules up to {last}. {tail[0].upper() + tail[1:]}."

    weak_bits = []
    if disputed:
        weak_bits.append(f"{len(disputed)} disputed")
    if guesses:
        weak_bits.append(f"{len(guesses)} guess" + ("" if len(guesses) == 1 else "es"))
    figs = [
        {"big": f"{n_solid} of {n_steps}", "what": "steps worked out", "more": ", ".join(weak_bits)},
        {"big": str(len(rivals)), "what": "rival theories",
         "more": f"{vcount.get('KILLED', 0)} ruled out, {vcount.get('SURVIVED', 0)} survive every test"},
    ]
    bench = bench_numbers(root)
    if bench:
        figs.append({"big": _million(bench[0]), "what": "mixes of known ideas tested",
                     "more": f"{bench[1]:,} survive, none explains the constants", "href": GITHUB_BLOB + "bench/REPORT.md"})
    figs.append({"big": str(OUTSIDE_CHECKS), "what": "outside scientists have checked it yet",
                 "more": "checked by a team of AI agents. Tap to check it yourself", "warn": True, "id": "check"})

    return {
        "head": head,
        "figs": figs,
        "svg": svg,
        "rivals": [{"id": a["id"], "n": a["n"], "v": a["v"]} for a in rivals],
        "vcount": {k: vcount.get(k, 0) for k, _ in VERDICTS},
        "stations": data,
        "cards": {k: {kk: vv for kk, vv in v.items() if kk not in ("explains", "role")} | {"ex": [names.get(t, t) for t in v["explains"] if t in names]}
                  for k, v in attempts.items()},
    }


def _join(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def _metro_svg(stages: list[dict], dials: list[dict], data: dict, touch: set) -> str:
    font = "var(--sans)"
    W, H = 1200, 540
    order = ["math"] + [s["id"] for s in stages] + ["beyond"]
    half = (len(order) + 1) // 2
    r1, r2 = order[:half], order[half:]
    x0, x1, y1, y2 = 80, 1120, 100, 260
    pts: dict[str, tuple[float, float]] = {}
    step1 = (x1 - x0 - 40) / max(len(r1) - 1, 1)
    for i, s in enumerate(r1):
        pts[s] = (x0 + i * step1, y1)
    step2 = (x1 - x0 - 40) / max(len(r2) - 0.5, 1)
    for i, s in enumerate(r2):
        pts[s] = (x1 - 40 - i * step2, y2)
    dl = [d["id"] for d in dials]
    dy = 440
    for i, d in enumerate(dl):
        pts[d] = (x0 + i * (x1 - x0) / max(len(dl) - 1, 1), dy)

    o: list[str] = []

    def segpath(a: str, b: str) -> str:
        (xa, ya), (xb, yb) = pts[a], pts[b]
        if ya != yb:
            return f"M{xa:.1f} {ya} H{x1 + 10} l40 40 V{yb - 40} l-40 40 H{xb:.1f}"
        return f"M{xa:.1f} {ya} H{xb:.1f}"

    o.append(f'<text class="cap" x="{x0 - 20}" y="{y1 - 62}" font-size="13" fill="{MUTE}">The chain, from mathematics to us and beyond. Tap a station or a line.</text>')
    o.append(f'<text class="cap" x="{x0 - 20}" y="{dy - 62}" font-size="13" fill="{MUTE}">The dials: numbers that tune the chain. Thin threads show which steps each one shapes.</text>')
    for dd, ss in sorted(touch):
        (xa, ya), (xb, yb) = pts[dd], pts[ss]
        o.append(f'<path class="th" data-d="{dd}" data-s="{ss}" d="M{xa:.1f} {ya} C{xa:.1f} {ya - 110} {xb:.1f} {yb + 120} {xb:.1f} {yb}" fill="none" stroke="{BLUE}" stroke-width="1.6" stroke-opacity="0.32"/>')
    for a, b in zip(order, order[1:]):
        sa, sb = data[a]["state"], data[b]["state"]
        st = "unmapped" if "unmapped" in (sa, sb) else (sb if sb != "start" else "solid")
        d = segpath(a, b)
        if st == "disputed":
            line = f'<path class="ln red" d="{d}" fill="none" stroke="{RED}" stroke-width="14" stroke-linejoin="round"/><path class="ln gap" d="{d}" fill="none" stroke="#fff" stroke-width="6" stroke-linejoin="round"/>'
        elif st == "unmapped":
            line = f'<path class="ln grey" d="{d}" fill="none" stroke="{GREY}" stroke-width="6" stroke-dasharray="2 10" stroke-linecap="round" stroke-linejoin="round"/>'
        elif st == "guess":
            line = f'<path class="ln red" d="{d}" fill="none" stroke="{RED}" stroke-width="12" stroke-dasharray="12 10" stroke-linejoin="round"/>'
        else:
            line = f'<path class="ln red" d="{d}" fill="none" stroke="{RED}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
        label = f"How we get from {data[a]['name']} to {data[b]['name']}".replace("&", "and")
        o.append(f'<g class="seg" data-to="{b}" data-from="{a}" tabindex="0" role="button" aria-label="{_attr(label)}">{line}'
                 f'<path class="hit" d="{d}" fill="none" stroke="#000" stroke-opacity="0" stroke-width="30"/></g>')
    o.append(f'<path class="ln blue" d="M{pts[dl[0]][0]:.1f} {dy} H{pts[dl[-1]][0]:.1f}" stroke="{BLUE}" stroke-width="12" stroke-linecap="round"/>')

    def station(sid: str, below: bool) -> str:
        x, y = pts[sid]
        k = len(data[sid]["att"])
        r = 10 + math.sqrt(k) * 3.2
        cls = "dial" if data[sid]["kind"] == "dial" else ("unmapped" if data[sid]["state"] == "unmapped" else "stage")
        col = {"dial": BLUE, "unmapped": "#9aa1ad", "stage": RED}[cls]
        ly = y + r + 22 if below else y - r - 12
        name = data[sid]["name"]
        aria = f"{name}, {k} theories".replace("&", "and")
        return (f'<g class="st {cls}" id="st-{_attr(sid)}" data-id="{_attr(sid)}" tabindex="0" role="button" aria-label="{_attr(aria)}">'
                f'<circle cx="{x:.1f}" cy="{y}" r="{r:.1f}" fill="#fff" stroke="{col}" stroke-width="5"/>'
                f'<text class="n" x="{x:.1f}" y="{y + 4.5}" text-anchor="middle" font-size="12" font-weight="800" fill="{INK}">{k or ""}</text>'
                f'<text class="lab" x="{x:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="14" font-weight="700" fill="{INK}">{html.escape(name)}</text></g>')

    for s in r1:
        o.append(station(s, False))
    for s in r2:
        o.append(station(s, True))
    for i, d in enumerate(dl):
        o.append(station(d, bool(i % 2)))

    kx, ky = 80, 520
    def key(x: int, mark: str, text: str) -> str:
        return mark + f'<text class="cap" x="{x + 56}" y="{ky + 5}" font-size="13" fill="{MUTE}">{text}</text>'
    o.append(key(kx, f'<path class="ln red" d="M{kx} {ky} h44" stroke="{RED}" stroke-width="10" stroke-linecap="round"/>', "worked out"))
    kx += 180
    o.append(key(kx, f'<path class="ln red" d="M{kx} {ky} h44" stroke="{RED}" stroke-width="12"/><path class="ln gap" d="M{kx} {ky} h44" stroke="#fff" stroke-width="5"/>', "disputed"))
    kx += 160
    o.append(key(kx, f'<path class="ln red" d="M{kx} {ky} h44" stroke="{RED}" stroke-width="10" stroke-dasharray="10 8"/>', "a guess so far"))
    kx += 170
    o.append(key(kx, f'<path class="ln grey" d="M{kx} {ky} h44" stroke="{GREY}" stroke-width="6" stroke-dasharray="2 10" stroke-linecap="round"/>', "not mapped yet"))
    kx += 170
    o.append(f'<circle class="keyc" cx="{kx + 10}" cy="{ky}" r="9" fill="#fff" stroke="{INK}" stroke-width="3"/>'
             f'<text class="cap" x="{kx + 28}" y="{ky + 5}" font-size="13" fill="{MUTE}">bigger circle = more theories that try to explain it</text>')
    return (f'<svg id="metro" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="{font}" '
            f'role="group" aria-label="The atlas chain drawn as a metro line, with the dials below">{"".join(o)}</svg>')


def render_front_parts(front: dict, repo_url: str) -> dict[str, str]:
    """HTML pieces for the front-page template."""
    figs = []
    for f in front["figs"]:
        inner = f'<b>{html.escape(f["big"])}</b><span>{html.escape(f["what"])}</span><small>{html.escape(f["more"])}</small>'
        if f.get("id") == "check":
            figs.append(f'<button class="fig warn" id="check-open" aria-controls="check" aria-expanded="false">{inner}</button>')
        elif f.get("href"):
            figs.append(f'<a class="fig" href="{_attr(f["href"])}">{inner}</a>')
        else:
            figs.append(f'<div class="fig">{inner}</div>')
    dots = "".join(
        f'<button class="dot {r["v"]}" data-id="{_attr(r["id"])}" aria-label="{_attr(r["n"])}: {_attr(VERDICT_WORD[r["v"]])}" title="{_attr(r["n"])}"></button>'
        for r in front["rivals"]
    )
    keys = "".join(
        f'<button class="k" data-v="{k}"><i class="dot {k}"></i><b>{front["vcount"][k]}</b> {html.escape(word)}</button>'
        for k, word in VERDICTS
    )
    return {
        "{{FRONT_HEAD}}": html.escape(front["head"]),
        "{{FRONT_FIGS}}": "".join(figs),
        "{{FRONT_METRO}}": front["svg"],
        "{{FRONT_DOTS}}": dots,
        "{{FRONT_KEYS}}": keys,
        "{{N_RIVALS}}": str(len(front["rivals"])),
    }


def front_json(front: dict) -> str:
    payload = {
        "stations": front["stations"],
        "cards": front["cards"],
        "verdicts": {k: w for k, w in VERDICTS},
    }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
