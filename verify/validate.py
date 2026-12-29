"""Validate atlas JSON and YAML against schema/ plus the honesty rules.

Rules enforced here, on top of JSON Schema:

- An unquoted YAML scalar yes/no/on/off/y/n (any case) is rejected. YAML 1.1
  would silently turn those words into booleans. Quote them.
- A card label above CONJECTURE requires a non-blank ``gate`` signature.
  Agents cannot self-promote. FAILED, DEAD-END, and INERT-BY-CONSTRUCTION
  are off the promotion ladder and do not require ``gate``. v0 checks shape
  and verifies the Ed25519 signature against verify/gate/keys/<key_id>.pub.pem (verify/gate/attest.py).
- IMPORTED links cite at least one source id, and every cited id exists in
  sources/. DERIVED-UNDER-ASSUMPTION links have a non-empty assumptions array.
- A link's ``lean`` list (Lean theorems that check its arithmetic) is allowed only on DERIVED and
  DERIVED-UNDER-ASSUMPTION links; each theorem must be declared in lean/AtlasRules, and each of its
  inputs must be one of the link's sources. The Lean workflow checks the theorems' axioms.
- A legacy card (``null_settings`` of ``NOT-RUN``, lock written locally) is
  reported as ``legacy, unverified``. Missing ``label_set_by`` is not an error.
  The label needs recomputation by the gate checker. It may sit at REPRODUCED
  or DIFFERS without ``gate``, and it cannot be promoted past DIFFERS until it
  is rerun with a shuffled null and a server lock.
- IMPORTED links cite at least one source id, and every cited id exists in
  sources/ (one object per file, or an array of them). DERIVED-UNDER-ASSUMPTION
  links have a non-empty assumptions array.
- Card ids are unique. Every ``parents`` id resolves. Only ``card.json`` is
  read under cards/, dead-ends/, and examples/cards/; ``outputs.json`` is not
  validated. The path is ``<engine>/<factor>/<card-id>/card.json`` (flat
  ``.json`` is also accepted). ``factor`` is ``control.changed_factor`` when
  that is one path segment, and the slug in ``family`` when the changed factor
  lists several names.
- A condition may spell a hyphenated dial id with underscores, and may call
  ``Z_fission``.
- atlas/derivations/ has no schema yet and is skipped with a warning.
- Cross-field links live in atlas/crosslinks/ and use schema/crosslink.schema.json.
  A link with claim=cause must have support=mechanism and cite at least one
  source id that exists in sources/ with verified: true. A link with
  support=analogy must be labelled ANALOGY-ONLY with claim=pattern. Every cited
  id must exist in sources/.
- Questions live in atlas/questions/<q-id>.yaml (schema/question.schema.json). A
  question carries no label. Its id must be a rival_set used by at least one
  crosslink; ``card`` must be that set's rival_role=question crosslink and
  ``other`` its rival_role=other crosslink; ``relation`` must match the set. A
  rival set without a question file is a warning until its field migrates it.
- Cross-question links on crosslinks: ``shares_mechanism`` (the ref must be a crosslink, not
  itself; a partner that does not list it back, states the mechanism differently, or a ref listed
  twice is a warning) and ``strains`` (the question must have a file and differ from the card's own).
- Typed links on crosslinks: ``depends_on`` (passes weakness), ``illustrates``
  (examples, each with breaks_if) and ``addresses`` (a question id). Every id
  must resolve; ``addresses`` must equal ``rival_set`` when both are given; one
  id may not be both a dependency and an illustration.
- Weakest link along ``depends_on`` (Causal Kernel v0): a crosslink's label may be
  no stronger than the label of any crosslink or attempt it depends on, on the
  strength axis ESTABLISHED > MAINSTREAM-HYPOTHESIS > CONJECTURE > ANALOGY-ONLY.
  Targets on another axis (atlas links, experiment cards) are not compared.
  ``depends_on`` edges must form no cycle. Legacy untyped ``a.refs``/``b.refs``
  are reported by ``python3 -m verify.weakest_link``, not enforced.
- A question's answers are its rival-set members and the standalone cards whose
  ``addresses`` names it (one answer without a rival set).
- Source identifiers must be well formed (verify/sources_resolve.py: DOI shape,
  arXiv id, ISBN check digit, absolute http(s) URL). A verified bibliographic
  source without an identifier is a warning.
- An optional ``confirmed:`` list (schema/confirmation.schema.json) may sit on links,
  crosslinks, attempts, questions and cards. Every ``confirmed[].team`` must be a team id in
  TEAMS.yaml. A record without the list is valid ("not yet confirmed"). An entry's optional
  ``how`` (proved, sourced, modelled) needs evidence the record can back: proved names theorems
  from the link's own ``lean`` list, none in the borrowed or measured layer, sourced a source the record cites, modelled a script in this
  repository. Confirming never
  changes a label.
- Crosslink ``steps`` must chain (steps[i].to == steps[i+1].from). Under
  claim=cause every step needs support=mechanism (a step without support
  inherits the link's) and a verified source.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError
from referencing import Registry, Resource
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError as RuamelYAMLError
from yaml.scanner import ScannerError
from yaml.tokens import ScalarToken

from verify import reach, sources_resolve, teams
from verify.gate import attest

# Words YAML 1.1 treats as booleans and YAML 1.2 leaves as strings.
# true/false are real booleans in both and are allowed.
YAML11_BOOL_WORDS = frozenset({"yes", "no", "on", "off", "y", "n"})

# Promotion ladder. CONJECTURE is the floor an agent may set.
ABOVE_CONJECTURE = frozenset(
    {
        "REPRODUCED",
        "DIFFERS",
        "ROBUST",
        "KNOWN-MECHANISM",
        "NOVEL-CANDIDATE",
    }
)
# Legacy NOT-RUN cards stop here. Higher labels need a shuffled null and a server lock.
PAST_DIFFERS = frozenset({"ROBUST", "KNOWN-MECHANISM", "NOVEL-CANDIDATE"})
# Names a condition may use besides dial ids. Z_fission is the table-length helper.
CONDITION_HELPERS = frozenset(
    {"min", "floor", "abs", "sqrt", "Z_fission", "true", "false", "and", "or", "not"}
)
# Don't treat the exponent in 2.62e-12 as a name.
CONDITION_IDENT = re.compile(r"(?<![\d.])[A-Za-z_][A-Za-z0-9_-]*")

JSON_TREES: tuple[tuple[str, str], ...] = (
    ("cards", "card"),
    ("dead-ends", "card"),
    ("meanings", "meaning"),
    ("sources", "source"),
    ("examples/cards", "card"),
    ("seeds", "seed"),
)
YAML_TREES: tuple[tuple[str, str], ...] = (
    ("dials", "dial"),
    ("atlas", "atlas"),
    ("examples/atlas", "atlas"),
)
JSON_SUFFIXES = frozenset({".json"})
YAML_SUFFIXES = frozenset({".json", ".yaml", ".yml"})
DATA_SUFFIXES = JSON_SUFFIXES | YAML_SUFFIXES

CARD_PREFIXES = ("examples/cards/", "dead-ends/", "cards/")


@dataclass(frozen=True)
class Issue:
    path: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


@dataclass
class LoadedDocument:
    path: str
    kind: str
    bucket: str
    document: dict


@dataclass
class Report:
    issues: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    documents: list[LoadedDocument] = field(default_factory=list)
    files_checked: int = 0

    @property
    def ok(self) -> bool:
        return not self.issues


def repo_root() -> Path:
    """Directory that contains verify/ and schema/."""
    return Path(__file__).resolve().parents[1]


_GATE_KEYS_DIR: Path = attest.KEYS_DIR
_GATE_ROOT: Path = attest.ROOT


def validate_root(root: Path) -> Report:
    """Validate one atlas root. Fixture trees reuse this repo's schema/."""
    root = root.resolve()
    global _GATE_KEYS_DIR, _GATE_ROOT
    _GATE_KEYS_DIR = root / "verify" / "gate" / "keys"  # public keys that gate signatures must verify against
    _GATE_ROOT = root
    global _LEAN_THEOREMS
    global _LEAN_STATEMENTS
    _LEAN_THEOREMS = None  # read lazily, only when a link names a theorem
    _LEAN_STATEMENTS = None
    report = Report()
    try:
        validators = load_validators(schema_dir_for(root))
    except (OSError, json.JSONDecodeError, SchemaError, KeyError) as exc:
        report.issues.append(Issue("schema", f"could not load schemas: {exc}"))
        return report

    discovered: list[tuple[Path, str]] = []
    for relative, kind in JSON_TREES:
        discovered.extend(_discover(root, relative, kind, JSON_SUFFIXES, report))
    for relative, kind in YAML_TREES:
        discovered.extend(_discover(root, relative, kind, YAML_SUFFIXES, report))

    for path, kind in discovered:
        _validate_file(root, path, kind, validators, report)
    errors, warnings = cross_check(report.documents)
    report.issues.extend(errors)
    report.warnings.extend(warnings)
    report.issues.extend(_confirmed_rules(root, report.documents))
    return report


