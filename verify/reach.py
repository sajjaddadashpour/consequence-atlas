"""Does a claim reach further than what its source or its test showed?

Checks of the Atlas's heaviest claims found no error inside a Lean proof. The errors were in between: a test of one
quantity used to judge another, a result for one place stated for a whole region, a condition or a "conjecture" left
out, a card that says a bound cuts something when its own record says it removed nothing.

Two tools, with different strength:

- **The form** (``form_problems``) is a rule. The reader writes down what the claim is about and what the source
  measured, and each limit the source puts on it, in words taken from the two texts. Where the words differ, a premise
  must say why the step is fair, and the card prints it. The form cannot know that a region is wider than a country. It
  only makes a reader who widens a claim say so in the open. It is as good as the reader who fills it in.
- **The word screen** (``wording``, ``against_result``) needs no form. It compares two texts by their words and returns
  places to look again. It never decides anything alone.

What each is worth was measured on errors neither was built from (docs/design/checking-kernel.md, "Claims that outrun
their sources"): of press releases that experts judged to overstate their paper, the word screen found 34% and wrongly
flagged 10% of the fair ones. Reading the two texts apart and letting ``strength_problems`` compare the readings found
21 of 30, with 2 of 30 fair ones wrongly flagged. So the form asks for two readers. Signals that did no better than
chance on those errors (hedges, sample words, absolutes, place names) are not in the screen; hedges and sample words
only keep a reader from writing "the source states none" over a quote that says "may" or "mice".

Nothing here writes a record or raises a label.

    python3 -m verify.reach          # places to look again, over the whole Atlas (a work list; keep it off the site)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

KINDS = ("where", "who", "when", "condition", "certainty")
DECISIVE = ("KILLED", "SURVIVED")
# How strongly a text ties one thing to another, weakest first. "describes" ties nothing to anything.
STRENGTHS = ("describes", "no-link", "linked", "may-cause", "causes")


def squash(text: object) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def plain(text: object) -> str:
    """Lower case, no punctuation, no articles: what two phrases must share to count as the same words."""
    return " ".join(w for w in re.findall(r"[^\W_]+", str(text or "").lower()) if w not in ("a", "an", "the"))


def within(phrase: object, text: object) -> bool:
    return bool(plain(phrase)) and f" {plain(phrase)} " in f" {plain(text)} "


# ---------------------------------------------------------------------------------------------
# The word screen


def _any(words: str) -> re.Pattern:
    return re.compile(rf"\b(?:{words})\b", re.IGNORECASE)


CONDITION = _any(r"if|unless|provided|assuming|as long as|only when|in the absence of|under the assumption|limited to")
CERTAINTY = _any(r"conjectur\w*|hypothes[ie]\w*|may|might|could|suggest\w*|indicat\w*|appears?|seems?|possibl[ey]|"
                 r"probabl[ey]|likely|potential(?:ly)?|preliminary|consistent with|estimat\w*|propos\w*")
WHO = _any(r"mice|mouse|rats?|murine|zebrafish|drosophila|flies|blowfl(?:y|ies)|yeast|monkeys?|primates?|in vitro|in vivo|"
           r"cell lines?|cultured|simulat\w+|toy model|women|men|children|infants|adults|elderly|married|volunteers|"
           r"students|patients|participants|colloidal|dark-matter-only")
UP = _any(r"at least|lower bound|floor|minimum|no less than|more than|exceeds?|from below|increas\w*|higher|greater|larger|"
          r"rais\w+|promot\w+|enhanc\w+|activat\w+|gain\w*|improv\w+|upregulat\w+")
DOWN = _any(r"at most|upper bound|ceiling|maximum|no more than|less than|from above|decreas\w*|lower|fewer|smaller|"
            r"reduc\w+|inhibit\w*|suppress\w*|impair\w*|loss|lost|declin\w+|downregulat\w+|prevent\w*")
EFFECT = _any(r"cuts?|kills?|rules? out|excludes?|removes?|eliminates?|narrows?|constrains?|separates?|detects?|shows? an? effect|"
              r"improves?|helps?|beats?|breaks?|changes?")
NOTHING = re.compile(r"\b(?:kills?|cuts?|removes?|excludes?|eliminates?|rules out)\s+(?:0|none|no|nothing)\b"
                     r"|(?<![\d.])0(?:\s*/\s*|\s+of\s+)(?:the\s+)?\d|\bnone of\b|\bno (?:effect|difference|change|improvement)\b", re.IGNORECASE)
_RANGE = re.compile(r"(\d+(?:\.\d+)?)\s*%?\s*(?:to|-|–|and)\s*(\d+(?:\.\d+)?)\s*(%|percent|fold|times)")
_ONE = re.compile(r"(\d+(?:\.\d+)?)\s*(%|percent|fold|times)")
_PER = re.compile(r"\bper ([a-z]+)(?: (\w+(?:ed|sent)))?\b")
# The strength ladder read from words alone; written on 100 labelled pairs, then scored once on 563 others.
NO_LINK = re.compile(r"\b(?:not|no|nor|neither|without)\b.{0,40}\b(?:associat\w*|link\w*|relat\w*|correlat\w*|effect|"
                     r"difference|evidence|benefit|increase\w*|reduce\w*|affect\w*|improve\w*)\b", re.IGNORECASE)
LINKED = _any(r"associat\w*|link(?:s|ed)?|correlat\w*|relat(?:ed|ion|ionship)s?|predict\w*|more likely|less likely|likelihood|"
              r"tend(?:s|ed)?|risk factors?|marker|compared (?:with|to)|had (?:a )?(?:higher|lower|greater)|"
              r"(?:increased|higher|lower|reduced|greater|elevated) (?:risk|odds|rates?|levels?|prevalence|incidence)")
CAUSES = _any(r"caus\w*|leads? to|led to|result(?:s|ed)? in|increas(?:es?|ing)|reduc(?:es?|ing|tion)|improv\w+|prevent\w*|"
              r"protect\w*|boosts?|cuts?|lowers?|raises?|affects?|effects? (?:of|on)|effective\w*|impacts?|influenc\w*|"
              r"makes?|helps?|due to|contribut\w*|trigger\w*|impair\w*|enhanc\w*|decreas(?:es?|ing)|benefits?|damag\w*|"
              r"harm\w*|kills?|stops?|slows?|promot\w*|drives?|because")
MAY = _any(r"may|might|could|can|suggest\w*|potential(?:ly)?|possibl[ey]|appears?|seems?|probabl[ey]|likely to")


def _say(pattern: re.Pattern, text: str) -> str:
    return ", ".join(dict.fromkeys(m.group(0).lower() for m in pattern.finditer(text)))


def limits_in(source: object) -> dict[str, str]:
    """The limits a source's own words show, by kind: a floor on what a reader should have noted, not a full list."""
    text = squash(source)
    found = {"condition": _say(CONDITION, text), "certainty": _say(CERTAINTY, text), "who": _say(WHO, text)}
    return {kind: words for kind, words in found.items() if words}


