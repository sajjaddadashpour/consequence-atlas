"""Data for the "Build a universe" page (lab.html): data/builder.json.

Everything is read from the repository at build time and nothing is a stored claim:
- the dials (dials/*.yaml) the atlas checker turns, with their plain one-line summary;
- the chain stages (atlas/stages/*.yaml) grouped into eras, in time order;
- the toolbox: the bench's limits and goals (bench/ledger/*.yaml), the borrowable pieces
  (bench/ingredients/catalog.yaml), and results checked in Lean (lean/AtlasRules/), each with the
  label or basis word its own file gives. No label is raised or changed here.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from ruamel.yaml import YAML

GITHUB_BLOB = "https://github.com/sajjaddadashpour/consequence-atlas/blob/main"

# Engine dial id (site/engine/atlas.js) -> dials/*.yaml id, in the order the page lists them.
ENGINE_DIALS = (
    ("alpha", "alpha"),
    ("beta", "beta"),
    ("strong", "strong"),
    ("cosmological_constant", "cosmological-constant"),
    ("dimensions", "dimensions"),
    ("arrow", "arrow"),
    ("weak_scale", "weak-scale"),
    ("strong_cp_angle", "strong-cp-angle"),
    ("fluctuation_amplitude", "fluctuation-amplitude"),
    ("baryon_asymmetry", "baryon-asymmetry"),
)

# Eras: each starts at one stage; a stage belongs to the latest era that starts at or before its
# order, so a new stage added to atlas/stages/ lands in an era without editing this list.
ERAS = (
    ("laws", "s00.rules", "First moments and laws",
     "The rules are chosen. Laws, the arrow of time, signals and gravity come first."),
    ("atoms", "s03q.quarks", "Quarks, nuclei and atoms",
     "Quarks lock into protons and neutrons. Nuclei hold together, the first hydrogen and helium form, then electrons settle into atoms."),
    ("stars", "s07g.galaxies", "First structures and stars",
     "Matter clumps into halos. Stars light up and forge carbon, oxygen and the heavier elements."),
    ("life", "s06.chemistry", "Planets, chemistry, life and minds",
     "Chemistry, planets, memory, then life and minds."),
)

# Plain words for the ingredient basis, from the header of bench/ingredients/catalog.yaml.
BASIS_WORDS = {
    "cited": "From a cited source",
    "standard": "Textbook value",
    "guess": "A rough guess, check it",
}
# Plain words for a limit's bound_basis (bench/README.md vocabulary).
BOUND_WORDS = {
    "cited": "bound as published",
    "generous": "bound loosened on purpose",
    "guess": "bound is a guess",
}
SECTOR_WORDS = {
    "gravity": "Gravity",
    "quantum": "Quantum",
    "particles": "Particles",
    "spacetime": "Space and time",
    "cosmology": "Cosmology",
}

# Results checked in Lean. Each names its file and theorems; the build fails if a theorem is not
# in that file, so this list cannot drift from the proofs. "kind" is how lean/README.md describes
# it: a rule proved outright, or arithmetic checked given reviewed inputs (not checked physics).
LEAN_RESULTS = (
    {
        "id": "weakest-link", "kind": "rule", "file": "lean/AtlasRules/WeakestLink.lean",
        "theorems": ["weakest_link"],
        "title": "The weakest-link rule",
        "means": "A claim built on other claims can never be marked surer than the weakest claim it rests on.",
    },
    {
        "id": "no-cycle", "kind": "rule", "file": "lean/AtlasRules/WeakestLink.lean",
        "theorems": ["no_cycle"],
        "title": "No circular support",
        "means": "No claim can end up resting on itself through a loop of other claims.",
    },
    {
        "id": "answered", "kind": "rule", "file": "lean/AtlasRules/WeakestLink.lean",
        "theorems": ["answered_needs_established", "unbacked_irrelevant"],
        "title": "When a question counts as answered",
        "means": "Only a strongly supported answer settles a question. Ruling rivals out does not settle it.",
    },
    {
        "id": "label-order", "kind": "rule", "file": "lean/AtlasRules/Labels.lean",
        "theorems": ["strength_order", "cap_table"],
        "title": "The order of the strength labels",
        "means": "Analogy only, then guess, then mainstream hypothesis, then established. The order is fixed.",
    },
    {
        "id": "d1", "kind": "arithmetic", "file": "lean/AtlasRules/Derivations/D1.lean",
        "theorems": ["n3_stable", "n4_no_extremum", "n5_only_maximum"], "derive": "derive.d1",
        "title": "Orbits need three space dimensions",
        "means": "In 3 dimensions a circular orbit sits in a stable dip. In 4 there is no such point. In 5 there is only an unstable one.",
    },
    {
        "id": "d2", "kind": "arithmetic", "file": "lean/AtlasRules/Derivations/D2.lean",
        "theorems": ["n3_bounded", "n5_collapse"], "derive": "derive.d2",
        "title": "Atoms have a floor in three dimensions",
        "means": "In 3 dimensions an electron's energy has a lowest level. In 5 it can fall without limit.",
    },
    {
        "id": "d3", "kind": "arithmetic", "file": "lean/AtlasRules/Derivations/D3.lean",
        "theorems": ["size_scaling", "rydberg_scaling"], "derive": "derive.d3",
        "title": "How atom size scales",
        "means": "Atom size goes as 1/(α β). Atom binding energy goes as α² β.",
    },
    {
        "id": "d5", "kind": "arithmetic", "file": "lean/AtlasRules/Derivations/D5.lean",
        "theorems": ["z_dirac", "z_cr", "z_fis_ours"], "derive": "derive.d5",
        "title": "Where the periodic table ends",
        "means": "At our values the limits are element 137, 169 and 134 (fission). The last step, taking the smallest, is not one chained proof yet.",
    },
    {
        "id": "d6", "kind": "arithmetic", "file": "lean/AtlasRules/Derivations/D6.lean",
        "theorems": ["barnes", "tegmark", "adams", "coulomb"], "derive": "derive.d6",
        "title": "The window for stars",
        "means": "With our β, stars stop working above α = 0.233, 0.330 or 0.503 (three papers), and need α above 6.94e-5.",
    },
    {
        "id": "d7", "kind": "arithmetic", "file": "lean/AtlasRules/Derivations/D7.lean",
        "theorems": ["landauer_300K"], "derive": "derive.d7",
        "title": "The cost of memory",
        "means": "Erasing one bit costs at least 0.018 eV at room temperature.",
    },
    {
        "id": "d9", "kind": "arithmetic", "file": "lean/AtlasRules/Derivations/D9.lean",
        "theorems": ["stable_iff", "central", "band_low", "band_high"], "derive": "derive.d9",
        "title": "Hydrogen stays stable",
        "means": "Hydrogen survives up to about 2 times our α (range 1.48 to 2.73 times).",
    },
    {
        "id": "d10", "kind": "arithmetic", "file": "lean/AtlasRules/Derivations/D10.lean",
        "theorems": ["dial_189"], "derive": "derive.d10",
        "title": "Dark energy and galaxies",
        "means": "Galaxies still form while dark energy stays below 189 times ours.",
    },
    {
        "id": "d11", "kind": "arithmetic", "file": "lean/AtlasRules/Derivations/D11.lean",
        "theorems": ["benchmarks"], "derive": "derive.d11",
        "title": "How long a shrinking universe lasts",
        "means": "With negative dark energy, the universe lasts 13.8 billion years only above -7.09 on the dial (5 billion years above -53.9).",
    },
)
KIND_WORDS = {
    "rule": "Proved in Lean",
    "arithmetic": "Arithmetic checked in Lean, from reviewed inputs",
}


def _yaml() -> YAML:
    return YAML(typ="safe")


def _plain_summary(data: dict) -> str:
    plain = data.get("plain") or {}
    return str(plain.get("summary") or "").strip()


def _dials(root: Path) -> tuple[list[dict], list[dict]]:
    loader = _yaml()
    by_id = {}
    for path in sorted((root / "dials").glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8")) or {}
        if isinstance(data, dict) and data.get("id"):
            by_id[data["id"]] = (data, str(path.relative_to(root)).replace("\\", "/"))
    from front import DSHORT

    used = []
    for engine_id, yaml_id in ENGINE_DIALS:
        if yaml_id not in by_id:
            raise SystemExit(f"builder: dials/{yaml_id}.yaml is missing")
        data, rel = by_id[yaml_id]
        rng = list(data.get("range") or [])
        used.append(
            {
                "id": engine_id,
                "yaml": yaml_id,
                "name": data.get("name") or yaml_id,
                "short": DSHORT.get(yaml_id, data.get("name") or yaml_id),
                "symbol": data.get("symbol") or "",
                "units": data.get("units") or "",
                "ours": data.get("ours"),
                "range": rng,
                "scale": data.get("scale"),
                "plain": _plain_summary(data),
                "github": f"{GITHUB_BLOB}/{rel}",
            }
        )
    engine_ids = {y for _, y in ENGINE_DIALS}
    unused = [
        {"id": k, "name": v[0].get("name") or k, "plain": _plain_summary(v[0]), "github": f"{GITHUB_BLOB}/{v[1]}"}
        for k, v in sorted(by_id.items())
        if k not in engine_ids
    ]
    return used, unused


def _eras(stages: list[dict]) -> tuple[list[dict], dict[str, str]]:
    ordered = sorted(stages, key=lambda s: (s.get("order") is None, s.get("order") or 0, s["id"]))
    by_id = {s["id"]: s for s in ordered}
    starts = []
    for era_id, start, name, blurb in ERAS:
        if start not in by_id:
            raise SystemExit(f"builder: era {era_id} starts at {start}, which is not a stage")
        starts.append((by_id[start]["order"], era_id, name, blurb))
    if [o for o, *_ in starts] != sorted(o for o, *_ in starts):
        raise SystemExit("builder: eras must start in time order")
    eras = [{"id": e, "name": n, "blurb": b, "stages": []} for _, e, n, b in starts]
    era_of: dict[str, str] = {}
    for s in ordered:
        idx = 0
        for i, (o, *_rest) in enumerate(starts):
            if (s.get("order") or 0) >= o:
                idx = i
        eras[idx]["stages"].append(s["id"])
        era_of[s["id"]] = eras[idx]["id"]
    return eras, era_of


def _ledger(root: Path) -> tuple[list[dict], list[dict]]:
    loader = _yaml()
    limits, goals = [], []
    for path in sorted((root / "bench" / "ledger").glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8")) or {}
        rel = str(path.relative_to(root)).replace("\\", "/")
        for c in data.get("constraints") or []:
            row = {
                "id": c["id"],
                "title": c.get("title") or c["id"],
                "plain": _plain_summary(c),
                "sector": c.get("sector") or "",
                "sector_words": SECTOR_WORDS.get(c.get("sector") or "", (c.get("sector") or "").title()),
                "label": c.get("label") or "",
                "bound": c.get("bound_basis") or "",
                "bound_words": BOUND_WORDS.get(c.get("bound_basis") or "", ""),
                "github": f"{GITHUB_BLOB}/{rel}",
            }
            if c.get("tier") == "hard" and str(c["id"]).startswith("c."):
                limits.append(row)
            elif str(c["id"]).startswith("t."):
                goals.append(row)
    return limits, goals


def _ingredients(root: Path) -> list[dict]:
    path = root / "bench" / "ingredients" / "catalog.yaml"
    data = _yaml().load(path.read_text(encoding="utf-8")) or {}
    rel = str(path.relative_to(root)).replace("\\", "/")
    slots = data.get("slots") or {}
    groups: dict[str, dict] = {}
    for slot, info in slots.items():
        groups[slot] = {"slot": slot, "about": str((info or {}).get("description") or "").strip(), "items": []}
    for ing in data.get("ingredients") or []:
        slot = ing.get("slot")
        basis = ing.get("basis") or ""
        if basis not in BASIS_WORDS:
            raise SystemExit(f"builder: ingredient {ing.get('id')} has unknown basis {basis!r}")
        groups.setdefault(slot, {"slot": slot, "about": "", "items": []})["items"].append(
            {
                "id": ing["id"],
                "title": ing.get("title") or ing["id"],
                "basis": basis,
                "basis_words": BASIS_WORDS[basis],
                "from": list(ing.get("from_attempts") or []),
            }
        )
    out = [g for g in groups.values() if g["items"]]
    for g in out:
        g["github"] = f"{GITHUB_BLOB}/{rel}"
    return out


def _lean(root: Path, links: list[dict]) -> list[dict]:
    out = []
    for item in LEAN_RESULTS:
        path = root / item["file"]
        text = path.read_text(encoding="utf-8")
        for thm in item["theorems"]:
            if not re.search(rf"^\s*(private\s+)?theorem\s+{re.escape(thm)}\b", text, re.M):
                raise SystemExit(f"builder: theorem {thm} is not in {item['file']}")
        row = {
            "id": item["id"],
            "title": item["title"],
            "means": item["means"],
            "kind": item["kind"],
            "kind_words": KIND_WORDS[item["kind"]],
            "theorems": item["theorems"],
            "github": f"{GITHUB_BLOB}/{item['file']}",
            "links": [],
        }
        if item.get("derive"):
            for link in links:
                if item["derive"] in (link.get("sources") or []):
                    row["links"].append({"id": link["id"], "label": link["label"], "to": link["to"]})
            if not row["links"]:
                raise SystemExit(f"builder: no atlas link cites {item['derive']}")
        out.append(row)
    return out


def build_builder(root: Path, index: dict) -> dict:
    stages = index.get("stages") or []
    links = index.get("links") or []
    dials, unused = _dials(root)
    eras, era_of = _eras(stages)
    names = {s["id"]: s["name"] for s in stages}
    into: dict[str, list[dict]] = {}
    for link in links:
        into.setdefault(link["to"], []).append(link)
    stage_rows = []
    for s in sorted(stages, key=lambda s: (s.get("order") or 0, s["id"])):
        stage_rows.append(
            {
                "id": s["id"],
                "name": s["name"],
                "order": s.get("order"),
                "era": era_of[s["id"]],
                "requires": [{"id": r, "name": names.get(r, r)} for r in s.get("requires") or []],
                "links": [
                    {
                        "id": l["id"],
                        "label": l["label"],
                        "plain": _plain_summary(l),
                        "from": l["from"],
                    }
                    for l in into.get(s["id"], [])
                ],
            }
        )
    limits, goals = _ledger(root)
    pieces = _ingredients(root)
    proved = _lean(root, links)
    return {
        "format": "consequence-atlas-builder",
        "note": "Generated from dials/, atlas/stages/, atlas/links/, bench/ and lean/ at build time. Not a source of record.",
        "dials": dials,
        "dials_not_checked": unused,
        "eras": eras,
        "stages": stage_rows,
        "toolbox": {
            "limits": limits,
            "goals": goals,
            "pieces": pieces,
            "proved": proved,
        },
        "counts": {
            "dials": len(dials),
            "eras": len(eras),
            "stages": len(stage_rows),
            "limits": len(limits),
            "goals": len(goals),
            "pieces": sum(len(g["items"]) for g in pieces),
            "piece_slots": len(pieces),
            "proved": len(proved),
        },
    }


def builder_json(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