def _today_utc() -> str:
    # One day of slack, so a check written late in the day in any time zone still passes.
    from datetime import datetime, timedelta, timezone

    return (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y-%m-%d")


def _confirmed_rules(root: Path, documents: list[LoadedDocument]) -> list[Issue]:
    """Every confirmed[].team must be a team id in TEAMS.yaml. The list itself is optional."""
    with_list = [doc for doc in documents if isinstance(doc.document, dict) and "confirmed" in doc.document]
    if not with_list:
        return []
    try:
        known = set(teams.load_teams(root))
    except (OSError, ValueError, RuamelYAMLError) as exc:
        return [Issue(teams.TEAMS_FILE, f"could not read the team registry: {exc}")]
    issues: list[Issue] = []
    for doc in with_list:
        entries = doc.document.get("confirmed")
        if not isinstance(entries, list):
            continue
        for i, entry in enumerate(entries):
            if not isinstance(entry, dict):
                continue
            team = entry.get("team")
            if isinstance(team, str) and team not in known:
                issues.append(
                    Issue(
                        doc.path,
                        f"confirmed[{i}].team {team!r} is not a team id in {teams.TEAMS_FILE} "
                        f"(known: {', '.join(sorted(known))}); add the team there first",
                    )
                )
            date = entry.get("date")
            if date is not None and not isinstance(date, str):
                issues.append(
                    Issue(doc.path, f"confirmed[{i}].date must be quoted text, e.g. date: '2026-12-16'")
                )
            elif isinstance(date, str) and date > _today_utc():
                issues.append(Issue(doc.path, f"confirmed[{i}].date {date!r} is in the future"))
            issues.extend(_check_kind_rules(root, doc, i, entry))
    return issues


def _check_kind_rules(root: Path, doc: LoadedDocument, i: int, entry: dict) -> list[Issue]:
    """confirmed[].how needs evidence that this record can back (the schema checks the shape).

    proved: only on a link, with theorems from its own ``lean`` list (which the link rules check
    are declared, and the Lean workflow checks build on standard axioms), all in the core layer:
    a borrowed or measured theorem proves only the step from its input. sourced: a source id
    the record cites. modelled: a script that exists in this repository."""
    how, ev = entry.get("how"), entry.get("evidence")
    if how is None or not isinstance(ev, dict):
        return []
    data = doc.document
    where = f"confirmed[{i}]"
    issues: list[Issue] = []
    if how == "proved":
        bound = {e.get("theorem") for e in data.get("lean") or [] if isinstance(e, dict)}
        if doc.kind != "link":
            issues.append(Issue(doc.path, f"{where}: how=proved is for links that name Lean theorems; "
                                          f"a {doc.kind} has none"))
        else:
            stray = [t for t in ev.get("theorems") or [] if t not in bound]
            if stray:
                issues.append(Issue(doc.path, f"{where}: how=proved names theorems that are not in this link's "
                                              f"lean list: {', '.join(repr(t) for t in stray)}"))
            layers = {e.get("theorem"): e.get("layer") for e in data.get("lean") or [] if isinstance(e, dict)}
            resting = [t for t in ev.get("theorems") or [] if layers.get(t) in ("borrowed", "measured")]
            if resting:
                listed = ", ".join(f"{t!r} ({layers[t]})" for t in resting)
                issues.append(Issue(doc.path, f"{where}: how=proved names theorems that rest on a cited or "
                                              f"measured input: {listed}; Lean proves only the step from it, "
                                              "so say how the input was checked (sourced or modelled)"))
    elif how == "sourced":
        cited = {s for s in data.get("sources") or [] if isinstance(s, str)}
        if isinstance(ev.get("source"), str) and ev["source"] not in cited:
            issues.append(Issue(doc.path, f"{where}: how=sourced names source {ev['source']!r}, which this "
                                          "record does not cite"))
    elif how == "modelled":
        rerun = ev.get("rerun")
        if isinstance(rerun, str):
            target = (root / rerun).resolve()
            if not (target.is_relative_to(root.resolve()) and target.is_file()):
                issues.append(Issue(doc.path, f"{where}: how=modelled names rerun {rerun!r}, which is not a file "
                                              "in this repository"))
    return issues


def schema_dir_for(root: Path) -> Path:
    local = root / "schema"
    if (local / "card.schema.json").is_file():
        return local
    packaged = repo_root() / "schema"
    if (packaged / "card.schema.json").is_file():
        return packaged
    raise FileNotFoundError(f"no schema directory under {root} or {repo_root()}")


def load_validators(schema_dir: Path) -> dict[str, Draft202012Validator]:
    resources: list[tuple[str, Resource]] = []
    schemas: dict[str, dict] = {}
    for path in sorted(schema_dir.glob("*.json")):
        contents = json.loads(path.read_text(encoding="utf-8"))
        schemas[path.name] = contents
        schema_id = contents.get("$id")
        if isinstance(schema_id, str):
            resources.append((schema_id, Resource.from_contents(contents)))
    registry = Registry().with_resources(resources)
    checker = FormatChecker()
    names = {
        "card": "card.schema.json",
        "meaning": "meaning.schema.json",
        "source": "source.schema.json",
        "dial": "dial.schema.json",
        "link": "link.schema.json",
        "stage": "stage.schema.json",
        "backward": "backward.schema.json",
        "seed": "seed.schema.json",
        "crosslink": "crosslink.schema.json",
        "attempt": "attempt.schema.json",
        "question": "question.schema.json",
    }
    return {
        kind: Draft202012Validator(schemas[filename], registry=registry, format_checker=checker)
        for kind, filename in names.items()
    }


def cross_check(documents: list[LoadedDocument]) -> tuple[list[Issue], list[Issue]]:
    issues: list[Issue] = []
    warnings: list[Issue] = []
    cards = [doc for doc in documents if doc.kind == "card"]
    issues.extend(_unique_card_ids(cards))
    known_ids = {
        doc.document["id"]
        for doc in cards
        if isinstance(doc.document.get("id"), str)
    }
    card_paths = {doc.path for doc in cards}
    for doc in cards:
        card_issues, card_warnings = _card_rules(doc, known_ids)
        issues.extend(card_issues)
        warnings.extend(card_warnings)
    source_ids = {
        doc.document["id"]
        for doc in documents
        if doc.kind == "source" and isinstance(doc.document.get("id"), str)
    }
    dial_ids = {
        doc.document["id"]
        for doc in documents
        if doc.kind == "dial" and isinstance(doc.document.get("id"), str)
    }
    stage_ids = {
        doc.document["id"]
        for doc in documents
        if doc.kind == "stage" and isinstance(doc.document.get("id"), str)
    }
    verified_source_ids = {
        doc.document["id"]
        for doc in documents
        if doc.kind == "source"
        and isinstance(doc.document.get("id"), str)
        and doc.document.get("verified") is True
    }
    for doc in documents:
        if doc.kind == "crosslink":
            issues.extend(_crosslink_rules(doc, source_ids, verified_source_ids))
        elif doc.kind == "link":
            issues.extend(_link_rules(doc, source_ids, dial_ids))
        elif doc.kind == "backward":
            issues.extend(_citation_rules(doc, source_ids, "backward chain"))
        elif doc.kind == "stage":
            issues.extend(_stage_rules(doc, stage_ids))
        elif doc.kind == "seed":
            issues.extend(_seed_rules(doc, card_paths))
        elif doc.kind == "source":
            s_issues, s_warnings = _source_identifier_rules(doc)
            issues.extend(s_issues)
            warnings.extend(s_warnings)
    rival_issues, rival_warnings = _rival_set_rules(
        [doc for doc in documents if doc.kind == "crosslink"]
    )
    issues.extend(rival_issues)
    warnings.extend(rival_warnings)
    warnings.extend(_plain_warnings(documents))
    q_issues, q_warnings = _question_rules(documents)
    issues.extend(q_issues)
    warnings.extend(q_warnings)
    dep_issues, dep_warnings = _depends_on_rules(documents)
    issues.extend(dep_issues)
    warnings.extend(dep_warnings)
    known_atlas_ids = {
        doc.document["id"]
        for doc in documents
        if isinstance(doc.document, dict) and isinstance(doc.document.get("id"), str)
    } | known_ids
    attempts = [doc for doc in documents if doc.kind == "attempt"]
    link_ids = {
        doc.document["id"]
        for doc in documents
        if doc.kind == "link" and isinstance(doc.document.get("id"), str)
    }
    spine_ids = stage_ids | dial_ids | link_ids
    in_rival_set: set[str] = set()
    for doc in documents:
        if doc.kind == "crosslink" and isinstance(doc.document.get("rival_set"), str):
            for side in ("a", "b"):
                part = doc.document.get(side)
                if isinstance(part, dict):
                    in_rival_set.update(r for r in part.get("refs") or [] if isinstance(r, str))
    seen_attempts: dict[str, str] = {}
    for doc in attempts:
        aid = doc.document.get("id")
        if isinstance(aid, str):
            if aid in seen_attempts:
                issues.append(Issue(doc.path, f"attempt id {aid!r} also used by {seen_attempts[aid]}"))
            seen_attempts[aid] = doc.path
        a_issues, a_warnings = _attempt_rules(doc, source_ids, known_atlas_ids, in_rival_set, spine_ids)
        issues.extend(a_issues)
        warnings.extend(a_warnings)
    l_issues, l_warnings = _lineage_rules(attempts, source_ids)
    issues.extend(l_issues)
    warnings.extend(l_warnings)
    return issues, warnings


# Crosslinks that were already status=contested before rival_set existed.
# They only warn until they are placed in a rival_set; remove ids as they migrate.
LEGACY_CONTESTED_WITHOUT_SET = frozenset(
    {
        "x.hist.lalia-536",
        "x.hist.samalas-1257",
        "x.hist.gibrat-explains-zipf",
        "x.physics.lithium-problem-rivals",
        "x.prr.information-geometry-uniqueness",
        "x.zipf-gibrat",
    }
)


def _plain_warnings(documents: list[LoadedDocument]) -> list[Issue]:
    """Plain-English layer: one summary warning per kind for missing blocks, plus wording lints."""
    from .plain import PLAIN_KINDS, check_block, link_type_warnings

    warnings: list[Issue] = []
    counts: dict[str, list[int]] = {}
    for doc in documents:
        if doc.kind == "attempt" and isinstance(doc.document.get("plain"), dict) and not doc.path.startswith("examples/"):
            # Attempts may carry their own block (most rivals keep theirs on the x.attempt.* card); lint it, never count it missing.
            who = doc.document.get("id") if isinstance(doc.document.get("id"), str) else doc.path
            for message in check_block(doc.document):
                warnings.append(Issue(doc.path, f"plain block of {who!r}: {message}"))
            continue
        if doc.kind not in PLAIN_KINDS or doc.path.startswith("examples/"):
            continue
        has = isinstance(doc.document.get("plain"), dict)
        total_missing = counts.setdefault(doc.kind, [0, 0])
        total_missing[0] += 1
        if not has:
            total_missing[1] += 1
            continue
        who = doc.document.get("id") if isinstance(doc.document.get("id"), str) else doc.path
        for message in check_block(doc.document):
            warnings.append(Issue(doc.path, f"plain block of {who!r}: {message}"))
    untagged = 0
    crosslinks = [d for d in documents if d.kind == "crosslink" and not d.path.startswith("examples/")]
    for doc in crosslinks:
        if doc.document.get("link_type") is None:
            untagged += 1
            continue
        who = doc.document.get("id") if isinstance(doc.document.get("id"), str) else doc.path
        for message in link_type_warnings(doc.document):
            warnings.append(Issue(doc.path, f"crosslink {who!r}: {message}"))
    if untagged:
        warnings.append(
            Issue(
                "link_type",
                f"{untagged} of {len(crosslinks)} cross-field links have no link_type yet "
                "(optional for now: causes, constrains, entails, same-mathematics, analogy-only, co-occurs; "
                "count them with: python3 -m verify.plain_report --pairs)",
            )
        )
    names = {"crosslink": "cross-field links", "card": "experiment cards and dead-ends", "link": "atlas links", "dial": "dials"}
    for kind, (total, missing) in counts.items():
        if missing:
            warnings.append(
                Issue(
                    "plain",
                    f"{missing} of {total} {names[kind]} have no plain-English block yet "
                    "(optional for now; list them with: python3 -m verify.plain_report --missing)",
                )
            )
    return warnings


def _rival_set_rules(crosslinks: list[LoadedDocument]) -> tuple[list[Issue], list[Issue]]:
    """Rival answers to one open question share rival_set/rival_role/rivals/relation.

    The schema makes the four fields all-or-none. This pass adds:
    1. every member of a set lists itself, and all members agree on relation and rivals;
    2. every id in rivals is a crosslink carrying the same rival_set;
    3. a set has exactly one rival_role=question and at least one rival_role=other
       (the 'other / not yet proposed' branch), exclusive or combinable;
    4. in an exclusive set no member is ESTABLISHED: ruling rivals out is not
       positive evidence, so a card leaves the set and cites its own evidence first.
       In a combinable set a member may be ESTABLISHED as a mechanism; the open
       question (how much each contributes) lives on the question card;
    5. every crosslink with status=contested belongs to a rival set.
    """
    issues: list[Issue] = []
    warnings: list[Issue] = []
    by_id = {
        doc.document["id"]: doc
        for doc in crosslinks
        if isinstance(doc.document.get("id"), str)
    }
    sets: dict[str, list[LoadedDocument]] = {}
    for doc in crosslinks:
        q = doc.document.get("rival_set")
        if isinstance(q, str):
            sets.setdefault(q, []).append(doc)
    for q, docs in sorted(sets.items()):
        first = docs[0].document
        listed = first.get("rivals") or []
        for doc in docs:
            d = doc.document
            who = d.get("id", doc.path)
            if who not in (d.get("rivals") or []):
                issues.append(Issue(doc.path, f"crosslink {who!r} is in rival_set {q!r} but does not list itself in rivals"))
            if sorted(d.get("rivals") or []) != sorted(listed) or d.get("relation") != first.get("relation"):
                issues.append(
                    Issue(doc.path, f"crosslink {who!r} disagrees with {first.get('id')!r} on rivals or relation for rival_set {q!r}")
                )
        for member in listed:
            target = by_id.get(member)
            if target is None:
                issues.append(Issue(docs[0].path, f"rival_set {q!r} lists {member!r}, which is not a crosslink"))
            elif target.document.get("rival_set") != q:
                issues.append(Issue(target.path, f"crosslink {member!r} is listed in rival_set {q!r} but does not carry rival_set {q!r}"))
        roles = [doc.document.get("rival_role") for doc in docs]
        if roles.count("question") != 1:
            issues.append(Issue(docs[0].path, f"rival_set {q!r} has {roles.count('question')} rival_role=question cards; it needs exactly one"))
        if roles.count("other") < 1:
            issues.append(
                Issue(
                    docs[0].path,
                    f"rival_set {q!r} has no rival_role=other card; every rival set needs an "
                    "'other / not yet proposed' branch, exclusive or combinable",
                )
            )
        for doc in docs:
            if first.get("relation") == "exclusive" and doc.document.get("label") == "ESTABLISHED":
                issues.append(
                    Issue(
                        doc.path,
                        f"crosslink {doc.document.get('id')!r} is a member of exclusive rival_set {q!r} but is labelled ESTABLISHED; "
                        "eliminating rivals is not positive evidence, so take it out of the set and cite direct evidence first",
                    )
                )
    in_a_set = {
        doc.document["id"]
        for doc in crosslinks
        if isinstance(doc.document.get("id"), str) and isinstance(doc.document.get("rival_set"), str)
    }
    for link_id, doc in sorted(by_id.items()):
        if doc.document.get("status") != "contested" or isinstance(doc.document.get("rival_set"), str):
            continue
        related = doc.document.get("related") or []
        # A contested refinement may sit outside the set if it is related to a current member.
        if isinstance(related, list) and any(isinstance(r, str) and r in in_a_set for r in related):
            continue
        message = f"crosslink {link_id!r} has status=contested but is not a member of any rival_set"
        if link_id in LEGACY_CONTESTED_WITHOUT_SET:
            warnings.append(Issue(doc.path, message + " (legacy; migrate it)"))
        else:
            issues.append(Issue(doc.path, message))
    return issues, warnings


def _question_rules(documents: list[LoadedDocument]) -> tuple[list[Issue], list[Issue]]:
    """Questions are hubs with no label; typed links on crosslinks must resolve."""
    issues: list[Issue] = []
    warnings: list[Issue] = []
    crosslinks = [d for d in documents if d.kind == "crosslink" and isinstance(d.document.get("id"), str)]
    questions = [d for d in documents if d.kind == "question" and isinstance(d.document.get("id"), str)]
    by_id = {d.document["id"]: d for d in crosslinks}
    sets: dict[str, list[LoadedDocument]] = {}
    standalone: dict[str, list[LoadedDocument]] = {}
    for d in crosslinks:
        if isinstance(d.document.get("rival_set"), str):
            sets.setdefault(d.document["rival_set"], []).append(d)
        elif isinstance(d.document.get("addresses"), str):
            standalone.setdefault(d.document["addresses"], []).append(d)
    q_ids: dict[str, str] = {}
    for q in questions:
        qid = q.document["id"]
        if qid in q_ids:
            issues.append(Issue(q.path, f"question id {qid!r} also used by {q_ids[qid]}"))
            continue
        q_ids[qid] = q.path
        expected = f"{qid}.yaml"
        if not q.path.endswith("/" + expected):
            issues.append(Issue(q.path, f"question file must be named {expected}"))
        members = sets.get(qid)
        if not members:
            answers = standalone.get(qid)
            if not answers:
                issues.append(
                    Issue(q.path, f"question {qid!r} is not the rival_set of any crosslink and no crosslink addresses it")
                )
                continue
            # A question answered only by standalone cards: card and other must be among the cards
            # that address it (there is no rival set to hold a question hub or an other branch).
            answer_ids = {d.document["id"] for d in answers}
            for key in ("card", "other"):
                ref = q.document.get(key)
                if ref not in answer_ids:
                    issues.append(
                        Issue(q.path, f"question {qid!r}: {key} {ref!r} must be a crosslink that addresses {qid!r} (it has no rival set)")
                    )
            continue
        for key, role in (("card", "question"), ("other", "other")):
            ref = q.document.get(key)
            target = by_id.get(ref) if isinstance(ref, str) else None
            if target is None:
                issues.append(Issue(q.path, f"question {qid!r}: {key} {ref!r} is not a crosslink"))
            elif target.document.get("rival_set") != qid or target.document.get("rival_role") != role:
                issues.append(
                    Issue(q.path, f"question {qid!r}: {key} {ref!r} must be the rival_role={role} crosslink of rival_set {qid!r}")
                )
        relation = members[0].document.get("relation")
        if q.document.get("relation") != relation:
            issues.append(Issue(q.path, f"question {qid!r}: relation {q.document.get('relation')!r} differs from its rival set ({relation!r})"))
    # A standalone card that addresses a question with a rival set would move the question's status
    # without passing the rival-set checks (rival_role, relation, card/other). Join the set instead.
    for qid in sorted(set(standalone) & set(sets)):
        for d in standalone[qid]:
            issues.append(
                Issue(d.path, f"crosslink {d.document['id']!r} addresses {qid!r}, which has a rival set; "
                      "join the rival set (rival_set + rival_role) or drop addresses")
            )
    missing = sorted(set(sets) - set(q_ids))
    if missing:
        warnings.append(
            Issue(
                "atlas/questions",
                f"{len(missing)} rival sets have no question file yet (field seats add them by hand): " + ", ".join(missing),
            )
        )
    known = {d.document["id"] for d in documents if isinstance(d.document, dict) and isinstance(d.document.get("id"), str)}
    for d in crosslinks:
        doc, who = d.document, d.document["id"]
        deps = [r for r in doc.get("depends_on") or [] if isinstance(r, str)]
        ills = [i.get("ref") for i in doc.get("illustrates") or [] if isinstance(i, dict)]
        for ref in deps + ills:
            if ref not in known:
                issues.append(Issue(d.path, f"crosslink {who!r} links to {ref!r}, which does not resolve"))
        for ref in sorted(set(deps) & set(ills)):
            issues.append(Issue(d.path, f"crosslink {who!r} lists {ref!r} as both depends_on and illustrates; pick one"))
        if who in deps or who in ills:
            issues.append(Issue(d.path, f"crosslink {who!r} links to itself"))
        for sm in doc.get("shares_mechanism") or []:
            ref = sm.get("ref") if isinstance(sm, dict) else None
            if ref == who:
                issues.append(Issue(d.path, f"crosslink {who!r} shares a mechanism with itself"))
            elif ref not in by_id:
                issues.append(Issue(d.path, f"crosslink {who!r} shares_mechanism with {ref!r}, which is not a crosslink"))
            else:
                # read as undirected: the partner should list this card back, with the same mechanism text
                back = [x for x in by_id[ref].document.get("shares_mechanism") or [] if isinstance(x, dict) and x.get("ref") == who]
                if not back:
                    warnings.append(Issue(d.path, f"crosslink {who!r} shares_mechanism with {ref!r}, which does not list it back"))
                elif back[0].get("mechanism") != sm.get("mechanism"):
                    warnings.append(Issue(d.path, f"crosslink {who!r} and {ref!r} state their shared mechanism differently"))
        sm_refs = [sm.get("ref") for sm in doc.get("shares_mechanism") or [] if isinstance(sm, dict)]
        for ref in sorted({r for r in sm_refs if sm_refs.count(r) > 1}):
            warnings.append(Issue(d.path, f"crosslink {who!r} lists {ref!r} more than once in shares_mechanism"))
        for stn in doc.get("strains") or []:
            q = stn.get("question") if isinstance(stn, dict) else None
            if q not in q_ids:
                issues.append(Issue(d.path, f"crosslink {who!r} strains {q!r}, which has no file in atlas/questions/"))
            elif q == doc.get("rival_set"):
                issues.append(Issue(d.path, f"crosslink {who!r} strains its own question {q!r}; strains is for other questions"))
        addr = doc.get("addresses")
        if isinstance(addr, str):
            if addr not in q_ids:
                issues.append(Issue(d.path, f"crosslink {who!r} addresses {addr!r}, which has no file in atlas/questions/"))
            if isinstance(doc.get("rival_set"), str) and doc["rival_set"] != addr:
                issues.append(Issue(d.path, f"crosslink {who!r}: addresses {addr!r} differs from rival_set {doc['rival_set']!r}"))
    return issues, warnings


# Strength axis shared by crosslinks and attempts, weakest first.
STRENGTH = ("ANALOGY-ONLY", "CONJECTURE", "MAINSTREAM-HYPOTHESIS", "ESTABLISHED")
STRENGTH_RANK = {label: i for i, label in enumerate(STRENGTH)}

# How a depends_on target on another axis caps the strength of what rests on it.
# Atlas links (provenance axis): labels that say the link is itself unsure cap at CONJECTURE;
# DERIVED and IMPORTED say where a link comes from, not how strong it is, so they set no cap.
LINK_CAP = {"CONJECTURE": "CONJECTURE", "DERIVED-UNDER-ASSUMPTION": "CONJECTURE",
            "CONTESTED": "CONJECTURE", "ASSUMED": "CONJECTURE"}
# Experiment cards (promotion ladder): an unsigned CONJECTURE card caps at CONJECTURE. A FAILED,
# DEAD-END or INERT-BY-CONSTRUCTION card did not show the mechanism; resting on one is flagged
# (a warning, not an error: a claim that something does NOT happen may cite a failed run).
# REPRODUCED sets no cap: a toy reproduction shows a mechanism, it is not a strength label.
CARD_CAP = {"CONJECTURE": "CONJECTURE"}
CARD_DEAD = frozenset({"FAILED", "DEAD-END", "INERT-BY-CONSTRUCTION"})


def dependency_cap(kind: str, label: object) -> tuple[str, str | None]:
    """How a depends_on target limits what rests on it.

    ("rank", L)  the dependent's label must be no stronger than L (strength axis);
    ("dead", L)  the target is a failed / dead-end / inert experiment card (labelled L);
    ("none", L)  no cap: a target on another axis whose label says nothing about strength.
    """
    lab = label if isinstance(label, str) else None
    if kind in ("crosslink", "attempt") and lab in STRENGTH_RANK:
        return "rank", lab
    if kind == "link" and lab in LINK_CAP:
        return "rank", LINK_CAP[lab]
    if kind == "card" and lab in CARD_CAP:
        return "rank", CARD_CAP[lab]
    if kind == "card" and lab in CARD_DEAD:
        return "dead", lab
    return "none", lab


def _depends_on_rules(documents: list[LoadedDocument]) -> tuple[list[Issue], list[Issue]]:
    """Causal Kernel v0: weakest link along typed depends_on, and no depends_on cycle.

    Only depends_on passes weakness (addresses, rival_set, rivals and illustrates never do). Targets
    on another axis are capped by dependency_cap(): an atlas link labelled CONJECTURE,
    DERIVED-UNDER-ASSUMPTION, CONTESTED or ASSUMED, or a CONJECTURE experiment card, caps the
    dependent at CONJECTURE (error if stronger); resting on a FAILED / DEAD-END / INERT card is a
    warning; DERIVED / IMPORTED links, REPRODUCED cards and other kinds set no cap and are counted
    by python3 -m verify.weakest_link as uncapped cross-axis refs. Unresolved ids are reported by
    _question_rules.
    """
    issues: list[Issue] = []
    warnings: list[Issue] = []
    by_id: dict[str, LoadedDocument] = {}
    for d in documents:
        if isinstance(d.document, dict) and isinstance(d.document.get("id"), str):
            by_id.setdefault(d.document["id"], d)
    edges: dict[str, list[str]] = {}
    paths: dict[str, str] = {}
    for d in documents:
        if d.kind != "crosslink" or not isinstance(d.document.get("id"), str):
            continue
        deps = d.document.get("depends_on")
        if not isinstance(deps, list):
            continue
        who, label = d.document["id"], d.document.get("label")
        edges[who] = [r for r in deps if isinstance(r, str) and r != who]
        paths[who] = d.path
        if label not in STRENGTH_RANK:
            continue
        for ref in edges[who]:
            target = by_id.get(ref)
            if target is None:
                continue
            t_label = target.document.get("label")
            mode, cap = dependency_cap(target.kind, t_label)
            if mode == "dead":
                warnings.append(
                    Issue(d.path, f"crosslink {who!r} depends_on {ref!r}, an experiment card labelled {cap}; "
                          "a failed run cannot support a positive claim (move it to illustrates, or keep it "
                          "only if the claim is that the mechanism does not occur)")
                )
            elif mode == "rank" and STRENGTH_RANK[label] > STRENGTH_RANK[cap]:
                via = "" if cap == t_label else f" (a {target.kind} labelled {t_label}, which caps at {cap})"
                issues.append(
                    Issue(
                        d.path,
                        f"crosslink {who!r} is {label} but depends_on {ref!r}, which is {cap}{via}; "
                        "a claim can be no stronger than what it depends on (lower the label, or "
                        "move the ref to illustrates/rivals if it is not a premise)",
                    )
                )
    # Cycle check (iterative DFS, white/grey/black). Each cycle is reported once, at its first node.
    state: dict[str, int] = {}
    reported: set[frozenset[str]] = set()
    for start in sorted(edges):
        if state.get(start):
            continue
        stack: list[tuple[str, int]] = [(start, 0)]
        trail: list[str] = []
        while stack:
            node, i = stack.pop()
            if i == 0:
                state[node] = 1
                trail.append(node)
            nexts = edges.get(node, [])
            if i < len(nexts):
                stack.append((node, i + 1))
                nxt = nexts[i]
                if state.get(nxt, 0) == 0:
                    stack.append((nxt, 0))
                elif state[nxt] == 1:
                    cycle = trail[trail.index(nxt):]
                    key = frozenset(cycle)
                    if key not in reported:
                        reported.add(key)
                        loop = " -> ".join(cycle + [nxt])
                        issues.append(Issue(paths.get(nxt, nxt), f"depends_on cycle: {loop}"))
            else:
                state[node] = 2
                trail.pop()
    return issues, warnings


def _source_identifier_rules(doc: LoadedDocument) -> tuple[list[Issue], list[Issue]]:
    data = doc.document
    ident = data.get("identifier")
    if isinstance(ident, str):
        return [Issue(doc.path, f"source {data.get('id')!r}: {p}") for p in sources_resolve.problems(ident)], []
    if data.get("verified") is True and data.get("kind", "bibliographic") == "bibliographic":
        return [], [Issue(doc.path, f"source {data.get('id')!r} is verified but has no identifier a reader can open")]
    return [], []


def _attempt_rules(
    doc: LoadedDocument,
    source_ids: set[str],
    known_ids: set[str],
    in_rival_set: set[str],
    spine_ids: set[str] | None = None,
) -> tuple[list[Issue], list[Issue]]:
    """Rules for atlas/attempts/ that a schema cannot express.

    - cited source ids must exist in sources/;
    - rival sets are not expressed here: they live on crosslinks (rival_set / rival_role /
      rivals / relation, checked by _rival_set_rules). An attempt with status=contested
      must be pointed at (a.refs or b.refs) by a crosslink that sits in a rival_set;
    - a test-record needs test.lock and verdict_as_locked (the locked wording, never relabelled);
    - a record that says what its test measured (measures) decides only a claim about that quantity;
    - fringe entries cannot be graded above CONJECTURE;
    - related ids that are not in this tree are warnings (they may live on another branch);
    - each explains.target must be a stage, dial or atlas link id (the causal spine), named once.
    """
    data = doc.document
    who = data.get("id") if isinstance(data.get("id"), str) else doc.path
    issues: list[Issue] = []
    warnings: list[Issue] = []
    for item in data.get("sources") or []:
        if isinstance(item, str) and item not in source_ids:
            issues.append(Issue(doc.path, f"attempt {who!r} cites source id {item!r} that is not in sources/"))
    status = data.get("status")
    label = data.get("label")
    if status == "contested" and who not in in_rival_set:
        issues.append(
            Issue(doc.path, f"attempt {who!r} has status=contested but no rival-set crosslink points to it")
        )
    if data.get("kind") == "test-record":
        test = data.get("test") if isinstance(data.get("test"), dict) else {}
        if not test.get("lock"):
            issues.append(Issue(doc.path, f"test-record {who!r} needs test.lock"))
        if not data.get("verdict_as_locked"):
            issues.append(Issue(doc.path, f"test-record {who!r} needs verdict_as_locked"))
    issues += [Issue(doc.path, f"attempt {who!r}: {problem}") for problem in reach.measured_problems(data)]
    if data.get("fringe") is True and label in {"ESTABLISHED", "MAINSTREAM-HYPOTHESIS"}:
        issues.append(Issue(doc.path, f"attempt {who!r} is fringe, so it cannot be {label}"))
    if data.get("verdict") == "OPEN" and data.get("kind") in {"test-record", "hypothesis"}:
        issues.append(Issue(doc.path, f"attempt {who!r}: OPEN is for programs; use PENDING"))
    for ref in data.get("related") or []:
        if isinstance(ref, str) and ref not in known_ids:
            warnings.append(Issue(doc.path, f"attempt {who!r} relates to {ref!r}, which is not in this tree"))
    seen_targets: set[str] = set()
    for item in data.get("explains") or []:
        target = item.get("target") if isinstance(item, dict) else None
        if not isinstance(target, str):
            continue
        if spine_ids is not None and target not in spine_ids:
            issues.append(
                Issue(doc.path, f"attempt {who!r} explains {target!r}, which is not a stage, dial or atlas link id")
            )
        if target in seen_targets:
            issues.append(Issue(doc.path, f"attempt {who!r} names explains target {target!r} twice"))
        seen_targets.add(target)
    return issues, warnings


LINEAGE_ACYCLIC = ("descends-from", "reduces-to")
LINEAGE_KILL_VERDICTS = frozenset({"KILLED"})


def _lineage_rules(attempts: list[LoadedDocument], source_ids: set[str]) -> tuple[list[Issue], list[Issue]]:
    """Rules for the `lineage` family tree on attempts (see atlas/attempts/LINEAGE.md).

    - every `to` names an attempt in this tree; no self-edges; no duplicate (type, to);
    - descends-from and reduces-to are each acyclic;
    - shares-prediction is undirected: declare it on one side only, with a `prediction`;
    - killed-by names its `experiment` and at least one source (sources/ id or external_ref);
      on an attempt whose verdict is not KILLED it must say which `part` was killed;
    - basis=cited needs a `sources` entry; every cited source id must exist;
    - `experiment`/`evidence_kind`/`part` only on killed-by, `prediction` only on shares-prediction.
    One summary warning lists KILLED programs that do not yet name their killer (test records
    are killed by their own locked run, so they are not listed).
    """
    issues: list[Issue] = []
    warnings: list[Issue] = []
    by_id: dict[str, LoadedDocument] = {}
    for doc in attempts:
        aid = doc.document.get("id")
        if isinstance(aid, str):
            by_id.setdefault(aid, doc)
    graph: dict[str, dict[str, set[str]]] = {t: {} for t in LINEAGE_ACYCLIC}
    shares: dict[tuple[str, str], str] = {}
    for doc in attempts:
        data = doc.document
        who = data.get("id")
        edges = data.get("lineage")
        if not isinstance(who, str) or not isinstance(edges, list):
            continue
        seen: set[tuple[str, str]] = set()
        for edge in edges:
            if not isinstance(edge, dict):
                continue
            etype = edge.get("type")
            target = edge.get("to")
            label = f"attempt {who!r} lineage {etype}"
            if isinstance(target, str):
                label += f" -> {target!r}"
                if target == who:
                    issues.append(Issue(doc.path, f"{label}: an attempt cannot point at itself"))
                elif target not in by_id:
                    issues.append(Issue(doc.path, f"{label}: no attempt with that id"))
            elif etype != "killed-by":
                issues.append(Issue(doc.path, f"{label}: needs `to`"))
            key = (str(etype), str(target if target is not None else edge.get("experiment")))
            if key in seen:
                issues.append(Issue(doc.path, f"{label}: listed twice"))
            seen.add(key)
            for item in edge.get("sources") or []:
                if isinstance(item, str) and item not in source_ids:
                    issues.append(Issue(doc.path, f"{label}: source id {item!r} is not in sources/"))
            if edge.get("basis") == "cited" and not edge.get("sources"):
                issues.append(Issue(doc.path, f"{label}: basis=cited needs `sources`"))
            if etype != "killed-by":
                for field in ("experiment", "evidence_kind", "part"):
                    if field in edge:
                        issues.append(Issue(doc.path, f"{label}: `{field}` is only for killed-by"))
            if etype != "shares-prediction" and "prediction" in edge:
                issues.append(Issue(doc.path, f"{label}: `prediction` is only for shares-prediction"))
            if etype == "killed-by":
                if not edge.get("experiment"):
                    issues.append(Issue(doc.path, f"{label}: killed-by needs `experiment`"))
                if not edge.get("sources") and not edge.get("external_refs"):
                    issues.append(Issue(doc.path, f"{label}: killed-by needs `sources` or `external_refs`"))
                if data.get("verdict") not in LINEAGE_KILL_VERDICTS and not edge.get("part"):
                    issues.append(
                        Issue(doc.path, f"{label}: verdict is {data.get('verdict')}, so say which `part` was killed")
                    )
            elif etype == "shares-prediction":
                if not edge.get("prediction"):
                    issues.append(Issue(doc.path, f"{label}: shares-prediction needs `prediction`"))
                if isinstance(target, str):
                    pair = (who, target)
                    if (target, who) in shares:
                        issues.append(
                            Issue(doc.path, f"{label}: already declared on {target!r}; keep it on one side")
                        )
                    shares[pair] = doc.path
            elif etype in graph and isinstance(target, str):
                graph[etype].setdefault(who, set()).add(target)
    for etype, adj in graph.items():
        cycle = _find_cycle(adj)
        if cycle:
            path = by_id[cycle[0]].path if cycle[0] in by_id else "atlas/attempts"
            issues.append(Issue(path, f"lineage {etype} has a cycle: {' -> '.join(cycle)}"))
    unnamed = sorted(
        doc.document["id"]
        for doc in attempts
        if doc.document.get("verdict") in LINEAGE_KILL_VERDICTS
        and doc.document.get("kind") == "program"
        and isinstance(doc.document.get("id"), str)
        and not any(
            isinstance(e, dict) and e.get("type") == "killed-by" for e in doc.document.get("lineage") or []
        )
    )
    if unnamed:
        warnings.append(
            Issue(
                "atlas/attempts",
                f"lineage: {len(unnamed)} KILLED programs do not name their killer yet (add a killed-by edge): "
                + ", ".join(unnamed),
            )
        )
    return issues, warnings


def _find_cycle(adj: dict[str, set[str]]) -> list[str] | None:
    """First directed cycle in adj as [a, b, ..., a], or None."""
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(node: str) -> list[str] | None:
        state[node] = 1
        stack.append(node)
        for nxt in sorted(adj.get(node, ())):
            if state.get(nxt) == 1:
                return stack[stack.index(nxt):] + [nxt]
            if nxt not in state:
                found = visit(nxt)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None

    for start in sorted(adj):
        if start not in state:
            found = visit(start)
            if found:
                return found
    return None


def yaml11_bool_issues(text: str, path: str) -> list[Issue]:
    """Plain scalars YAML 1.1 would coerce to bool. Quoted scalars are kept.

    ``true`` and ``false`` are real booleans in YAML 1.2 and are not flagged.
    """
    issues: list[Issue] = []
    try:
        tokens = list(yaml.scan(text))
    except (ScannerError, yaml.YAMLError) as exc:
        return [Issue(path, f"YAML parse error: {exc}")]
    for token in tokens:
        if not isinstance(token, ScalarToken) or not token.plain:
            continue
        if token.value.lower() not in YAML11_BOOL_WORDS:
            continue
        line = token.start_mark.line + 1
        column = token.start_mark.column + 1
        issues.append(
            Issue(
                path,
                (
                    f"line {line}, column {column}: unquoted YAML scalar {token.value!r} "
                    "would be a boolean under YAML 1.1 (yes/no/on/off/y/n, any case); quote it"
                ),
            )
        )
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="verify",
        description="Validate the Consequence Atlas data layer.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Atlas root to validate (default: the repository that contains verify/).",
    )
    args = parser.parse_args(argv)
    root = (args.root or repo_root()).resolve()
    report = validate_root(root)
    for warning in report.warnings:
        print(f"warning: {warning}")
    if report.issues:
        for issue in report.issues:
            print(issue, file=sys.stderr)
        print(f"{len(report.issues)} problem(s) in {root}", file=sys.stderr)
        return 1
    if report.warnings:
        print(f"valid ({report.files_checked} files, {len(report.warnings)} warnings)")
    else:
        print(f"valid ({report.files_checked} files)")
    return 0