def strength(text: object) -> str | None:
    """How strongly the words tie one thing to another, or None when they give no sign."""
    t = squash(text)
    if NO_LINK.search(t):
        return "no-link"
    if LINKED.search(t):
        return "linked"
    if CAUSES.search(t):
        return "may-cause" if MAY.search(t) else "causes"
    return None


def wording(claim: object, source: object) -> list[str]:
    """Places where the claim's words reach further than the source's words. Each is a question, not a verdict."""
    c, s = squash(claim), squash(source)
    out: list[str] = []
    sc, ss = strength(c), strength(s)
    if sc and ss and STRENGTHS.index(sc) > STRENGTHS.index(ss):
        out.append(f"strength: the claim reads as {sc!r}, the source as {ss!r}")
    for a, b, words in ((UP, DOWN, "up"), (DOWN, UP, "down")):
        if a.search(c) and not b.search(c) and b.search(s) and not a.search(s):
            out.append(f"direction: the claim points {words} ({_say(a, c)}), the source the other way ({_say(b, s)})")
    spans = _RANGE.findall(s)
    if spans and not _RANGE.search(c) and _ONE.search(c):
        out.append(f"range: the source gives {' to '.join(spans[0][:2])}, the claim one figure")
    per_c, per_s = set(_PER.findall(c.lower())), set(_PER.findall(s.lower()))
    if per_c and per_s and not per_c & per_s:
        out.append("quantity: the two are counted per different things")
    return out


def against_result(statement: object, result: object, verdict: object = None) -> list[str]:
    """A statement that claims an effect, beside a recorded result that found none.

    A KILLED record is left out: there the statement is what was tested, and the verdict already says it failed."""
    if verdict == "KILLED":
        return []
    zero = NOTHING.search(squash(result))
    effect = EFFECT.search(squash(statement))
    if effect and zero and not NOTHING.search(squash(statement)):
        return [f"result: the text says {effect.group(0)!r}, its own record says {zero.group(0)!r}"]
    return []


# ---------------------------------------------------------------------------------------------
# The form


