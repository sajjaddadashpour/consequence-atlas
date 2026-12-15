"""Load the ledger, ingredients and candidates, and screen candidates against the ledger.

A candidate is a flat map of dotted property paths (``gravity.ppn_gamma``) to values, built
from ingredients plus overrides. Each ledger constraint reads some of those paths and gives one
of five results:

PASS            the candidate's values satisfy the check
FAIL            they do not (for a hard constraint, the candidate is out)
UNDECIDED       the candidate does not say enough to decide
NOT-APPLICABLE  the constraint's applies_if guard is false (e.g. no proton decay at all)
OUT-OF-SCOPE    the candidate does not claim to cover the constraint's sector

A FAIL is only given when every path the check reads is set, so adding more properties later
cannot turn a FAIL into a PASS. The generator's pruning relies on that.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml

BENCH = Path(__file__).resolve().parent
ROOT = BENCH.parent

SECTORS = ("gravity", "spacetime", "quantum", "particles", "cosmology")
PASS, FAIL, UNDECIDED, NA, OOS = "PASS", "FAIL", "UNDECIDED", "NOT-APPLICABLE", "OUT-OF-SCOPE"
LEAF_OPS = ("equals", "not_equals", "in", "not_in", "min", "max", "between", "abs_max")
_MISSING = object()


class BenchError(ValueError):
    pass


# --------------------------------------------------------------------------- loading


def _yaml(path: Path):
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_ledger(bench: Path = BENCH) -> list[dict]:
    out: list[dict] = []
    for path in sorted((bench / "ledger").glob("*.yaml")):
        for item in _yaml(path).get("constraints") or []:
            item = dict(item)
            item["_file"] = path.relative_to(bench.parent).as_posix()
            out.append(item)
    return out


def load_catalog(bench: Path = BENCH) -> tuple[dict, list[dict]]:
    data = _yaml(bench / "ingredients" / "catalog.yaml")
    return data["slots"], data["ingredients"]


def load_candidates(bench: Path = BENCH) -> list[dict]:
    out: list[dict] = []
    for path in sorted((bench / "candidates").glob("*.yaml")):
        for item in _yaml(path).get("candidates") or []:
            item = dict(item)
            item["_file"] = path.relative_to(bench.parent).as_posix()
            out.append(item)
    return out


def lock_hash(bench: Path = BENCH) -> str:
    """sha256 over the ledger, catalog and candidate files (sorted, path + bytes).

    The same idea as test.lock on the atlas's own locked runs: record the hash before a run,
    and a report made after any change to the ledger shows a different hash.
    """
    digest = hashlib.sha256()
    for sub in ("ledger", "ingredients", "candidates"):
        for path in sorted((bench / sub).glob("*.yaml")):
            digest.update(path.relative_to(bench).as_posix().encode())
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
    return digest.hexdigest()


# --------------------------------------------------------------------------- checks


def paths_of(check: dict | None) -> set[str]:
    if not check:
        return set()
    if "all" in check:
        return set().union(*(paths_of(c) for c in check["all"]))
    if "any" in check:
        return set().union(*(paths_of(c) for c in check["any"]))
    return {check["path"]}


def _leaf(check: dict, props: dict) -> bool | None:
    value = props.get(check["path"], _MISSING)
    if value is _MISSING or value is None:
        return None
    ops = [op for op in LEAF_OPS if op in check]
    if len(ops) != 1:
        raise BenchError(f"check on {check['path']!r} needs exactly one of {LEAF_OPS}, got {ops}")
    op = ops[0]
    arg = check[op]
    if op == "equals":
        return value == arg
    if op == "not_equals":
        return value != arg
    if op == "in":
        return value in arg
    if op == "not_in":
        return value not in arg
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise BenchError(f"{check['path']!r}: numeric check {op!r} on non-number {value!r}")
    if op == "min":
        return value >= arg
    if op == "max":
        return value <= arg
    if op == "between":
        low, high = arg
        return low <= value <= high
    if op == "abs_max":
        return abs(value) <= arg
    raise BenchError(op)  # pragma: no cover


def evaluate_check(check: dict, props: dict) -> bool | None:
    """True / False, or None when some path the result depends on is not set."""
    if "all" in check:
        results = [evaluate_check(c, props) for c in check["all"]]
        if any(r is False for r in results) and all(r is not None for r in results):
            return False
        if all(r is True for r in results):
            return True
        return None
    if "any" in check:
        results = [evaluate_check(c, props) for c in check["any"]]
        if any(r is True for r in results) and all(r is not None for r in results):
            return True
        if all(r is False for r in results):
            return False
        return None
    return _leaf(check, props)


def evaluate(constraint: dict, props: dict, scope: set[str] | None = None) -> str:
    if scope is not None and constraint["sector"] not in scope:
        return OOS
    guard = constraint.get("applies_if")
    if guard:
        applies = evaluate_check(guard, props)
        if applies is None:
            return UNDECIDED
        if not applies:
            return NA
    result = evaluate_check(constraint["check"], props)
    if result is None:
        return UNDECIDED
    return PASS if result else FAIL


# --------------------------------------------------------------------------- candidates


@dataclass
class Built:
    props: dict
    conflicts: list[str] = field(default_factory=list)
    origin: dict = field(default_factory=dict)  # path -> ingredient id


def merge(ingredients: list[dict], overrides: dict | None = None) -> Built:
    props: dict = {}
    origin: dict = {}
    conflicts: list[str] = []
    for ing in ingredients:
        for path, value in (ing.get("provides") or {}).items():
            if value is None:
                continue
            if path in props and props[path] != value:
                conflicts.append(
                    f"{path}: {origin[path]} sets {props[path]!r}, {ing['id']} sets {value!r}"
                )
                continue
            props[path] = value
            origin[path] = ing["id"]
    for path, value in (overrides or {}).items():
        if value is None:
            props.pop(path, None)
            origin.pop(path, None)
        else:
            props[path] = value
            origin[path] = "override"
    return Built(props, conflicts, origin)


def build_candidate(candidate: dict, by_id: dict[str, dict]) -> Built:
    missing = [i for i in candidate.get("ingredients") or [] if i not in by_id]
    if missing:
        raise BenchError(f"{candidate['id']}: unknown ingredients {missing}")
    ings = [by_id[i] for i in candidate.get("ingredients") or []]
    return merge(ings, candidate.get("properties"))


@dataclass
class Screen:
    results: dict  # constraint id -> result
    hard_fails: list[str]
    undecided: list[str]
    targets_met: list[str]
    verdict: str


def screen(props: dict, ledger: list[dict], scope: set[str] | None = None) -> Screen:
    results = {c["id"]: evaluate(c, props, scope) for c in ledger}
    hard = [c for c in ledger if c["tier"] == "hard"]
    fails = [c["id"] for c in hard if results[c["id"]] == FAIL]
    undecided = [c["id"] for c in hard if results[c["id"]] == UNDECIDED]
    targets = [c["id"] for c in ledger if c["tier"] == "target" and results[c["id"]] == PASS]
    if fails:
        verdict = "FAILS"
    elif undecided or (scope is not None and set(SECTORS) - scope):
        verdict = "SURVIVES-SO-FAR"
    else:
        verdict = "PASSES-ALL-HARD"
    return Screen(results, fails, undecided, targets, verdict)


def dumps(data) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False, sort_keys=False) + "\n"