def _discover(
    root: Path,
    relative: str,
    kind: str,
    allowed: frozenset[str],
    report: Report,
) -> list[tuple[Path, str]]:
    directory = root.joinpath(*relative.split("/"))
    if not directory.is_dir():
        return []
    found: list[tuple[Path, str]] = []
    for path in sorted(p for p in directory.rglob("*") if p.is_file()):
        rel = path.relative_to(root)
        if any(part.startswith(".") for part in rel.parts):
            continue
        if kind == "card" and path.name == "outputs.json":
            continue
        suffix = path.suffix.lower()
        rel_posix = rel.as_posix()
        if rel_posix.startswith("atlas/derivations/") and suffix in DATA_SUFFIXES:
            report.files_checked += 1
            report.warnings.append(Issue(rel_posix, "no schema yet; skipped"))
            continue
        if suffix not in allowed:
            if suffix in DATA_SUFFIXES:
                report.files_checked += 1
                report.issues.append(
                    Issue(
                        rel.as_posix(),
                        f"{suffix} files are not accepted here; expected {' or '.join(sorted(allowed))}",
                    )
                )
            continue
        found.append((path, kind))
    return found


def _validate_file(
    root: Path,
    path: Path,
    kind: str,
    validators: dict[str, Draft202012Validator],
    report: Report,
) -> None:
    rel = path.relative_to(root).as_posix()
    report.files_checked += 1
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        report.issues.append(Issue(rel, f"not valid UTF-8: {exc}"))
        return

    suffix = path.suffix.lower()
    if suffix in {".yaml", ".yml"}:
        traps = yaml11_bool_issues(text, rel)
        if traps:
            report.issues.extend(traps)
            return
        try:
            data = _load_yaml(text)
        except (RuamelYAMLError, ValueError) as exc:
            report.issues.append(Issue(rel, f"YAML parse error: {exc}"))
            return
    else:
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            report.issues.append(Issue(rel, f"JSON parse error: line {exc.lineno}: {exc.msg}"))
            return

    if kind == "source" and isinstance(data, list):
        _validate_source_list(rel, data, validators["source"], report)
        return

    if not isinstance(data, dict):
        report.issues.append(Issue(rel, "document must be a JSON object"))
        return

    if kind == "atlas":
        parts = Path(rel).parts
        if "crosslinks" in parts:
            kind = "crosslink"
        elif "attempts" in parts:
            kind = "attempt"
        elif "questions" in parts:
            kind = "question"
        elif "stages" in parts:
            kind = "stage"
        elif "backward" in parts:
            kind = "backward"
        else:
            kind = _classify_atlas(data) or ""
            if not kind:
                report.issues.append(
                    Issue(
                        rel,
                        "no matching schema; atlas files must be a link (from, to), a dial (range, scale), a stage, or a backward chain",
                    )
                )
                return

    _schema_issues(validators[kind], data, rel, report)
    report.documents.append(
        LoadedDocument(path=rel, kind=kind, bucket=_bucket(rel, kind), document=data)
    )


