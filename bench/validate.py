"""Checks for the bench files: shape, references, plain text, and calibration.

Problems (exit 1):
- schema errors in ledger, catalog and candidate files;
- duplicate ids; unknown sources, attempts, rival sets, slots or ingredients;
- a ledger constraint that names a killed-by attempt with no killed-by edge;
- a calibration candidate that does not fail where the atlas says it was killed, or a surviving
  attempt that does fail;
- a killed-by edge on a program that is neither calibrated nor listed in excluded-edges.yaml;
- plain-text lint (verify.plain.check_block) on ledger entries.

Warnings: paths a constraint reads that no ingredient sets, and ingredient paths no constraint reads.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from bench import core

ROOT = core.ROOT


def _registry() -> Registry:
    resources = []
    for path in (ROOT / "schema").glob("*.json"):
        contents = json.loads(path.read_text(encoding="utf-8"))
        resources.append((contents["$id"], Resource.from_contents(contents)))
    return Registry().with_resources(resources)


def _validator(name: str, registry: Registry) -> Draft202012Validator:
    schema = json.loads((core.BENCH / "schema" / f"{name}.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema, registry=registry)


def _schema_problems(validator, document, where: str) -> list[str]:
    out = []
    for err in sorted(validator.iter_errors(document), key=lambda e: list(e.absolute_path)):
        loc = "/".join(str(p) for p in err.absolute_path) or "(root)"
        out.append(f"{where}: {loc}: {err.message[:300]}")
    return out


def atlas_index() -> dict:
    sources = set()
    for path in (ROOT / "sources").glob("*.json"):
        for item in json.loads(path.read_text(encoding="utf-8")):
            sources.add(item["id"])
    attempts: dict[str, dict] = {}
    for sub in ("programs", "tests", "ideas"):
        for path in (ROOT / "atlas" / "attempts" / sub).glob("*.yaml"):
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            attempts[data["id"]] = data
    rival_sets = set()
    for path in (ROOT / "atlas" / "crosslinks").glob("*.yaml"):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("rival_set"):
            rival_sets.add(data["rival_set"])
    return {"sources": sources, "attempts": attempts, "rival_sets": rival_sets}


def killed_edges(attempts: dict) -> list[tuple[str, str]]:
    out = []
    for aid, data in sorted(attempts.items()):
        if data.get("kind") != "program":
            continue
        for edge in data.get("lineage") or []:
            if edge.get("type") == "killed-by":
                out.append((aid, edge["experiment"]))
    return out


def check(bench: Path = core.BENCH) -> tuple[list[str], list[str]]:
    problems: list[str] = []
    warnings: list[str] = []
    registry = _registry()
    index = atlas_index()

    # ---- ledger
    v_con = _validator("constraint", registry)
    ledger = core.load_ledger(bench)
    seen = set()
    for c in ledger:
        doc = {k: v for k, v in c.items() if not k.startswith("_")}
        where = f"{c['_file']}#{c.get('id')}"
        problems += _schema_problems(v_con, doc, where)
        if c.get("id") in seen:
            problems.append(f"{where}: duplicate id")
        seen.add(c.get("id"))
        if (c.get("tier") == "hard") != str(c.get("id", "")).startswith("c."):
            problems.append(f"{where}: hard constraints use c.*, targets use t.*")
        for s in c.get("sources") or []:
            if s not in index["sources"]:
                problems.append(f"{where}: source {s!r} is not in sources/")
        derived = c.get("derived_from") or {}
        for aid in derived.get("killed_by") or []:
            data = index["attempts"].get(aid)
            if not data:
                problems.append(f"{where}: unknown attempt {aid!r}")
            elif not any(e.get("type") == "killed-by" for e in data.get("lineage") or []):
                problems.append(f"{where}: {aid} has no killed-by lineage edge")
        for q in derived.get("rival_sets") or []:
            if q not in index["rival_sets"]:
                problems.append(f"{where}: unknown rival set {q!r}")
        try:
            from verify.plain import check_block
            for w in check_block(doc):
                problems.append(f"{where}: plain: {w}")
        except ImportError:  # pragma: no cover
            pass

    # ---- catalog
    v_cat = _validator("catalog", registry)
    catalog_doc = yaml.safe_load((bench / "ingredients" / "catalog.yaml").read_text(encoding="utf-8"))
    problems += _schema_problems(v_cat, catalog_doc, "bench/ingredients/catalog.yaml")
    slots, ingredients = core.load_catalog(bench)
    by_id: dict[str, dict] = {}
    for ing in ingredients:
        where = f"bench/ingredients/catalog.yaml#{ing['id']}"
        if ing["id"] in by_id:
            problems.append(f"{where}: duplicate id")
        by_id[ing["id"]] = ing
        if ing["slot"] not in slots:
            problems.append(f"{where}: unknown slot {ing['slot']!r}")
        for aid in ing.get("from_attempts") or []:
            if aid not in index["attempts"]:
                problems.append(f"{where}: unknown attempt {aid!r}")
        for path in ing.get("value_notes") or {}:
            if path not in (ing.get("provides") or {}):
                problems.append(f"{where}: value_notes names {path!r}, which it does not provide")
    read = set().union(*(core.paths_of(c["check"]) | core.paths_of(c.get("applies_if")) for c in ledger))
    provided = set().union(*((i.get("provides") or {}).keys() for i in ingredients))
    for p in sorted(read - provided):
        warnings.append(f"no ingredient sets {p!r}, so constraints reading it stay undecided")
    for p in sorted(provided - read):
        warnings.append(f"ingredients set {p!r} but no constraint reads it")

    # ---- candidates and calibration
    v_cand = _validator("candidate", registry)
    for path in sorted((bench / "candidates").glob("*.yaml")):
        problems += _schema_problems(v_cand, yaml.safe_load(path.read_text(encoding="utf-8")), path.relative_to(ROOT).as_posix())
    ledger_ids = {c["id"]: c for c in ledger}
    candidates = core.load_candidates(bench)
    calibrated: set[tuple[str, str]] = set()
    cand_ids = set()
    for cand in candidates:
        where = f"{cand['_file']}#{cand['id']}"
        if cand["id"] in cand_ids:
            problems.append(f"{where}: duplicate id")
        cand_ids.add(cand["id"])
        try:
            built = core.build_candidate(cand, by_id)
        except core.BenchError as exc:
            problems.append(f"{where}: {exc}")
            continue
        if built.conflicts:
            problems.append(f"{where}: incoherent ingredients: {built.conflicts}")
            continue
        result = core.screen(built.props, ledger, set(cand["scope"]))
        expect = cand.get("expect") or {}
        aid = cand.get("from_attempt")
        edges = [e for e in (index["attempts"].get(aid, {}).get("lineage") or []) if e.get("type") == "killed-by"]
        for cid, experiment in (expect.get("fails") or {}).items():
            if cid not in ledger_ids:
                problems.append(f"{where}: expects unknown constraint {cid!r}")
                continue
            if result.results[cid] != core.FAIL:
                problems.append(f"{where}: should fail {cid} (atlas: {experiment!r}) but got {result.results[cid]}")
            if not any(e["experiment"] == experiment for e in edges):
                problems.append(f"{where}: {experiment!r} is not a killed-by experiment on {aid}")
            if aid not in ((ledger_ids[cid].get("derived_from") or {}).get("killed_by") or []):
                problems.append(f"{where}: {cid} does not list {aid} in derived_from.killed_by")
            calibrated.add((aid, experiment))
        if expect.get("no_hard_fails") and result.hard_fails:
            problems.append(f"{where}: surviving attempt fails {result.hard_fails}")
    excluded = yaml.safe_load((bench / "candidates" / "excluded-edges.yaml").read_text(encoding="utf-8")).get("excluded") or []
    excluded_keys = {(e["attempt"], e["experiment"]) for e in excluded}
    for edge in killed_edges(index["attempts"]):
        if edge not in calibrated and edge not in excluded_keys:
            problems.append(f"killed-by edge {edge[0]} / {edge[1]!r} is neither calibrated nor in excluded-edges.yaml")
    for edge in excluded_keys & calibrated:
        problems.append(f"killed-by edge {edge} is both calibrated and excluded")
    return problems, warnings
