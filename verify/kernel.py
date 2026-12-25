"""Checking kernel, step 1: weight and route (read-only).

The Atlas grows faster than anyone checks it. This module answers two questions for every record,
so the checking that does happen lands where it matters (docs/design/checking-kernel.md):

- **weight**: how many records rest on it, directly or through other records. A wrong claim with
  58 records on top of it does 58 times the damage of one that stands alone.
- **route**: which kind of check fits it: a Lean proof (math and logic), a source check (measured
  facts and published results), a rerun of our own model (bench, simulations, ``derive.*``), or a
  reviewer's judgement (analogies, open conjectures). The route says how to check; it never says a
  check happened.

It also names the two lanes that jump the weight order: a record that is **high and unchecked**
(created above CONJECTURE, or an attempt whose verdict is SURVIVED) and a record **changed since
checked** (edited after its newest ``confirmed`` entry).

Nothing here reads or writes a label or a ``confirmed`` list. ``tools/garden_queue.py --by-weight``
prints the ranked queue. The queue is a list of gaps: it stays in the repo's tools and is not shown
on the public site.

Edges (what "rests on" means), the same reading ``verify/weakest_link.py`` uses plus chain order:

- a crosslink's typed ``depends_on`` when it has one; otherwise its legacy ``a.refs`` + ``b.refs``
  minus ``rivals`` and ``illustrates``. A question hub (rival_role=question) rests on nothing:
  it asks rather than claims.
- chain order: an atlas link from stage F rests on every link that leads into F.
"""

from __future__ import annotations

import re
import subprocess
from collections import deque
from pathlib import Path

# Route codes. `proof+source` needs both: Lean for the step, a source check for each input.
PROOF, PROOF_SOURCE, SOURCE, MODEL, REVIEW, NONE = "proof", "proof+source", "source", "model", "review", "none"
ROUTES = (PROOF, PROOF_SOURCE, SOURCE, MODEL, REVIEW, NONE)

# "Higher label first" among ties. One number per label across all record kinds; only the order
# within this list matters, and it is used for sorting the queue, never for a rule.
LABEL_ORDER = {
    "ESTABLISHED": 4, "DERIVED": 4, "IMPORTED": 4,
    "MAINSTREAM-HYPOTHESIS": 3, "DERIVED-UNDER-ASSUMPTION": 3,
    "REPRODUCED": 3, "ROBUST": 3, "KNOWN-MECHANISM": 3, "NOVEL-CANDIDATE": 3, "DIFFERS": 3,
    "CONJECTURE": 2, "ASSUMED": 2, "CONTESTED": 2,
    "ANALOGY-ONLY": 1,
    "FAILED": 0, "DEAD-END": 0, "INERT-BY-CONSTRUCTION": 0,
}
ABOVE_CONJECTURE = frozenset(k for k, v in LABEL_ORDER.items() if v > LABEL_ORDER["CONJECTURE"])


def _strs(value: object) -> list[str]:
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []


# ---------------------------------------------------------------------------------------------
# Edges and weight


def crosslink_deps(doc: dict) -> list[str]:
    """What a crosslink rests on, read as verify.weakest_link reads it."""
    if isinstance(doc.get("depends_on"), list):
        return _strs(doc["depends_on"])
    if doc.get("rival_role") == "question":
        return []
    skip = set(_strs(doc.get("rivals"))) | {
        i.get("ref") for i in doc.get("illustrates") or [] if isinstance(i, dict)
    }
    refs: list[str] = []
    for side in ("a", "b"):
        part = doc.get(side)
        if isinstance(part, dict):
            refs.extend(r for r in _strs(part.get("refs")) if r not in skip)
    return refs


def is_hub(kind: str, doc: dict) -> bool:
    """An open question: a question record, or a crosslink that is a rival set's question card."""
    return kind == "question" or (kind == "crosslink" and doc.get("rival_role") == "question")


def dependency_graph(records: dict[str, tuple[str, dict]]) -> dict[str, set[str]]:
    """id -> ids it rests on (only ids that exist; no self-edges).

    Question hubs are neither ends of an edge: a hub rests on nothing, and an answer that names its
    question in its refs points at what it answers, not at something it rests on."""
    deps: dict[str, set[str]] = {rid: set() for rid in records}
    into_stage: dict[str, set[str]] = {}
    for rid, (kind, doc) in records.items():
        if kind == "link" and isinstance(doc.get("to"), str):
            into_stage.setdefault(doc["to"], set()).add(rid)
    for rid, (kind, doc) in records.items():
        if kind == "crosslink":
            deps[rid].update(crosslink_deps(doc))
        elif kind == "link" and isinstance(doc.get("from"), str):
            deps[rid].update(into_stage.get(doc["from"], ()))
        deps[rid] = {d for d in deps[rid] if d in records and d != rid and not is_hub(*records[d])}
    return deps