def _load_yaml(text: str) -> object:
    loader = YAML(typ="safe")
    documents = list(loader.load_all(text))
    while documents and documents[-1] is None:
        documents.pop()
    if len(documents) != 1:
        raise ValueError(f"expected one YAML document, found {len(documents)}")
    return documents[0]


def _classify_atlas(document: dict) -> str | None:
    if "from" in document and "to" in document:
        return "link"
    if "range" in document and "scale" in document:
        return "dial"
    return None


def _bucket(path: str, kind: str) -> str:
    if path.startswith("examples/"):
        return "examples"
    if path.startswith("dead-ends/"):
        return "dead-ends"
    if path.startswith("cards/"):
        return "cards"
    if path.startswith("meanings/"):
        return "meanings"
    if path.startswith("sources/") or kind == "source":
        return "sources"
    if path.startswith("seeds/") or kind == "seed":
        return "seeds"
    if path.startswith("dials/") or kind == "dial":
        return "dials"
    if kind == "stage":
        return "stages"
    if kind == "backward":
        return "backward"
    if kind == "link":
        return "links"
    if kind == "crosslink":
        return "crosslinks"
    if kind == "attempt":
        return "attempts"
    if kind == "question":
        return "questions"
    return "atlas"


def _schema_issues(validator: Draft202012Validator, document: object, path: str, report: Report) -> None:
    for error in sorted(validator.iter_errors(document), key=lambda err: list(err.absolute_path)):
        location = "/" + "/".join(str(part) for part in error.absolute_path)
        if not location.strip("/"):
            location = "(root)"
        report.issues.append(Issue(path, f"{location}: {error.message}"))


