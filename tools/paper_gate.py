"""The gate for outside papers: nothing from a paper enters the Atlas unless it traces to a checked claim.

One record per paper in ``lean-papers/intake/``. It lists the claims taken from the paper, how each was checked, the
claims that were rejected or that disagree with the card, and the card itself. The gate reads the record, the card, the
source list and the Lean files, reruns the check scripts, and answers *pass* or says what is wrong. It never writes
anything and never raises a label.

It is a gate at entry: with ``--base``, as in CI, a record already on the base branch skips the rules that only make
sense on the way in, the CONJECTURE label and the seal of the whole card, because later edits and label changes follow the
Atlas's own review. Rule 11 is skipped only for claims whose id is already in that record on the base branch; a claim
added later needs its form.

    python3 tools/paper_gate.py                         # check every record as if it were new
    python3 tools/paper_gate.py --paper-text DIR        # also find each quote in the paper's own LaTeX (DIR/<arxiv id>/)
    python3 tools/paper_gate.py --base origin/main      # as CI runs it on a pull request
    python3 tools/paper_gate.py --seals                 # print the seal each claim should carry after a reading

What it checks, and why each rule is there:

1. **Theorem.** A ``proved`` claim names public theorems that exist in its Lean file. The Lean workflow builds that file
   and audits its axioms; this gate does not run Lean.
2. **Sentence lock.** The card's ``connection`` is exactly the claims' sentences, in order. A card cannot say more, less
   or something else than what was checked.
3. **Limits travel with the claim.** Every claim lists all its own premises in ``needs``, and each is printed on the card,
   in ``notes``.
4. **Numbers.** Every number in the card's plain text appears in a claim, a premise or the paper's record.
5. **Quote.** Each claim carries the paper's own words and where they are; with ``--paper-text`` they are looked up.
6. **Second reader.** Someone other than the extractor compared sentence, quote, premises and Lean statement. Their seal
   is a hash of all four, so any later edit asks for a new reading. The whole card is read and sealed the same way:
   its plain-English part is what most people see, and no program can tell whether it is fair.
7. **Label.** A card from an outside paper enters at CONJECTURE, whatever was proved: a proof shows the claim follows
   from its premises, not that the premises describe the world.
8. **Source.** The card cites the paper, and the source list has its title, first author, year and arXiv id.
9. **Nothing hidden.** ``rejected`` lists every claim of the paper that was tried and refused, or that disagrees with the
   card; an empty list says there is none, and leaving the field out stops the card. Each entry has the paper's words
   and stands word for word in the card's notes. One that contradicts a claim on the card must also stand in its plain
   text. The list is part of what the reader of the whole card signs, after looking through the paper for more. A
   program cannot notice a disagreement that nobody wrote down; that part rests on the reader.
10. **Measured numbers.** A ``sourced`` claim may hold only numbers that stand in its quote, and must carry a premise that
    starts "Not checked:" and says what was taken on trust, such as the raw data. A ``modelled`` claim names a script in
    ``lean-papers/checks/``; the gate reruns it, and every number in the claim must stand in the quote or in a line the
    script printed. Neither shows that a measurement is right.
11. **Reach.** Each new claim carries a ``reach`` form (``verify/reach.py``): what the claim is about beside what the
    source measured, every limit the source states (where, who, when, condition, certainty) and how strong a tie each
    text states, read by two readers who each saw one text. Different words need a premise, printed on the card, that
    says why the step is fair. The form catches a reader who is careless, not one who is wrong.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from verify import reach  # noqa: E402

INTAKE = "lean-papers/intake"
LEAN = "lean-papers"
CHECKS = "lean-papers/checks"
KINDS = ("proved", "sourced", "modelled")
ENTRY_LABEL = "CONJECTURE"
_NUMBER = re.compile(r"\d+(?:\.\d+)?")
_THEOREM = re.compile(r"^theorem\s+(\S+)", re.MULTILINE)


def load(path: Path) -> dict:
    return YAML(typ="safe").load(path.read_text(encoding="utf-8")) or {}


def squash(text: object) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def seal(claim: dict, lean_text: str, script_text: str = "") -> str:
    """What the second reader signs: the sentence, quote, place, premises and theorems, and the Lean file or script."""
    body = {k: claim.get(k) for k in ("id", "says", "quote", "where", "how", "theorems", "needs")}
    if "reach" in claim:  # records from before rule 11 keep their seals
        body["reach"] = claim["reach"]
    if claim.get("how") == "modelled":
        body |= {"rerun": claim.get("rerun"), "result": claim.get("result")}
        body["script"] = hashlib.sha256(script_text.encode()).hexdigest()
    raw = json.dumps(body, sort_keys=True, ensure_ascii=False) + hashlib.sha256(lean_text.encode()).hexdigest()
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def card_seal(card: dict, rejected: object) -> str:
    """What the reader of the whole card signs: every field but later confirmations, and the rejected claims."""
    body = [{k: v for k, v in card.items() if k != "confirmed"}, rejected]
    raw = json.dumps(body, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def numbers(text: str) -> set[str]:
    return {n for n in _NUMBER.findall(text) if float(n) > 10 or "." in n}


def all_numbers(text: object) -> set[float]:
    """Every number in the text, small ones too, but not a digit that is part of a name such as M2."""
    return {float(n) for n in re.findall(r"(?<![A-Za-z\d.])\d+(?:\.\d+)?", str(text or ""))}


def rerun(root: Path, name: object) -> tuple[str, str]:
    """The script's text and what it prints; both empty if it is not a plain file in the checks folder or it fails."""
    folder = (root / CHECKS).resolve()
    path = (folder / str(name or "")).resolve()
    if path.parent != folder or path.suffix != ".py" or not path.is_file():
        return "", ""
    out = subprocess.run([sys.executable, "-I", str(path)], capture_output=True, text=True, timeout=120, check=False)
    return path.read_text(encoding="utf-8"), out.stdout if out.returncode == 0 else ""