def weights(deps: dict[str, set[str]]) -> dict[str, tuple[int, int]]:
    """id -> (records resting on it at any depth, records resting on it directly)."""
    rdeps: dict[str, set[str]] = {rid: set() for rid in deps}
    for rid, ds in deps.items():
        for d in ds:
            rdeps[d].add(rid)
    out: dict[str, tuple[int, int]] = {}
    for rid in deps:
        seen: set[str] = set()
        todo = deque(rdeps[rid])
        while todo:
            x = todo.popleft()
            if x in seen or x == rid:
                continue
            seen.add(x)
            todo.extend(rdeps[x])
        out[rid] = (len(seen), len(rdeps[rid]))
    return out


# ---------------------------------------------------------------------------------------------
# Layers (step 3; lean/AtlasRules/Layers.lean)

LAYERS = ("measured", "borrowed", "core")  # weakest first
_LAYER_RANK = {name: i for i, name in enumerate(LAYERS)}


def weakest_layer(layers) -> str:
    """The weakest of some layers; core for none (`Atlas.Layer.weakest`)."""
    return min(layers, key=_LAYER_RANK.__getitem__, default="core")


def own_layer(doc: dict) -> str | None:
    """The layer a record's own bound theorems rest on, or None when it has none."""
    found = [e.get("layer") for e in doc.get("lean") or [] if isinstance(e, dict) and e.get("layer") in _LAYER_RANK]
    return weakest_layer(found) if found else None


def chain_layers(records: dict[str, tuple[str, dict]], deps: dict[str, set[str]]) -> dict[str, dict]:
    """id -> the layer of the chain under it, for records with a bound theorem at or beneath them.

    `layer` is the weakest layer over every record with a theorem at any depth beneath (itself
    included), the mark `Atlas.weakest_layer` bounds; `unproved` counts the records beneath with no
    theorem, which no layer covers; `numbers` lists the outside numbers those theorems take from
    definitions (each entry's `numbers:`), which no layer covers either. Records with nothing bound at or beneath them are left out."""
    own = {rid: own_layer(doc) for rid, (_, doc) in records.items()}
    out: dict[str, dict] = {}
    for rid in records:
        seen: set[str] = set()
        todo = deque([rid])
        while todo:
            x = todo.popleft()
            if x in seen:
                continue
            seen.add(x)
            todo.extend(deps.get(x, ()))
        bound = [own[x] for x in seen if own[x] is not None]
        if bound:
            numbers = sorted({n for x in seen for e in records[x][1].get("lean") or [] if isinstance(e, dict)
                              for n in e.get("numbers") or []})
            out[rid] = {"layer": weakest_layer(bound), "unproved": sum(1 for x in seen if own[x] is None),
                        "numbers": numbers}
    return out


def layers_locally_ok(own: dict[str, str | None], deps: dict[str, set[str]], mark: dict[str, str]) -> bool:
    """The local check of `Atlas.LayerGraph.LocalOk`: each mark is no stronger than its record's own
    layer (core when none) and no stronger than the mark of anything it rests on."""
    r = _LAYER_RANK
    return all(r[m] <= r[own.get(a) or "core"] and all(r[m] <= r[mark.get(b, "core")] for b in deps.get(a, ()))
               for a, m in mark.items())


# ---------------------------------------------------------------------------------------------
# Defeasible reasoning (step 4; lean/AtlasRules/Defeasible.lean)


def grounded(args: set[str], attacks: set[tuple[str, str]]) -> set[str]:
    """The grounded extension of an argument framework, as the least fixed point of "every
    attacker is attacked by something already in", reached by iterating from the empty set
    (`Atlas.Defeasible.AF.In`)."""
    attackers: dict[str, set[str]] = {a: set() for a in args}
    for a, b in attacks:
        attackers[b].add(a)
    inside: set[str] = set()
    while True:
        beaten = {b for a, b in attacks if a in inside}
        nxt = {a for a in args if attackers[a] <= beaten}
        if nxt == inside:
            return inside
        inside = nxt