def _validate_source_list(
    path: str,
    entries: list,
    validator: Draft202012Validator,
    report: Report,
) -> None:
    for index, item in enumerate(entries):
        item_path = f"{path}#/{index}"
        if not isinstance(item, dict):
            report.issues.append(Issue(item_path, "source entry must be a JSON object"))
            continue
        source_id = item.get("id")
        if isinstance(source_id, str):
            item_path = f"{path}#/{source_id}"
        _schema_issues(validator, item, item_path, report)
        report.documents.append(
            LoadedDocument(path=item_path, kind="source", bucket="sources", document=item)
        )


def _unique_card_ids(cards: list[LoadedDocument]) -> list[Issue]:
    by_id: dict[str, list[str]] = {}
    for doc in cards:
        card_id = doc.document.get("id")
        if isinstance(card_id, str):
            by_id.setdefault(card_id, []).append(doc.path)
    issues: list[Issue] = []
    for card_id, paths in sorted(by_id.items()):
        if len(paths) > 1:
            listed = ", ".join(paths)
            issues.append(Issue(paths[0], f"duplicate card id {card_id!r} at {listed}"))
    return issues


def _card_rules(doc: LoadedDocument, known_ids: set[str]) -> tuple[list[Issue], list[Issue]]:
    issues: list[Issue] = []
    warnings: list[Issue] = []
    data = doc.document
    gate_issues, gate_warnings = _gate_rule(doc)
    issues.extend(gate_issues)
    warnings.extend(gate_warnings)
    parents = data.get("parents", [])
    if isinstance(parents, list):
        for parent in parents:
            if isinstance(parent, str) and parent not in known_ids:
                issues.append(
                    Issue(doc.path, f"parent id {parent!r} does not resolve to a card")
                )
    issues.extend(_path_rule(doc))
    return issues, warnings