def find_card(root: Path, card_id: str) -> dict | None:
    for path in sorted((root / "atlas" / "crosslinks").glob("*.yaml")):
        if re.search(rf"^id:\s*['\"]?{re.escape(card_id)}['\"]?\s*$", path.read_text(encoding="utf-8"), re.MULTILINE):
            return load(path)
    return None


def paper_text(folder: Path, arxiv: str) -> str:
    """The paper's LaTeX, comments removed, whitespace squashed; ``.txt`` files hold text taken from its figures."""
    files = sorted(f for f in (folder / arxiv).rglob("*") if f.suffix in (".tex", ".txt"))
    return squash("\n".join(re.sub(r"(?<!\\)%.*", "", f.read_text(encoding="utf-8", errors="replace")) for f in files))


def base_claims(root: Path, base: str, path: Path) -> set | None:
    """The ids of the record's claims on the base branch, or None if the record is new there."""
    if not on_base(root, base, path):
        return None
    shown = subprocess.run(["git", "-C", str(root), "show", f"{base}:{path.relative_to(root).as_posix()}"],
                           check=True, capture_output=True, text=True, encoding="utf-8")
    return {c.get("id") for c in (YAML(typ="safe").load(shown.stdout) or {}).get("claims") or []}


def on_base(root: Path, base: str, path: Path) -> bool:
    """Whether the record is already on the base branch. An unknown base is an error, not a pass."""
    git = ["git", "-C", str(root)]
    subprocess.run([*git, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"], check=True, capture_output=True)
    listed = subprocess.run([*git, "ls-tree", "--name-only", base, "--", path.relative_to(root).as_posix()],
                            check=True, capture_output=True, text=True)
    return bool(listed.stdout.strip())


def check_rejected(rec: dict, card: dict, told: str, text: str | None) -> list[str]:
    """Rule 9: the paper's refused or disagreeing claims are listed, and the card shows them."""
    listed = rec.get("rejected")
    if not isinstance(listed, list):
        return ["no list of rejected or contradicting claims; write an empty list if there is none"]
    bad: list[str] = []
    ids = {c.get("id") for c in rec.get("claims") or []}
    notes = squash(card.get("notes"))
    for n, item in enumerate(listed, 1):
        rid = item.get("id") or f"rejected {n}"
        bad += [f"{rid}: {field} is empty" for field in ("says", "quote", "where") if not squash(item.get(field))]
        if text is not None and squash(item.get("quote")) not in text:
            bad.append(f"{rid}: the quote is not in the paper")
        if squash(item.get("says")) not in notes:
            bad.append(f"{rid}: the card's notes hide it")
        against = item.get("contradicts")
        if not isinstance(against, list):
            bad.append(f"{rid}: contradicts must list the card's claims it disagrees with, or be an empty list")
            continue
        bad += [f"{rid}: contradicts {c!r}, which is not a claim here" for c in against if c not in ids]
        if against and (not squash(item.get("plain")) or squash(item.get("plain")) not in squash(told)):
            bad.append(f"{rid}: it contradicts the card, and the card's plain text hides it")
    return bad


def check(rec: dict, card: dict | None, sources: dict[str, dict], lean_text: str, text: str | None = None,
          known: set | None = None, scripts: dict[str, tuple[str, str]] | None = None) -> list[str]:
    """Every problem with one intake record; an empty list is a pass.

    ``known`` holds the ids of the claims already let in; None means the whole record is new. ``scripts`` maps a script to its text and what it printed.
    """
    bad: list[str] = []
    entry = known is None
    paper, claims = rec.get("paper") or {}, rec.get("claims") or []
    if not claims:
        bad.append("no claims")
    theorems = set(_THEOREM.findall(lean_text))
    for c in claims:
        cid = c.get("id")
        if c.get("how") not in KINDS:
            bad.append(f"{cid}: how must be one of {', '.join(KINDS)}")
        if c.get("how") == "proved":
            if not c.get("theorems"):
                bad.append(f"{cid}: proved, but names no theorem")
            for t in c.get("theorems") or []:
                if t not in theorems:
                    bad.append(f"{cid}: no public theorem {t!r} in {rec.get('lean')}")
        script_text, printed = (scripts or {}).get(str(c.get("rerun")), ("", ""))
        if c.get("how") == "sourced":
            loose = all_numbers(c.get("says")) - all_numbers(c.get("quote"))
            bad += [f"{cid}: a number the quote does not have: {n:g}" for n in sorted(loose)]
            if not any(squash(n).startswith("Not checked:") for n in c.get("needs") or []):
                bad.append(f"{cid}: sourced, but no premise says what was not checked")
        if c.get("how") == "modelled":
            result = [squash(line) for line in c.get("result") or []]
            lines = [squash(line) for line in printed.splitlines()]
            if not result or not printed:
                bad.append(f"{cid}: modelled, but its script or result is missing, or the script fails")
            bad += [f"{cid}: the script does not print: {line!r}" for line in result if line not in lines]
            loose = all_numbers(c.get("says")) - all_numbers(c.get("quote")) - all_numbers(" ".join(result))
            bad += [f"{cid}: a number neither the quote nor the script has: {n:g}" for n in sorted(loose)]
        for field in ("says", "quote", "where"):
            if not squash(c.get(field)):
                bad.append(f"{cid}: {field} is empty")
        if not c.get("needs"):
            bad.append(f"{cid}: lists no premise; each claim must stand on its own")
        if text is not None and squash(c.get("quote")) not in text:
            bad.append(f"{cid}: the quote is not in the paper")
        if entry or c.get("id") not in known or "reach" in c:
            bad += [f"{cid}: {b}" for b in reach.form_problems(c, None if text is None else lambda q: q in text)]
        read = c.get("read") or {}
        if not read.get("by") or read.get("by") == rec.get("extracted_by"):
            bad.append(f"{cid}: needs a second reader, not the extractor")
        elif read.get("seal") != seal(c, lean_text, script_text):
            bad.append(f"{cid}: changed since the second reader read it")

    src = sources.get(paper.get("source"))
    if src is None:
        bad.append(f"source {paper.get('source')!r} is not in sources.json")
    else:
        authors = src.get("authors") or [""]
        for name, got, want in (
            ("title", src.get("title"), paper.get("title")),
            ("first author", authors[0], paper.get("first_author")),
            ("year", src.get("year"), paper.get("year")),
            ("identifier", src.get("identifier"), f"arxiv:{paper.get('arxiv')}"),
        ):
            if squash(got) != squash(want):
                bad.append(f"source {name} is {got!r}, the paper's record says {want!r}")

    if card is None:
        return bad + [f"card {rec.get('card')!r} not found"]
    if squash(card.get("connection")) != squash(" ".join(squash(c.get("says")) for c in claims)):
        bad.append("card connection is not exactly the claims' sentences")
    notes = squash(card.get("notes"))
    for need in dict.fromkeys(squash(n) for c in claims for n in c.get("needs") or []):
        if need not in notes:
            bad.append(f"card notes leave out a premise: {need!r}")
    if entry and card.get("label") != ENTRY_LABEL:
        bad.append(f"card label is {card.get('label')}; a paper's card enters at {ENTRY_LABEL}")
    read = rec.get("card_read") or {}
    if not read.get("by") or read.get("by") == rec.get("extracted_by"):
        bad.append("card needs a second reader, not the extractor")
    elif entry and read.get("seal") != card_seal(card, rec.get("rejected")):
        bad.append("card changed since the second reader read it")
    if paper.get("source") not in (card.get("sources") or []):
        bad.append("card does not cite the paper")
    plain = card.get("plain") or {}
    told = " ".join(str(plain.get(k) or "") for k in ("summary", "says", "evidence", "result", "would_change_mind", "why_matters"))
    bad += check_rejected(rec, card, told, text)
    known = numbers(json.dumps([[c.get("says"), c.get("needs")] for c in claims], ensure_ascii=False)
                    + f" {paper.get('arxiv')} {paper.get('year')}")
    for n in sorted(numbers(told) - known):
        bad.append(f"card plain text has a number no claim has: {n}")
    return bad


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--paper-text", type=Path, help="folder with one subfolder of LaTeX per arXiv id")
    ap.add_argument("--base", help="branch to compare with; records already there skip the entry-only rules")
    ap.add_argument("--seals", action="store_true", help="print each claim's current seal and stop")
    args = ap.parse_args(argv)
    sources = {s["id"]: s for s in json.loads((root / "sources" / "sources.json").read_text(encoding="utf-8"))}
    failed = 0
    records = sorted((root / INTAKE).glob("*.yaml"))
    for path in records:
        rec = load(path)
        lean = root / LEAN / str(rec.get("lean") or "")
        lean_text = lean.read_text(encoding="utf-8") if lean.is_file() else ""
        scripts = {str(c["rerun"]): rerun(root, c["rerun"]) for c in rec.get("claims") or [] if c.get("rerun")}
        if args.seals:
            for c in rec.get("claims") or []:
                for flag in reach.wording(c.get("says"), c.get("quote")):
                    print(path.stem, c.get("id"), "look again:", flag)
                print(path.stem, c.get("id"), seal(c, lean_text, scripts.get(str(c.get("rerun")), ("", ""))[0]))
            card = find_card(root, str(rec.get("card")))
            if card is not None:
                print(path.stem, "card", card_seal(card, rec.get("rejected")))
            continue
        arxiv = str((rec.get("paper") or {}).get("arxiv"))
        text = paper_text(args.paper_text, arxiv) if args.paper_text else None
        bad = check(rec, find_card(root, str(rec.get("card"))), sources, lean_text, text,
                    known=base_claims(root, args.base, path) if args.base else None, scripts=scripts)
        failed += bool(bad)
        print(f"{path.stem}: {'pass' if not bad else 'STOP'} ({len(rec.get('claims') or [])} claims)")
        for b in bad:
            print(f"  - {b}")
    return 1 if failed or not records else 0


if __name__ == "__main__":
    sys.exit(main())
