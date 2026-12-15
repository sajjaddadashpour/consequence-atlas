"""Build candidates by combining ingredients, and screen every combination against the ledger.

The search is exhaustive with pruning: slots are filled one at a time, and as soon as a partial
combination is incoherent (two ingredients set one property to different values) or fails a hard
constraint whose inputs are all set, the whole subtree is counted and skipped. Because a FAIL
needs every input set, and later ingredients cannot change a set value, pruning never removes a
combination that would have survived.

``sample`` draws combinations with gate-assigned seeds (verify.gate.seeds), the same seed rule the
gate checker uses for locked card reruns, so a sampled run is reproducible from the lock hash.
"""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from itertools import product

from bench import core


def generative_slots(slots: dict, ingredients: list[dict]) -> list[tuple[str, list[dict]]]:
    by_slot: dict[str, list[dict]] = defaultdict(list)
    for ing in ingredients:
        if ing.get("generate", True):
            by_slot[ing["slot"]].append(ing)
    return [(slot, by_slot[slot]) for slot in slots if by_slot[slot]]


def space_size(order: list[tuple[str, list[dict]]]) -> int:
    return math.prod(len(options) for _, options in order)


def exhaustive(ledger: list[dict], slots: dict, ingredients: list[dict], keep: int = 100000) -> dict:
    hard = [c for c in ledger if c["tier"] == "hard"]
    targets = [c for c in ledger if c["tier"] == "target"]
    reads = {c["id"]: core.paths_of(c["check"]) | core.paths_of(c.get("applies_if")) for c in hard}
    order = generative_slots(slots, ingredients)
    sizes = [len(options) for _, options in order]
    below = [math.prod(sizes[i + 1:]) for i in range(len(sizes))]

    first_fail: Counter = Counter()
    incoherent = 0
    survivors: list[dict] = []
    survivor_count = 0

    def walk(depth: int, chosen: list[dict], props: dict, origin: dict):
        nonlocal incoherent, survivor_count
        if depth == len(order):
            survivor_count += 1
            if len(survivors) < keep:
                result = core.screen(props, ledger)
                survivors.append({
                    "ingredients": [i["id"] for i in chosen],
                    "undecided": result.undecided,
                    "targets_met": result.targets_met,
                })
            return
        _, options = order[depth]
        for ing in options:
            new_props = dict(props)
            new_origin = dict(origin)
            clash = False
            added = set()
            for path, value in (ing.get("provides") or {}).items():
                if value is None:
                    continue
                if path in new_props and new_props[path] != value:
                    clash = True
                    break
                if path not in new_props:
                    added.add(path)
                new_props[path] = value
                new_origin[path] = ing["id"]
            if clash:
                incoherent += below[depth]
                continue
            failed = None
            for c in hard:
                if reads[c["id"]] & added and core.evaluate(c, new_props) == core.FAIL:
                    failed = c["id"]
                    break
            if failed:
                first_fail[failed] += below[depth]
                continue
            walk(depth + 1, chosen + [ing], new_props, new_origin)

    walk(0, [], {}, {})

    # Independent count per constraint: how many combinations fail it, ignoring all other
    # constraints and incoherence. Enumerate only the slots that set a path it reads.
    slot_paths = {slot: set().union(*((i.get("provides") or {}).keys() for i in opts)) for slot, opts in order}
    alone: dict[str, int] = {}
    for c in hard:
        relevant = [k for k, (slot, _) in enumerate(order) if slot_paths[slot] & reads[c["id"]]]
        if not relevant:
            alone[c["id"]] = 0
            continue
        rest = math.prod(sizes[k] for k in range(len(order)) if k not in relevant)
        fails = 0
        for combo in product(*(order[k][1] for k in relevant)):
            built = core.merge(list(combo))
            if not built.conflicts and core.evaluate(c, built.props) == core.FAIL:
                fails += 1
        alone[c["id"]] = fails * rest

    usage: dict[str, Counter] = {slot: Counter() for slot, _ in order}
    for s in survivors:
        for (slot, _), ing_id in zip(order, s["ingredients"]):
            usage[slot][ing_id] += 1

    lessons = ingredient_lessons(ledger, ingredients)
    return {
        "slots": [{"slot": slot, "options": [i["id"] for i in opts]} for slot, opts in order],
        "space": space_size(order),
        "incoherent": incoherent,
        "failed": sum(first_fail.values()),
        "survived": survivor_count,
        "first_fail": dict(first_fail.most_common()),
        "fails_alone": dict(sorted(alone.items(), key=lambda kv: -kv[1])),
        "survivor_usage": {slot: dict(c.most_common()) for slot, c in usage.items()},
        "survivors": survivors,
        "survivors_truncated": survivor_count > len(survivors),
        "ingredient_lessons": lessons,
        "target_ids": [t["id"] for t in targets],
    }


def ingredient_lessons(ledger: list[dict], ingredients: list[dict]) -> dict:
    """Which hard constraints each ingredient fails on its own (nothing else added)."""
    out = {}
    for ing in ingredients:
        props = core.merge([ing]).props
        out[ing["id"]] = [c["id"] for c in ledger if c["tier"] == "hard" and core.evaluate(c, props) == core.FAIL]
    return out


def sample(ledger: list[dict], slots: dict, ingredients: list[dict], lock: str, n: int) -> list[dict]:
    """Draw n combinations with gate-assigned seeds and screen each one."""
    from verify.gate.seeds import gate_seed

    order = generative_slots(slots, ingredients)
    out = []
    for i in range(n):
        rng = random.Random(gate_seed(lock, "bench-sample", len(order), i))
        chosen = [rng.choice(options) for _, options in order]
        built = core.merge(chosen)
        if built.conflicts:
            out.append({"ingredients": [c["id"] for c in chosen], "verdict": "INCOHERENT", "conflicts": built.conflicts})
            continue
        result = core.screen(built.props, ledger)
        out.append({
            "ingredients": [c["id"] for c in chosen],
            "verdict": result.verdict,
            "hard_fails": result.hard_fails,
            "undecided": result.undecided,
            "targets_met": result.targets_met,
        })
    return out