_LEGACY_CACHE: dict[Path, set[tuple[str, str]] | None] = {}


def _legacy_allowlist(root: Path) -> set[tuple[str, str]] | None:
    """(card_id, label) pairs frozen in verify/legacy_unverified.tsv, or None if the root has no list."""
    if root not in _LEGACY_CACHE:
        p = root / "verify" / "legacy_unverified.tsv"
        if p.is_symlink():
            _LEGACY_CACHE[root] = set()  # fail closed: a linked list is treated as empty
        elif not p.is_file():
            # The real repository fails closed if the list is deleted; test fixture roots without one keep the old rule.
            _LEGACY_CACHE[root] = set() if root == attest.ROOT.resolve() else None
        else:
            rows = set()
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.strip() and not line.startswith("#"):
                    cid, _, lab = line.partition("\t")
                    rows.add((cid.strip(), lab.strip()))
            _LEGACY_CACHE[root] = rows
    return _LEGACY_CACHE[root]


def _gate_rule(doc: LoadedDocument) -> tuple[list[Issue], list[Issue]]:
    label = doc.document.get("label")
    allow = _legacy_allowlist(_GATE_ROOT)
    if (_legacy_unverified(doc.document) and label in ABOVE_CONJECTURE and allow is not None
            and (doc.document.get("id"), label) not in allow):
        problems = attest.verify_gate_block(doc.document, _GATE_KEYS_DIR, (_GATE_ROOT / doc.path).parent)
        if not problems:
            return [], []
        return [Issue(doc.path, f"label {label!r} with control.null_settings NOT-RUN is not in verify/legacy_unverified.tsv: "
                                "the legacy path is frozen, so a new or raised card needs a gate signature that verifies "
                                f"({'; '.join(problems)}). Agents cannot self-promote.")], []
    if _legacy_unverified(doc.document):
        warning = Issue(doc.path, _legacy_message(label))
        if label in PAST_DIFFERS:
            return [Issue(doc.path, _past_differs_message(label))], [warning]
        return [], [warning]
    has_gate = doc.document.get("gate") is not None
    if label not in ABOVE_CONJECTURE and not has_gate:
        return [], []
    problems = attest.verify_gate_block(doc.document, _GATE_KEYS_DIR, (_GATE_ROOT / doc.path).parent)
    if not problems:
        return [], []
    if label in ABOVE_CONJECTURE:
        lead = f"label {label!r} is above CONJECTURE and requires a gate signature that verifies against a published key"
    else:
        lead = "gate block does not verify"
    return [Issue(doc.path, f"{lead}: {'; '.join(problems)}. Agents cannot self-promote.")], []