def rival_sets(records: dict[str, tuple[str, dict]]) -> dict[str, dict]:
    """question id -> {relation, other, rivals, killed}, read from the crosslinks' rival fields."""
    out: dict[str, dict] = {}
    for rid, (kind, doc) in records.items():
        q = doc.get("rival_set")
        if kind != "crosslink" or not isinstance(q, str):
            continue
        s = out.setdefault(q, {"relation": None, "other": None, "rivals": [], "killed": []})
        s["relation"] = s["relation"] or doc.get("relation")
        role = doc.get("rival_role")
        if role == "other":
            s["other"] = rid
        elif role == "rival":
            s["rivals"].append(rid)
            if doc.get("status") == "killed":
                s["killed"].append(rid)
    for s in out.values():
        s["rivals"].sort()
        s["killed"].sort()
    return out


def rival_standing(s: dict) -> dict[str, str]:
    """member id -> "undefeated" (in the grounded extension), "defeated" (attacked by it) or "open"
    (neither) on present evidence, for one rival set: each
    rival is attacked by its own test once met (status killed); in an exclusive set every member
    attacks every other; the other branch attacks itself (`RivalSet.af`)."""
    members = ([s["other"]] if s["other"] else []) + s["rivals"]
    args = {f"m:{m}" for m in members} | {f"t:{r}" for r in s["killed"]}
    attacks = {(f"t:{r}", f"m:{r}") for r in s["killed"]}
    if s["other"]:
        attacks.add((f"m:{s['other']}", f"m:{s['other']}"))
    if s["relation"] == "exclusive":
        attacks |= {(f"m:{a}", f"m:{b}") for a in members for b in members if a != b}
    inside = grounded(args, attacks)
    beaten = {b for a, b in attacks if a in inside}
    return {m: "undefeated" if f"m:{m}" in inside else "defeated" if f"m:{m}" in beaten else "open" for m in members}


# ---------------------------------------------------------------------------------------------
# Route


def own_source(sid: str, sources: dict[str, dict]) -> bool:
    """A source the teams made themselves: an in-repo derivation, bench or internal record."""
    if sid.startswith(("derive.", "bench.")):
        return True
    rec = sources.get(sid) or {}
    if rec.get("kind") == "internal-record":
        return True
    ident = str(rec.get("identifier") or "")
    return "github.com/sajjaddadashpour/consequence-atlas" in ident


def lean_files(root: Path) -> dict[str, str]:
    """derive.dN -> its Lean file under lean/AtlasRules/Derivations/, where one exists."""
    folder = Path(root) / "lean" / "AtlasRules" / "Derivations"
    out: dict[str, str] = {}
    if folder.is_dir():
        for path in folder.glob("D*.lean"):
            m = re.fullmatch(r"D(\d+)\.lean", path.name)
            if m:
                out[f"derive.d{m.group(1)}"] = f"Lean d{m.group(1)}"
    return out


def route(kind: str, doc: dict, sources: dict[str, dict], lean: dict[str, str]) -> tuple[str, str]:
    """(route code, plain words) for one record. Reads the label, the sources and the claim type."""
    label = doc.get("label")
    srcs = _strs(doc.get("sources"))
    ours = [s for s in srcs if own_source(s, sources)]
    outside = [s for s in srcs if not own_source(s, sources)]
    bound = [e["theorem"].removeprefix("Atlas.Derivations.") for e in doc.get("lean") or []
             if isinstance(e, dict) and isinstance(e.get("theorem"), str)]
    proofs = sorted({lean[s] for s in srcs if s in lean})
    if bound:  # the link names its theorems (schema/link.schema.json `lean`): the check is to run them
        proof_words = "Lean " + ", ".join(bound)
    else:
        proof_words = (", ".join(proofs) + " (no theorem named on the link yet)") if proofs else "no Lean file yet"

    if is_hub(kind, doc):
        return NONE, "Question hub: asks, does not claim"
    if kind == "card":
        return MODEL, "Rerun our experiment card"
    if kind == "link":
        if label == "DERIVED":
            if ours and not proofs and not bound:
                return MODEL, "Rerun our derivation (no Lean file yet)"
            return PROOF, f"Proof: {proof_words}"
        if label == "DERIVED-UNDER-ASSUMPTION":
            return PROOF_SOURCE, f"Proof: {proof_words}; then sources for the assumptions"
        if label == "IMPORTED":
            return SOURCE, "Source: open the cited paper"
        return REVIEW, f"Review: {label or 'unlabelled'} link, a judgement call"
    if kind == "attempt":
        if doc.get("kind") == "test-record":
            return MODEL, "Rerun our locked test"
        if outside:
            return SOURCE, "Source: open the cited paper"
        return REVIEW, "Review: no outside source to check against"
    if kind == "crosslink":
        support = doc.get("support")
        if label == "ANALOGY-ONLY" or support == "analogy" or doc.get("link_type") == "analogy-only":
            return REVIEW, "Review: an analogy, a judgement call"
        if support == "mathematics" or doc.get("link_type") == "same-mathematics":
            if outside:
                return PROOF_SOURCE, "Proof of the shared mathematics; then sources"
            return PROOF, "Proof of the shared mathematics"
        if ours and not outside:
            return MODEL, "Rerun our own model (no outside source)"
        if outside:
            return SOURCE, "Source: open the cited paper"
        return REVIEW, "Review: no source to check against"
    return NONE, "Not a claim"


