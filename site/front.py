"""The front page: one chain drawn as a metro line, the dials under it, and every attempt in the atlas as a dot.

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

from verify.teams import badge as confirm_badge, team_names

GITHUB_BLOB = "https://github.com/sajjaddadashpour/consequence-atlas/blob/main/"

# Nobody outside the project has signed off on a card yet. There is no record field for an outside
# review, so this is the one number kept by hand: raise it when a named outside expert signs a card.
OUTSIDE_CHECKS = 0

DSHORT = {
    "alpha": "Electric strength α", "beta": "Mass ratio β", "strong": "Strong force", "arrow": "Arrow of time",
    "cosmological-constant": "Dark energy Λ", "dimensions": "Dimensions", "baryon-asymmetry": "Matter left over",
    "fluctuation-amplitude": "Early ripples", "spatial-curvature": "Flatness", "strong-cp-angle": "Strong CP angle",
    "weak-scale": "Weak scale", "neutrino-mass": "Neutrino masses", "hubble-rate": "Expansion rate H0",
}
# Names a dial goes by inside a link's condition.
DIAL_VARS = {"cosmological_constant": "cosmological-constant"}

RANK = {"DERIVED": 0, "IMPORTED": 0, "DERIVED-UNDER-ASSUMPTION": 1, "CONTESTED": 2, "CONJECTURE": 3}
STATE_OF_RANK = {0: "solid", 1: "solid", 2: "disputed", 3: "guess"}
WORD = {"start": "Starting point", "solid": "Worked out", "disputed": "Disputed", "guess": "A guess so far",
        "named": "Named, no link card yet", "unmapped": "Not in the atlas yet"}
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
    "math": {"name": "Math, or zero", "full": "Mathematics, or nothing at all",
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
    names = team_names(root)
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
            "lineage": [e for e in doc.get("lineage") or [] if isinstance(e, dict)],
            "related": [r for r in doc.get("related") or [] if isinstance(r, str)],
            # Gardener mark: latest confirmation {team, date, checked}, or None for "Not checked yet". Never the label.
            "cf": confirm_badge(doc.get("confirmed"), names),
            "url": GITHUB_BLOB + path.relative_to(root).as_posix(),
        }
    return out


# What a dot is, from the register's role column. A program not in the register yet counts as "other".
ROLE_WORD = {
    "rival": "A rival answer",
    "evidence/constraint": "A clue or limit that tests the rival answers",
    "related": "A version or offshoot of another attempt",
    "survey": "A survey of many attempts",
    "other": "Not sorted into a group yet",
}
LINEAGE_WORD = {"descends-from": "Grew out of", "reduces-to": "Reduces to", "shares-prediction": "Shares a prediction with"}


def attempt_links(root: Path, attempts: dict[str, dict], crosslinks: list[dict]) -> None:
    """Fill each attempt's ties to the rest of the atlas: the open questions it answers or tests (through its rival set),
    and the other attempts it grew out of, led to, reduces to or shares a prediction with. Edits the dicts in place."""
    y = _yaml()
    questions = {}
    qdir = root / "atlas" / "questions"
    if qdir.exists():
        for path in qdir.glob("*.yaml"):
            doc = y.load(path.read_text(encoding="utf-8")) or {}
            if doc.get("id"):
                questions[doc["id"]] = str(doc.get("statement") or "").strip()
    cx = {c["id"]: c for c in crosslinks}
    for a in attempts.values():
        qs = []
        for ref in a["related"]:
            q = (cx.get(ref) or {}).get("rival_set")
            if q and questions.get(q) and questions[q] not in qs:
                qs.append(questions[q])
        a["qs"] = qs
        a["tie"] = []
        a["cx"] = []
        for ref in a["related"]:
            card = cx.get(ref)
            if card and not ref.startswith("x.attempt.") and not card.get("rival_set"):
                summ = str((card.get("plain") or {}).get("summary") or "").strip()
                if summ:
                    a["cx"].append(summ)
    for a in attempts.values():
        for e in a["lineage"]:
            kind, to = e.get("type"), e.get("to")
            if kind == "killed-by":
                if e.get("experiment"):
                    a["tie"].append("Ruled out by: " + str(e["experiment"]))
                continue
            if kind not in LINEAGE_WORD or to not in attempts:
                continue
            guess = " (guess)" if str(e.get("basis") or "").strip() == "guess" else ""
            a["tie"].append(f'{LINEAGE_WORD[kind]}{guess}: {attempts[to]["n"]}')
            if kind == "descends-from":
                attempts[to]["tie"].append(f'Led to{guess}: {a["n"]}')
            elif kind == "shares-prediction":
                attempts[to]["tie"].append(f'Shares a prediction with{guess}: {a["n"]}')
            elif kind == "reduces-to":
                attempts[to]["tie"].append(f'Comes out of{guess}: {a["n"]}')
    for a in attempts.values():
        a["tie"] = list(dict.fromkeys(a["tie"]))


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
    attempt_links(root, attempts, index.get("crosslinks") or [])

    names: dict[str, str] = {s["id"]: s["name"] for s in stages}
    names.update({d["id"]: DSHORT.get(d["id"], d["name"]) for d in dials})
    names.update({k: v["name"] for k, v in ENDS.items()})

    att = defaultdict(list)
    for a in attempts.values():
        for target in a["explains"]:
            att[target].append({"id": a["id"], "n": a["n"], "v": a["v"]})

    into = defaultdict(list)
    for link in links:
        into[link["to"]].append(link)

    by_sid = {s["id"]: s for s in stages}

    def state(sid: str) -> str:
        ls = into.get(sid)
        if not ls:
            # A step with earlier steps but no link card into it is named on the chain but not worked out.
            return "named" if by_sid[sid].get("requires") else "start"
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
            "id": link["id"], "fid": link["from"], "from": names.get(link["from"], link["from"]), "to": names.get(link["to"], link["to"]),
            "label": link["label"], "word": LINK_WORD.get(link["label"], link["label"]),
            "sum": p.get("summary") or link.get("notes") or "", "says": p.get("says") or "", "ev": p.get("evidence") or "",
            "res": p.get("result") or "", "chg": p.get("would_change_mind") or "",
            "dials": [names[d] for d in used], "dial_ids": used, "url": link.get("github") or "",
            "cf": link.get("confirmed_badge"),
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
        summ = ((best or {}).get("plain") or {}).get("summary") or str(s.get("summary") or "")
        st = state(s["id"])
        lines = defaultdict(list)
        for l in ls:
            lines[l["from"]].append(RANK.get(l["label"], 3))
        data[s["id"]] = {"name": names[s["id"]], "full": s["name"], "kind": "stage", "state": st, "word": WORD[st], "s": summ,
                         "att": att.get(s["id"], []), "links": [e for l, e in zip(links, entries) if l["to"] == s["id"]],
                         "lines": {f: STATE_OF_RANK[min(r)] for f, r in lines.items()},
                         "needs": [{"id": r, "name": names.get(r, r)} for r in s.get("requires") or [] if r not in lines]}
    for d in dials:
        data[d["id"]] = {"name": names[d["id"]], "full": d["name"], "kind": "dial", "state": "dial",
                         "word": "A number that tunes the chain", "s": (d.get("plain") or {}).get("summary") or "",
                         "att": att.get(d["id"], []), "links": dial_links.get(d["id"], [])}
    for k, v in ENDS.items():
        data[k] = {"name": v["name"], "full": v["full"], "kind": "stage", "state": "unmapped", "word": WORD["unmapped"],
                   "s": v["s"], "att": [], "links": []}

    ids = [s["id"] for s in stages]
    edges: list[tuple[str, str, str]] = [("math", ids[0], "end")]
    for s in stages:
        for f in data[s["id"]]["lines"]:
            if f in data and f in ids:
                edges.append((f, s["id"], "link"))
        for n in data[s["id"]]["needs"]:
            if n["id"] in ids:
                edges.append((n["id"], s["id"], "need"))
    edges.append((ids[-1], "beyond", "end"))
    svg = _metro_html(["math", *ids, "beyond"], edges, data, touch) + _key_html() + _dials_html(dials, data)

    # Every attempt is a dot: rival answers, the clues and limits that test them, offshoots and surveys alike.
    every = sorted(attempts.values(), key=lambda a: ([k for k, _ in VERDICTS].index(a["v"]), a["n"].lower()))
    rivals = [a for a in every if a["role"] == "rival"]
    vcount = Counter(a["v"] for a in every)

    chain = [data[s["id"]] for s in stages[1:]]
    n_steps = len(chain)
    n_solid = sum(1 for d in chain if d["state"] == "solid")
    disputed = [d["name"] for d in chain if d["state"] == "disputed"]
    guesses = [d["name"] for d in chain if d["state"] == "guess"]

    def plain_name(d: dict) -> str:
        return re.sub(r"\s*\(.*?\)", "", d["full"]).strip()

    named = [plain_name(d).lower() for d in chain if d["state"] == "named"]
    first_weak = next((i for i, d in enumerate(chain) if d["state"] not in ("solid", "named")), None)
    if first_weak is None:
        head = "Every step from the first rules to beings who can care is worked out."
    else:
        prev = [d for d in chain[:first_weak] if d["state"] != "named"]
        last = plain_name(prev[-1]).lower() if prev else "the rules"
        weak = []
        dnames = [plain_name(d).lower() for d in chain if d["state"] == "disputed"]
        gnames = [plain_name(d).lower() for d in chain if d["state"] == "guess"]
        if dnames:
            weak.append(_join(dnames) + (" is disputed" if len(dnames) == 1 else " are disputed"))
        if gnames:
            weak.append(_join(gnames) + (" is still a guess" if len(gnames) == 1 else " are still guesses"))
        tail = ", and ".join(weak)
        head = f"Physics is worked out from the first rules up to {last}. {tail[0].upper() + tail[1:]}."
    if named:
        head += f" {_join(named)[0].upper() + _join(named)[1:]} {'is' if len(named) == 1 else 'are'} named on the chain, with no link card yet."

    weak_bits = []
    if disputed:
        weak_bits.append(f"{len(disputed)} disputed")
    if guesses:
        weak_bits.append(f"{len(guesses)} guess" + ("" if len(guesses) == 1 else "es"))
    if named:
        weak_bits.append(f"{len(named)} named only")
    rcount = Counter(a["v"] for a in rivals)
    figs = [
        {"big": f"{n_solid} of {n_steps}", "what": "steps worked out", "more": ", ".join(weak_bits)},
        {"big": str(len(every)), "what": "theories and attempts",
         "more": f"{len(rivals)} rival answers: {rcount.get('KILLED', 0)} ruled out, {rcount.get('SURVIVED', 0)} survive every test"},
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
        "dots": [{"id": a["id"], "n": a["n"], "v": a["v"], "rival": a["role"] == "rival"} for a in every],
        "n_rivals": len(rivals),
        "vcount": {k: vcount.get(k, 0) for k, _ in VERDICTS},
        "stations": data,
        "cards": {k: {kk: vv for kk, vv in v.items() if kk not in ("explains", "role", "lineage", "related")}
                  | {"ex": [names.get(t, t) for t in v["explains"] if t in names], "role": ROLE_WORD.get(v["role"] or "other", ROLE_WORD["other"])}
                  for k, v in attempts.items()},
    }


def _join(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def _lanes(rows: list[str], edges: list[tuple[str, str, str]]) -> dict[str, int]:
    """Give each station a lane (column) so no line runs through a station it does not stop at.

    Stations sit one per row, in the records' own order. A line from a to b runs down the higher of the two
    lanes, as branches do in a git graph. Lanes are chosen greedily, a parent's lane first, so the main line
    stays straight.
    """
    row = {s: i for i, s in enumerate(rows)}
    lane: dict[str, int] = {}
    placed: list[tuple[int, int, int, str, str]] = []  # lane, top row, bottom row, from, to
    parents: dict[str, list[tuple[str, str]]] = {}
    for a, b, kind in edges:
        parents.setdefault(b, []).append((a, kind))

    def vert(a: str, b: str, lb: int) -> tuple[int, int, int]:
        la = lane[a]
        if lb > la:
            return lb, row[a] + 1, row[b]
        if lb < la:
            return la, row[a], row[b] - 1
        return la, row[a], row[b]

    def free(lb: int, b: str) -> bool:
        r = row[b]
        for ln, y0, y1, a, c in placed:
            if ln == lb and y0 <= r <= y1 and r not in (row[a], row[c]):
                return False
        for a, _ in parents.get(b, []):
            if a not in lane:
                continue
            ln, y0, y1 = vert(a, b, lb)
            for s, ls in lane.items():
                if ls == ln and s != a and y0 <= row[s] <= y1:
                    return False
            for ln2, t0, t1, a2, _ in placed:
                if ln2 == ln and a2 != a and min(y1, t1) - max(y0, t0) > 0:
                    return False
        return True

    # The main line: the longest run of recorded links from the first row to the last keeps lane 0.
    best: dict[str, tuple[int, str | None]] = {rows[0]: (0, None)}
    for b in rows[1:]:
        opts = [(best[a][0] + (2 if k != "need" else 1), a) for a, k in parents.get(b, []) if a in best]
        if opts:
            best[b] = max(opts)
    main, cur = set(), rows[-1]
    while cur is not None and cur in best:
        main.add(cur)
        cur = best[cur][1]

    for b in rows:
        prefs = [lane[a] for a, k in sorted(parents.get(b, []), key=lambda p: p[1] == "need") if a in lane]
        if b in main:
            lb = 0  # a link that cannot run straight beside the main line is given its own lane in _route
        else:
            lanes = [c for c in dict.fromkeys(prefs + list(range(len(rows)))) if c > 0]
            lb = next((c for c in lanes if free(c, b)), None)
            if lb is None:
                lb = next(c for c in range(1, len(rows) + 1) if free(c, b))
        lane[b] = lb
        for a, _ in parents.get(b, []):
            if a in lane:
                placed.append((*vert(a, b, lb), a, b))
    return lane


def _clear(rows: list[str], lane: dict[str, int], drawn: list[tuple[str, str, str]], a: str, b: str) -> bool:
    """True when a line from a to b would pass no station and run beside no other line from a different stop."""
    row = {s: i for i, s in enumerate(rows)}

    def vert(x: str, y: str) -> tuple[int, int, int]:
        lx, ly = lane[x], lane[y]
        if ly > lx:
            return ly, row[x] + 1, row[y]
        if ly < lx:
            return lx, row[x], row[y] - 1
        return lx, row[x], row[y]

    ln, y0, y1 = vert(a, b)
    if any(lane[s] == ln and s not in (a, b) and y0 <= row[s] <= y1 for s in rows):
        return False
    for x, y, _ in drawn:
        l2, t0, t1 = vert(x, y)
        if l2 == ln and x != a and min(y1, t1) - max(y0, t0) > 0:
            return False
    return True


def _route(rows: list[str], lane: dict[str, int], edges: list[tuple[str, str, str]]) -> dict[tuple[str, str], int | None]:
    """A line that would run through a station it does not stop at takes a spare lane to the right instead (the
    value is that lane; None means it runs on its own lanes). Shortest lines go first. A recorded link is always
    drawn. A "needed first" line gets at most one extra lane; if it still has no room it is left off the drawing
    and named in its station's panel instead."""
    row = {s: i for i, s in enumerate(rows)}
    drawn: list[tuple[str, str, str]] = []

    def vert(x: str, y: str) -> tuple[int, int, int]:
        lx, ly = lane[x], lane[y]
        if ly > lx:
            return ly, row[x] + 1, row[y]
        if ly < lx:
            return lx, row[x], row[y] - 1
        return lx, row[x], row[y]

    busy: list[tuple[int, int, int]] = []
    out: dict[tuple[str, str], int | None] = {}
    cap = max(lane.values()) + 1
    for a, b, kind in sorted(edges, key=lambda e: (e[2] == "need", row[e[1]] - row[e[0]])):
        if _clear(rows, lane, drawn, a, b):
            out[(a, b)] = None
            drawn.append((a, b, kind))
            busy.append(vert(a, b))
            continue
        y0, y1 = row[a] + 1, row[b] - 1
        for ln in range(max(lane[a], lane[b]) + 1, cap + (1 if kind == "need" else 3)):
            if any(lane[s] == ln and y0 <= row[s] <= y1 for s in rows):
                continue
            if any(l2 == ln and min(y1, t1) - max(y0, t0) >= 0 for l2, t0, t1 in busy):
                continue
            out[(a, b)] = ln
            busy.append((ln, y0, y1))
            drawn.append((a, b, kind))
            break
        else:
            if kind != "need":
                out[(a, b)] = None  # a recorded link is always drawn, even if it has to run beside another line
                drawn.append((a, b, kind))
    return out