def _legacy_unverified(card: dict) -> bool:
    """A sweep card whose null arm was not run. Its lock is local, not a server lock."""
    control = card.get("control")
    if not isinstance(control, dict):
        return False
    null_settings = control.get("null_settings")
    if not isinstance(null_settings, str):
        return False
    return null_settings == "NOT-RUN" or null_settings.startswith("NOT-RUN:") or null_settings.startswith("NOT-RUN ")


def _legacy_message(label: object) -> str:
    shown = label if isinstance(label, str) else "unset"
    return (
        f"legacy, unverified: label {shown!r} needs recomputation by the gate checker. "
        "null_settings is NOT-RUN and the lock is local, so this label is not a promotion "
        "and the card cannot be promoted past DIFFERS until it is rerun with a shuffled null and a server lock."
    )


def _past_differs_message(label: object) -> str:
    return (
        f"label {label!r} is past DIFFERS, but null_settings is NOT-RUN and the lock is local. "
        "This card cannot be promoted past DIFFERS until it is rerun with a shuffled null and a server lock."
    )


def _path_rule(doc: LoadedDocument) -> list[Issue]:
    relative = _card_relative(doc.path)
    if relative is None:
        return [Issue(doc.path, "card is outside cards/, dead-ends/, and examples/cards/")]
    data = doc.document
    engine = _segment(data, ("engine", "name"))
    raw_factor = _segment(data, ("control", "changed_factor"))
    card_id = data.get("id")
    if not isinstance(engine, str) or not isinstance(raw_factor, str) or not isinstance(card_id, str):
        return [
            Issue(
                doc.path,
                "card path cannot be checked until id, engine.name, and control.changed_factor are strings",
            )
        ]
    if not _single_segment(engine) or not _single_segment(card_id):
        return [
            Issue(
                doc.path,
                "engine.name and id must each be a single path segment so the card can live at <engine>/<factor>/<card-id>",
            )
        ]
    factor = _factor_segment(data)
    if factor is None:
        return [
            Issue(
                doc.path,
                "card path needs one path segment for the factor: control.changed_factor, "
                "or the slug after / in family when that factor lists several names",
            )
        ]
    expected = {
        f"{engine}/{factor}/{card_id}.json",
        f"{engine}/{factor}/{card_id}/card.json",
    }
    if relative in expected:
        return []
    shown = " or ".join(sorted(expected))
    return [
        Issue(
            doc.path,
            (
                f"card path must be {shown} "
                f"(engine.name={engine!r}, factor={factor!r}, control.changed_factor={raw_factor!r}, id={card_id!r}); "
                f"found {relative!r}"
            ),
        )
    ]


def _factor_segment(card: dict) -> str | None:
    """Directory factor. A comma- or colon-separated changed_factor is not a path segment."""
    raw = _segment(card, ("control", "changed_factor"))
    if isinstance(raw, str) and _path_segment(raw):
        return raw
    family = card.get("family")
    if isinstance(family, str) and "/" in family:
        slug = family.split("/", 1)[1]
        if _path_segment(slug):
            return slug
    return None


def _path_segment(value: str) -> bool:
    if not _single_segment(value):
        return False
    return not any(char in value for char in ",: \t")


def _card_relative(path: str) -> str | None:
    for prefix in CARD_PREFIXES:
        if path.startswith(prefix):
            return path[len(prefix) :]
    return None


def _segment(document: dict, keys: tuple[str, ...]) -> object:
    current: object = document
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def _single_segment(value: str) -> bool:
    return bool(value) and value not in {".", ".."} and "/" not in value and "\\" not in value


_LEAN_THEOREMS: set[str] | None = None
_LEAN_STATEMENTS: set[str] | None = None
LEAN_LABELS = frozenset({"DERIVED", "DERIVED-UNDER-ASSUMPTION"})


def _lean_theorems() -> set[str]:
    global _LEAN_THEOREMS
    if _LEAN_THEOREMS is None:
        from verify.lean_index import declared_theorems

        _LEAN_THEOREMS = declared_theorems(_GATE_ROOT if _GATE_ROOT is not None else repo_root())
    return _LEAN_THEOREMS


def _lean_statements() -> set[str]:
    global _LEAN_STATEMENTS
    if _LEAN_STATEMENTS is None:
        from verify.lean_index import declared_statements

        _LEAN_STATEMENTS = declared_statements(_GATE_ROOT if _GATE_ROOT is not None else repo_root())
    return _LEAN_STATEMENTS


def _lean_binding_rules(doc: LoadedDocument, who: str) -> list[Issue]:
    """A link's ``lean`` list: only on DERIVED links, each theorem declared, inputs among its sources."""
    data = doc.document
    binding = data.get("lean")
    if binding is None:
        return []
    issues: list[Issue] = []
    if data.get("label") not in LEAN_LABELS:
        issues.append(Issue(doc.path, f"link {who!r} names Lean theorems but is labelled "
                                      f"{data.get('label')!r}; only DERIVED and DERIVED-UNDER-ASSUMPTION links may"))
    if not isinstance(binding, list):
        return issues  # the schema reports the shape
    cited = {s for s in data.get("sources") or [] if isinstance(s, str)}
    declared = _lean_theorems()
    for entry in binding:
        if not isinstance(entry, dict):
            continue
        name = entry.get("theorem")
        if isinstance(name, str) and name not in declared:
            issues.append(Issue(doc.path, f"link {who!r} names Lean theorem {name!r}, which is not declared "
                                          "in lean/AtlasRules"))
        stmt = entry.get("statement")
        if isinstance(stmt, str) and stmt not in _lean_statements():
            issues.append(Issue(doc.path, f"link {who!r} names Lean statement {stmt!r}, which is not declared "
                                          "in lean/AtlasRules/Statements"))
        stray = [i for i in entry.get("inputs") or [] if isinstance(i, str) and i not in cited]
        if stray:
            listed = ", ".join(repr(i) for i in stray)
            issues.append(Issue(doc.path, f"link {who!r}: Lean theorem {name!r} lists inputs that are not among "
                                          f"the link's sources: {listed}"))
    return issues


def _link_rules(doc: LoadedDocument, source_ids: set[str], dial_ids: set[str]) -> list[Issue]:
    data = doc.document
    label = data.get("label")
    link_id = data.get("id")
    who = link_id if isinstance(link_id, str) else doc.path
    issues: list[Issue] = []
    if label == "DERIVED-UNDER-ASSUMPTION":
        assumptions = data.get("assumptions")
        if not isinstance(assumptions, list) or len(assumptions) == 0:
            issues.append(
                Issue(
                    doc.path,
                    f"DERIVED-UNDER-ASSUMPTION link {who!r} must list a non-empty assumptions array",
                )
            )
    if label == "IMPORTED":
        issues.extend(_imported_sources(doc.path, who, data.get("sources"), source_ids))
    issues.extend(_lean_binding_rules(doc, who))
    issues.extend(_condition_rules(doc, dial_ids))
    return issues