# ---------------------------------------------------------------------------------------------
# Jump lanes, from git history where it is available


def history(root: Path, paths: set[str]) -> dict[str, dict] | None:
    """path -> {'added': sha, 'changed': YYYY-MM-DD} for the given paths, or None without history.

    A shallow clone (CI checks out one commit) has no history to read: every file would look added
    and changed in the last commit. Then the jump lanes are skipped and the report says so."""
    root = Path(root)
    try:
        shallow = subprocess.run(["git", "-C", str(root), "rev-parse", "--is-shallow-repository"],
                                 capture_output=True, text=True, check=True).stdout.strip()
        if shallow != "false":
            return None
        log = subprocess.run(["git", "-C", str(root), "log", "--format=%x00%H %cs", "--name-status",
                              "--no-renames", "HEAD"],
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    out: dict[str, dict] = {}
    for block in log.split("\x00")[1:]:
        lines = block.strip("\n").split("\n")
        sha, date = lines[0].split(" ")
        for line in lines[1:]:
            parts = line.split("\t")
            if len(parts) != 2 or parts[1] not in paths:
                continue
            status, path = parts
            entry = out.setdefault(path, {"changed": date})  # newest first: first seen = last change
            if status == "A":
                entry["added"] = sha  # oldest add wins, since the log runs newest to oldest
    return out


_LABEL_RE = (re.compile(r'^label:\s*["\']?([A-Z-]+)', re.M), re.compile(r'"label":\s*"([A-Z-]+)"'))


def labels_when_added(root: Path, wanted: dict[str, str]) -> dict[str, str | None]:
    """path -> the label the file had in the commit that added it ({path: sha} in, one git call)."""
    items = sorted(wanted.items())
    out: dict[str, str | None] = {}
    for (path, _), text in zip(items, _blobs(root, [f"{sha}:{path}" for path, sha in items])):
        m = text and (_LABEL_RE[0].search(text) or _LABEL_RE[1].search(text))
        out[path] = m.group(1) if m else None
    return out


def _blobs(root: Path, specs: list[str]) -> list[str | None]:
    """Contents of `rev:path` specs, in order, with one git call."""
    if not specs:
        return []
    try:
        raw = subprocess.run(["git", "-C", str(root), "cat-file", "--batch"],
                             input="".join(f"{x}\n" for x in specs).encode(),
                             capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return [None] * len(specs)
    out: list[str | None] = []
    pos = 0
    for _ in specs:
        end = raw.index(b"\n", pos)
        header = raw[pos:end].split()
        pos = end + 1
        if len(header) < 3 or header[1] == b"missing":
            out.append(None)
            continue
        size = int(header[2])
        out.append(raw[pos:pos + size].decode("utf-8", "replace"))
        pos += size + 1
    return out


def _parse(text: str | None, path: str) -> object:
    if text is None:
        return None
    try:
        if path.endswith(".json"):
            import json
            return json.loads(text)
        from ruamel.yaml import YAML
        return YAML(typ="safe").load(text)
    except Exception:
        return text


def _strip(doc: object) -> object:
    return {k: v for k, v in doc.items() if k != "confirmed"} if isinstance(doc, dict) else doc


def _has_entry(doc: object, entry: dict) -> bool:
    return isinstance(doc, dict) and entry in (doc.get("confirmed") or [])


def _check_commits(root: Path, path: str, entry: dict) -> tuple[list[list[str]], list[object], int] | None:
    """The record's commits (newest first, [sha, date]), its parsed versions, and the index of the
    commit that added the confirmation ``entry``; None without history or without the entry."""
    try:
        log = subprocess.run(["git", "-C", str(root), "log", "--format=%H %cs", "--no-renames", "HEAD", "--", path],
                             capture_output=True, text=True, check=True).stdout.split("\n")
    except (OSError, subprocess.CalledProcessError):
        return None
    commits = [line.split(" ") for line in log if line.strip()]
    docs = [_parse(t, path) for t in _blobs(root, [f"{sha}:{path}" for sha, _ in commits])]
    if not docs or not _has_entry(docs[0], entry):
        return None
    k = 0  # newest-first: commits[0..k] all carry the entry; commits[k] added it
    while k + 1 < len(docs) and _has_entry(docs[k + 1], entry):
        k += 1
    return commits, docs, k


def edited_after_check(root: Path, path: str, entry: dict) -> str | None:
    """Date (YYYY-MM-DD) of the newest edit to the record, other than to its ``confirmed`` list,
    made after the commit that added the confirmation ``entry``; None if there is none.

    The commit that adds a confirmation edits the file too, and the gardener often fixes the record
    in that same commit; both are part of the check and do not send the record back."""
    found = _check_commits(root, path, entry)
    if found is None:
        return None
    commits, docs, k = found
    for i in range(k):
        if _strip(docs[i]) != _strip(docs[i + 1]):
            return commits[i][1]
    return None


STATEMENTS_DIR = "lean/AtlasRules/Statements"


def statement_text(lean_source: str | None, name: str) -> str | None:
    """The text of statement ``name`` (``Atlas.Statements.Dk.n``): its doc comment and ``def`` up to
    the next blank line, from a Statements file's source; None if absent."""
    if lean_source is None:
        return None
    short = name.rsplit(".", 1)[-1]
    lines = lean_source.split("\n")
    for i, line in enumerate(lines):
        if re.match(rf"^def\s+{re.escape(short)}\s*:", line):
            j = i
            while j > 0 and lines[j - 1].strip() and not lines[j - 1].startswith(("def ", "end ")):
                j -= 1
            k = i
            while k + 1 < len(lines) and lines[k + 1].strip():
                k += 1
            return "\n".join(lines[j:k + 1])
    return None


def statement_changed_after_check(root: Path, path: str, doc: dict, entry: dict) -> str | None:
    """Date of the newest commit to a statement this link binds (``lean: - statement:``) if that
    statement's text now differs from its text when the confirmation ``entry`` was added; None if
    none changed. A statement that did not exist yet when the check was made is not a change: the
    check was made against the theorem it was copied from."""
    stmts = sorted({e["statement"] for e in doc.get("lean") or [] if isinstance(e, dict) and isinstance(e.get("statement"), str)})
    if not stmts:
        return None
    found = _check_commits(root, path, entry)
    if found is None:
        return None
    commits, _, k = found
    added = commits[k][0]
    newest = None
    for name in stmts:
        parts = name.split(".")
        if len(parts) < 4:
            continue
        rel = f"{STATEMENTS_DIR}/{parts[2]}.lean"
        then, now = _blobs(root, [f"{added}:{rel}", f"HEAD:{rel}"])
        before, after = statement_text(then, name), statement_text(now, name)
        if before is None or before == after:
            continue
        try:
            date = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%cs", f"{added}..HEAD", "--", rel],
                                  capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            continue
        if date and (newest is None or date > newest):
            newest = date
    return newest


MARKS = {"proved": "Proved", "sourced": "Sourced", "modelled": "Modelled by us"}


def mark(doc: dict) -> str:
    """How the record was checked, from its newest confirmation (verify.teams.MARKS words)."""
    entry = latest_entry(doc)
    if entry is None:
        return "Not checked yet"
    return MARKS.get(entry.get("how"), "Checked, kind not recorded")


def latest_entry(doc: dict) -> dict | None:
    """The newest ``confirmed`` entry (by date; a later entry wins a tie), as verify.teams reads it."""
    best = None
    for e in doc.get("confirmed") or []:
        if isinstance(e, dict) and (best is None or str(e.get("date") or "") >= str(best.get("date") or "")):
            best = e
    return best


def latest_check(doc: dict) -> str | None:
    dates = [str(e.get("date")) for e in doc.get("confirmed") or [] if isinstance(e, dict) and e.get("date")]
    return max(dates) if dates else None