def _pair(name: str, item: dict, claim_text: str, source_text: str, needs: str) -> list[str]:
    bad = []
    if not within(item.get("source"), source_text):
        bad.append(f"{name}: the source's words {item.get('source')!r} are not in the quote")
    if not plain(item.get("claim")):
        return [*bad, f"{name}: the claim leaves out a limit of the source: {item.get('source')!r}"]
    if not within(item.get("claim"), claim_text):
        bad.append(f"{name}: the claim's words {item.get('claim')!r} are not in the claim or its premises")
    if plain(item.get("claim")) != plain(item.get("source")):
        bridge = squash(item.get("bridge"))
        if not bridge:
            bad.append(f"{name}: the claim says {item.get('claim')!r}, the source {item.get('source')!r}; "
                       "no premise says why that is fair")
        elif bridge not in needs:
            bad.append(f"{name}: the premise joining claim and source is not among the claim's premises")
    return bad


def strength_problems(form: dict) -> list[str]:
    """Two people each read one text, without the other text, and say how strong a tie it states. The kernel compares."""
    item = form.get("strength")
    if not isinstance(item, dict):
        return ["reach: strength is missing; have the claim and the quote read apart, by two readers"]
    said, shown = item.get("claim"), item.get("source")
    bad = [f"strength: {v!r} is not one of {', '.join(STRENGTHS)}" for v in (said, shown) if v not in STRENGTHS]
    by = [squash(item.get(k)) for k in ("claim_by", "source_by")]
    if not all(by) or by[0] == by[1]:
        bad.append("strength: the claim and the quote need two different readers, each named")
    if not bad and STRENGTHS.index(said) > STRENGTHS.index(shown):
        bad.append(f"strength: the claim says {said!r}, the source only {shown!r}")
    return bad


def form_problems(claim: dict, quote_ok=None) -> list[str]:
    """Problems with one claim's ``reach`` form; an empty list is a pass.

    ``quote_ok`` says whether a limit's own quote is in the paper, where the paper's text is at hand."""
    form = claim.get("reach")
    if not isinstance(form, dict):
        return ["reach: missing; say what was measured and which limits the source states"]
    needs = squash(" ".join(squash(n) for n in claim.get("needs") or []))
    claim_text, quote = f"{squash(claim.get('says'))} | {needs}", squash(claim.get("quote"))
    bad: list[str] = []
    measured = form.get("measured")
    if isinstance(measured, dict):
        bad += _pair("measured", measured, squash(claim.get("says")), quote, needs)
    else:
        bad.append("reach: measured is missing")
    bad += strength_problems(form)
    given: set[str] = set()
    for item in form.get("limits") or []:
        kind = item.get("kind")
        given.add(kind)
        if kind not in KINDS:
            bad.append(f"reach: unknown kind of limit {kind!r}; use {', '.join(KINDS)}")
        own = squash(item.get("quote"))
        if own and quote_ok is not None and not quote_ok(own):
            bad.append(f"{kind}: the limit's quote is not in the paper")
        bad += _pair(str(kind), item, claim_text, own or quote, needs)
    none = set(form.get("none") or [])
    bad += [f"reach: say what limit the source states on {k!r}, or list it under none" for k in KINDS if k not in given | none]
    bad += [f"reach: {k!r} is both given and under none" for k in KINDS if k in given & none]
    bad += [f"reach: {k!r} is under none, but the quote says {words!r}" for k, words in limits_in(quote).items() if k in none]
    return bad


def measured_problems(record: dict) -> list[str]:
    """A locked test that says what it measured may only decide a claim about that same quantity."""
    m = record.get("measures")
    if not isinstance(m, dict):
        return []
    bad = [] if within(m.get("claim"), record.get("statement")) else ["measures.claim is not in the statement's words"]
    if record.get("verdict") in DECISIVE and plain(m.get("claim")) != plain(m.get("test")) and not squash(m.get("bridge")):
        bad.append(f"the test measured {m.get('test')!r}, the claim is about {m.get('claim')!r}; without a bridge "
                   f"the verdict cannot be {record.get('verdict')}")
    return bad


# ---------------------------------------------------------------------------------------------


def screen(root: Path) -> list[tuple[str, str]]:
    """(record id, place to look again) for every record with a quoted check or a recorded result."""
    from ruamel.yaml import YAML

    out: list[tuple[str, str]] = []
    for path in sorted((root / "atlas").rglob("*.yaml")):
        doc = YAML(typ="safe").load(path.read_text(encoding="utf-8"))
        if not isinstance(doc, dict) or not doc.get("id"):
            continue
        claim = doc.get("statement") or doc.get("connection") or (doc.get("plain") or {}).get("says")
        found = against_result(doc.get("statement"), doc.get("verdict_as_locked"), doc.get("verdict"))
        quotes = " ".join(squash((e.get("evidence") or {}).get("quote")) for e in doc.get("confirmed") or [])
        if quotes.strip():
            found += wording(claim, quotes)
        out += [(doc["id"], f) for f in found]
    return out


def main() -> int:
    for rid, words in screen(Path(__file__).resolve().parents[1]):
        print(f"{rid}: {words}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