def _crosslink_rules(
    doc: LoadedDocument, source_ids: set[str], verified_source_ids: set[str]
) -> list[Issue]:
    """claim=cause needs a mechanism and a verified source; analogy stays a pattern.

    The schema enforces the same shape. This repeats it in plain words and adds
    the checks a schema cannot do: cited ids must exist in sources/, and a cause
    link needs at least one of them marked verified.
    """
    data = doc.document
    link_id = data.get("id")
    who = link_id if isinstance(link_id, str) else doc.path
    claim = data.get("claim")
    support = data.get("support")
    label = data.get("label")
    sources = data.get("sources")
    cited = [item for item in sources if isinstance(item, str)] if isinstance(sources, list) else []
    issues: list[Issue] = []
    unknown = [item for item in cited if item not in source_ids]
    if unknown:
        listed = ", ".join(repr(item) for item in unknown)
        issues.append(
            Issue(doc.path, f"crosslink {who!r} cites source ids that are not in sources/: {listed}")
        )
    if claim == "cause":
        if support != "mechanism":
            issues.append(
                Issue(
                    doc.path,
                    (
                        f"crosslink {who!r} has claim=cause but support={support!r}; "
                        "a cause link needs support=mechanism (shared mathematics or analogy "
                        "shows a pattern, not a cause)"
                    ),
                )
            )
        if not any(item in verified_source_ids for item in cited):
            issues.append(
                Issue(
                    doc.path,
                    (
                        f"crosslink {who!r} has claim=cause but cites no source id that exists "
                        "in sources/ with verified: true"
                    ),
                )
            )
    if support == "analogy" and (label != "ANALOGY-ONLY" or claim != "pattern"):
        issues.append(
            Issue(
                doc.path,
                (
                    f"crosslink {who!r} has support=analogy, so it must be label ANALOGY-ONLY "
                    f"with claim=pattern (found label={label!r}, claim={claim!r})"
                ),
            )
        )
    # Evidence rung (Pearl's ladder, about the real system; philosophy proposal).
    def _rung_checks(node, where):
        out = []
        r = node.get("evidence_rung")
        if r is None:
            return out
        if r >= 2 and not node.get("rung_basis"):
            out.append(Issue(doc.path, f"crosslink {who!r}{where} has evidence_rung={r} but no rung_basis"))
        if r == 3:
            lp = node.get("locked_prediction")
            if not isinstance(lp, dict):
                out.append(Issue(doc.path, f"crosslink {who!r}{where} has evidence_rung=3 but no locked_prediction"))
            else:
                bad = [v for v in lp.values() if isinstance(v, str) and v not in source_ids]
                if bad:
                    out.append(Issue(doc.path, f"crosslink {who!r}{where} locked_prediction cites unknown source ids: {bad}"))
        if node.get("model_exists") and not node.get("model_refs"):
            out.append(Issue(doc.path, f"crosslink {who!r}{where} has model_exists=true but no model_refs"))
        return out
    issues.extend(_rung_checks(data, ""))
    if support == "analogy" and data.get("evidence_rung", 0) != 0:
        issues.append(Issue(doc.path, f"crosslink {who!r} has support=analogy, so evidence_rung must be 0"))
    _steps = data.get("steps")
    if isinstance(_steps, list):
        _sr = []
        for _i, _st in enumerate(_steps):
            if isinstance(_st, dict):
                issues.extend(_rung_checks(_st, f" step {_i}"))
                if "evidence_rung" in _st:
                    _sr.append(_st["evidence_rung"])
        if _sr and isinstance(data.get("evidence_rung"), int) and data["evidence_rung"] > min(_sr):
            issues.append(Issue(doc.path, f"crosslink {who!r} has evidence_rung={data['evidence_rung']} but its weakest step has rung {min(_sr)}; a chain's rung cannot exceed its weakest step"))
    steps = data.get("steps")
    if isinstance(steps, list) and steps:
        rank = {"ESTABLISHED": 0, "MAINSTREAM-HYPOTHESIS": 1, "CONJECTURE": 2, "ANALOGY-ONLY": 3}
        step_ranks = [rank[s.get("label")] for s in steps if isinstance(s, dict) and s.get("label") in rank]
        if step_ranks and label in rank and rank[label] < max(step_ranks):
            weakest = [k for k, r in rank.items() if r == max(step_ranks)][0]
            issues.append(
                Issue(
                    doc.path,
                    (
                        f"crosslink {who!r} has label={label!r} but its weakest step is {weakest!r}; "
                        "a chain's label cannot be stronger than its weakest step"
                    ),
                )
            )
        for step in steps:
            if isinstance(step, dict):
                bad = [i for i in step.get("sources", []) if isinstance(i, str) and i not in source_ids]
                if bad:
                    issues.append(Issue(doc.path, f"crosslink {who!r} step cites unknown source ids: {bad}"))
        dict_steps = [step for step in steps if isinstance(step, dict)]
        for index in range(len(dict_steps) - 1):
            end, start = dict_steps[index].get("to"), dict_steps[index + 1].get("from")
            if end != start:
                issues.append(
                    Issue(
                        doc.path,
                        (
                            f"crosslink {who!r} steps do not chain: step {index} ends at {end!r} "
                            f"but step {index + 1} starts at {start!r}"
                        ),
                    )
                )
        if claim == "cause":
            for index, step in enumerate(dict_steps):
                step_support = step.get("support", support)
                if step_support != "mechanism":
                    issues.append(
                        Issue(
                            doc.path,
                            (
                                f"crosslink {who!r} has claim=cause but step {index} has "
                                f"support={step_support!r}; every step of a cause chain needs support=mechanism"
                            ),
                        )
                    )
                cited = step.get("sources") if isinstance(step.get("sources"), list) else []
                if not any(isinstance(item, str) and item in verified_source_ids for item in cited):
                    issues.append(
                        Issue(
                            doc.path,
                            (
                                f"crosslink {who!r} has claim=cause but step {index} cites no source id "
                                "that exists in sources/ with verified: true"
                            ),
                        )
                    )
    return issues


def _condition_rules(doc: LoadedDocument, dial_ids: set[str]) -> list[Issue]:
    # examples/ may name a dial that is not shipped beside the illustration.
    if doc.path.startswith("examples/"):
        return []
    condition = doc.document.get("condition")
    if not isinstance(condition, str):
        return []
    allowed = set(dial_ids)
    allowed.update(dial_id.replace("-", "_") for dial_id in dial_ids)
    allowed.update(CONDITION_HELPERS)
    unknown: list[str] = []
    for name in CONDITION_IDENT.findall(condition):
        if name not in allowed and name not in unknown:
            unknown.append(name)
    if not unknown:
        return []
    listed = ", ".join(repr(name) for name in unknown)
    return [
        Issue(
            doc.path,
            (
                f"condition uses unknown name(s) {listed}. "
                "A hyphenated dial id may be written with underscores. The helper Z_fission is allowed."
            ),
        )
    ]


def _citation_rules(doc: LoadedDocument, source_ids: set[str], kind: str) -> list[Issue]:
    who = doc.document.get("id")
    name = who if isinstance(who, str) else doc.path
    sources = doc.document.get("sources")
    if not isinstance(sources, list) or len(sources) == 0:
        return [
            Issue(
                doc.path,
                f"{kind} {name!r} must cite at least one source id that exists in sources/",
            )
        ]
    unknown = [item for item in sources if not isinstance(item, str) or item not in source_ids]
    if not unknown:
        return []
    listed = ", ".join(repr(item) for item in unknown)
    return [
        Issue(
            doc.path,
            f"{kind} {name!r} cites source ids that are not in sources/: {listed}",
        )
    ]


def _stage_rules(doc: LoadedDocument, stage_ids: set[str]) -> list[Issue]:
    requires = doc.document.get("requires")
    if not isinstance(requires, list):
        return []
    issues: list[Issue] = []
    for required in requires:
        if isinstance(required, str) and required not in stage_ids:
            issues.append(Issue(doc.path, f"stage requires {required!r}, which is not a stage id"))
    return issues


def _seed_rules(doc: LoadedDocument, card_paths: set[str]) -> list[Issue]:
    seeds = doc.document.get("seeds")
    if not isinstance(seeds, list):
        return []
    issues: list[Issue] = []
    for seed in seeds:
        if not isinstance(seed, dict):
            continue
        card = seed.get("card")
        if isinstance(card, str) and card not in card_paths:
            issues.append(
                Issue(
                    doc.path,
                    f"seed {seed.get('n')!r} card path {card!r} does not resolve to a card.json",
                )
            )
    return issues


def _imported_sources(path: str, who: str, sources: object, source_ids: set[str]) -> list[Issue]:
    if not isinstance(sources, list) or len(sources) == 0:
        return [
            Issue(
                path,
                f"IMPORTED link {who!r} must cite at least one source id that exists in sources/",
            )
        ]
    unknown = [item for item in sources if not isinstance(item, str) or item not in source_ids]
    known = [item for item in sources if isinstance(item, str) and item in source_ids]
    if not known:
        listed = ", ".join(repr(item) for item in unknown)
        return [
            Issue(
                path,
                (
                    f"IMPORTED link {who!r} must cite at least one source id that exists "
                    f"in sources/; unknown: {listed}"
                ),
            )
        ]
    if unknown:
        listed = ", ".join(repr(item) for item in unknown)
        return [
            Issue(
                path,
                f"IMPORTED link {who!r} cites source ids that are not in sources/: {listed}",
            )
        ]
    return []


if __name__ == "__main__":
    sys.exit(main())