def _metro_html(order: list[str], edges: list[tuple[str, str, str]], data: dict, touch: set) -> str:
    """The chain as a branching line: lanes drawn in SVG, one readable HTML row per station beside them."""
    R, G, X0 = 72, 24, 16  # row height and lane gap in CSS pixels; first lane's x
    lane = _lanes(order, [e for e in edges if e[2] != "need"])
    route = _route(order, lane, edges)
    nl = max([*lane.values(), *(v for v in route.values() if v is not None)]) + 1
    W, H = X0 * 2 + (nl - 1) * G, R * len(order)
    pos = {s: (X0 + lane[s] * G, R * i + R // 2) for i, s in enumerate(order)}

    def path(a: str, b: str, via: int | None) -> str:
        (xa, ya), (xb, yb) = pos[a], pos[b]
        if via is not None:
            xv = X0 + via * G
            return (f"M{xa} {ya} C{xa} {ya + R * .55} {xv} {ya + R * .45} {xv} {ya + R} V{yb - R} "
                    f"C{xv} {yb - R * .45} {xb} {yb - R * .55} {xb} {yb}")
        if xb > xa:
            return f"M{xa} {ya} C{xa} {ya + R * .55} {xb} {ya + R * .45} {xb} {ya + R} V{yb}"
        if xb < xa:
            return f"M{xa} {ya} V{yb - R} C{xa} {yb - R * .45} {xb} {yb - R * .55} {xb} {yb}"
        return f"M{xa} {ya} V{yb}"

    o: list[str] = []
    drawn = [e for e in edges if (e[0], e[1]) in route]
    for a, b, kind in sorted(drawn, key=lambda e: {"need": 0, "end": 1, "link": 2}[e[2]]):
        d = path(a, b, route[(a, b)])
        if kind == "link":
            st = data[b]["lines"][a]
            if st == "disputed":
                line = (f'<path class="ln red" d="{d}" stroke="{RED}" stroke-width="9"/>'
                        f'<path class="ln gap" d="{d}" stroke="#fff" stroke-width="3.5"/>')
            elif st == "guess":
                line = f'<path class="ln red" d="{d}" stroke="{RED}" stroke-width="8" stroke-dasharray="8 7"/>'
            else:
                line = f'<path class="ln red" d="{d}" stroke="{RED}" stroke-width="8" stroke-linecap="round"/>'
        elif kind == "need":
            line = f'<path class="ln need" d="{d}" stroke="{GREY}" stroke-width="3" stroke-dasharray="5 5"/>'
        else:
            line = f'<path class="ln grey" d="{d}" stroke="{GREY}" stroke-width="5" stroke-dasharray="1 9" stroke-linecap="round"/>'
        label = f"From {data[a]['name']} to {data[b]['name']}"
        o.append(f'<g class="seg" data-to="{_attr(b)}" data-from="{_attr(a)}" data-kind="{kind}" tabindex="0" role="button" '
                 f'aria-label="{_attr(label)}">{line}<path class="hit" d="{d}" stroke="#000" stroke-opacity="0" stroke-width="20"/></g>')
    for s in order:
        x, y = pos[s]
        col = "#9aa1ad" if data[s]["state"] in ("unmapped", "named") else RED
        o.append(f'<circle class="stop" data-id="{_attr(s)}" cx="{x}" cy="{y}" r="9" fill="#fff" stroke="{col}" stroke-width="4.5"/>')
    svg = (f'<svg class="lanes" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'fill="none" stroke-linejoin="round" role="group" aria-label="The lines between the steps">{"".join(o)}</svg>')

    rows = []
    for s in order:
        d = data[s]
        k = len(d["att"])
        bits = [f"{k} theor{'y' if k == 1 else 'ies'}"] if k else ([d["word"]] if d["state"] in ("unmapped", "named") else [])
        dots = "".join(f'<i class="dd" data-d="{_attr(dd)}" title="{_attr(data[dd]["name"])}"></i>'
                       for dd, ss in sorted(touch) if ss == s)
        rows.append(f'<li><button class="st {d["state"]}" data-id="{_attr(s)}">'
                    f'<b>{html.escape(d["name"])}</b><small>{html.escape(" · ".join(bits))}{dots}</small></button></li>')
    return f'<div class="metro" id="metro" style="--row:{R}px">{svg}<ol class="rows">{"".join(rows)}</ol></div>'


def _key_html() -> str:
    def mark(attrs: str) -> str:
        return f'<svg width="34" height="10" aria-hidden="true"><path d="M3 5h28" fill="none" {attrs}/></svg>'
    items = [
        (mark(f'stroke="{RED}" stroke-width="7" stroke-linecap="round"'), "worked out"),
        (mark(f'stroke="{RED}" stroke-width="8"') .replace("/></svg>", f'/><path d="M3 5h28" stroke="#fff" stroke-width="3"/></svg>'), "disputed"),
        (mark(f'stroke="{RED}" stroke-width="7" stroke-dasharray="7 6"'), "a guess so far"),
        (mark(f'stroke="{GREY}" stroke-width="3" stroke-dasharray="5 5"'), "needed first, no link card yet"),
        (mark(f'stroke="{GREY}" stroke-width="5" stroke-dasharray="1 8" stroke-linecap="round"'), "not mapped yet"),
    ]
    return '<p class="mkey">' + "".join(f"<span>{m} {t}</span>" for m, t in items) + "</p>"


def _dials_html(dials: list[dict], data: dict) -> str:
    return '<div class="dials" id="dials"><p class="cap">The dials: numbers that tune the chain. Tap one to light up the steps it shapes; the small blue dots beside a step are its dials.</p>' + "".join(f'<button class="dial" data-id="{_attr(d["id"])}"><i></i>{html.escape(data[d["id"]]["name"])}</button>' for d in dials) + "</div>"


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
        f'<button class="dot {r["v"]}{"" if r["rival"] else " nr"}" data-id="{_attr(r["id"])}" aria-label="{_attr(r["n"])}: {_attr(VERDICT_WORD[r["v"]])}" title="{_attr(r["n"])}"></button>'
        for r in front["dots"]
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
        "{{N_ATTEMPTS}}": str(len(front["dots"])),
        "{{N_RIVALS}}": str(front["n_rivals"]),
    }


def front_json(front: dict) -> str:
    payload = {
        "stations": front["stations"],
        "cards": front["cards"],
        "verdicts": {k: w for k, w in VERDICTS},
    }
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
