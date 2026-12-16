"""Generate the full causality map (data/fullmap.json) from every relation in the repo.

The locked graph (verify/gen_graph.py) shows only the stage chain. This map
shows every node and every relation that is already written in a source file:

    atlas/stages, atlas/links, dials/          stage chain and the dials
    cards/**/card.json, dead-ends/**/card.json  runs of the starter engine
    atlas/crosslinks/*.yaml                     field-to-field links
    atlas/attempts/{programs,tests,ideas}       programs, test records, ideas
    atlas/attempts/register.csv                 our_tests and main_ids columns
    meanings/*.json                             PRR meanings used by cards

It does not invent an edge. Each edge names the file and the field it came
from. Each edge has a class:

    causal      A produces or brings about B (stage requires, atlas link
                from/to, a crosslink whose file says link_type: causes, or
                claim: cause with no link_type)
    constraint  A limits B without producing it (link_type: constrains on a
                crosslink; a dial window or condition on an atlas link).
                A limit rules some outcomes out; it does not cause one.
    mathematical B follows from A as a mathematical consequence, or A and B
                share the same equations (crosslink link_type entails or
                same-mathematics only). No process in time is claimed.
                An untyped link, even with support: mathematics, is not
                in this class.
    evidential  a test record bears on a claim (tests.related,
                programs.related -> test, register our_tests)
    thematic    related / nearest / same-topic / pattern / analogy, and
                attempts.explains (an attempt points at the stage, dial or
                atlas link it offers to explain; not a causal claim)
    provenance  a card was derived from a parent card
    lineage     the family tree of attempts (programs.lineage): descends-from,
                reduces-to, killed-by (when the killer has its own record),
                shares-prediction. The edge label is the edge's basis
                (cited / standard / guess).

Holes are part of the map: orphan nodes, thin fields and empty field pairs
are listed in "coverage" and are not hidden.

    python3 -m verify.gen_fullmap --out dist/site/data/fullmap.json
    python3 -m verify.gen_fullmap --check
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
from pathlib import Path

from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]
GITHUB_BLOB = "https://github.com/sajjaddadashpour/consequence-atlas/blob/main"
FORMAT = "consequence-atlas-fullmap"
FORMAT_VERSION = "0.1.0"
CLASSES = ("causal", "constraint", "mathematical", "evidential", "thematic", "provenance", "lineage")
NOTE = (
    "Every node and every relation already written in the repository files. "
    "No edge is inferred. Orphans, thin fields and empty field pairs are the "
    "missing parts of the map and are listed, not hidden."
)
# Fields are taken from the files. Where a kind has no field in its file,
# this default is used and the node says so (field_source: kind-default).
# Cards and dead-ends with no field are the atlas's own toy-universe engine
# runs (the starter experiments), so they count as `engine`, not as PRR.
# Meanings with no field are the PRR lens's own terms.
KIND_DEFAULT_FIELD = {
    "stage": "chain",
    "atlas-link": "chain",
    "dial": "chain",
    "card": "engine",
    "dead-end": "engine",
    "meaning": "prr",
}
CAUSAL_LINK_TYPES = frozenset({"causes"})
CONSTRAINT_LINK_TYPES = frozenset({"constrains"})
HUB_RELATIONS = ("xl-field-a", "xl-field-b")
MATHEMATICAL_LINK_TYPES = frozenset({"entails", "same-mathematics"})
THEMATIC_LINK_TYPES = frozenset({"co-occurs"})


def _yaml() -> YAML:
    return YAML(typ="safe")


def git_commit(root: Path) -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, stderr=subprocess.DEVNULL, text=True
        )
        return out.strip() or None
    except (OSError, subprocess.CalledProcessError):
        return None


def _rel(root: Path, path: Path) -> str:
    return str(path.relative_to(root)).replace("\\", "/")


def _load_yaml_dir(root: Path, folder: str) -> list[tuple[str, dict]]:
    loader = _yaml()
    out = []
    base = root / folder
    if not base.is_dir():
        return out
    for path in sorted(base.glob("*.yaml")):
        data = loader.load(path.read_text(encoding="utf-8")) or {}
        if isinstance(data, dict) and data.get("id"):
            out.append((_rel(root, path), data))
    return out


def _short(text: object, limit: int = 220) -> str | None:
    if text is None:
        return None
    s = " ".join(str(text).split())
    return s if len(s) <= limit else s[: limit - 1] + "…"


def crosslink_class(data: dict) -> tuple[str, str]:
    """Class of a crosslink's own a->b claim, from its stored fields only."""
    support = data.get("support")
    label = data.get("label")
    link_type = data.get("link_type")
    if support == "analogy" or label == "ANALOGY-ONLY":
        return "thematic", "support: analogy"
    if link_type in CONSTRAINT_LINK_TYPES:
        # link_type is the more specific field: a crosslink typed `constrains`
        # is a limit even where its claim field says `cause`.
        return "constraint", f"link_type: {link_type}"
    if link_type in CAUSAL_LINK_TYPES:
        return "causal", f"link_type: {link_type}"
    if link_type in MATHEMATICAL_LINK_TYPES:
        return "mathematical", f"link_type: {link_type}"
    if link_type in THEMATIC_LINK_TYPES:
        return "thematic", f"link_type: {link_type}"
    if data.get("claim") == "cause":
        return "causal", "claim: cause"
    return "thematic", f"claim: {data.get('claim')}"


class _Builder:
    def __init__(self, root: Path):
        self.root = root
        self.nodes: dict[str, dict] = {}
        self.edges: dict[tuple[str, str, str], dict] = {}
        self.inventory: Counter = Counter()
        self.unresolved: list[dict] = []
        self.unstructured: list[dict] = []

    # nodes -----------------------------------------------------------
    def node(self, nid: str, kind: str, name: str, path: str, *, field=None, label=None, **extra) -> None:
        if nid in self.nodes:
            raise ValueError(f"duplicate node id {nid}")
        field_source = "file"
        if not field:
            field = KIND_DEFAULT_FIELD.get(kind, "unknown")
            field_source = "kind-default"
        rec = {
            "id": nid,
            "kind": kind,
            "name": _short(name, 160) or nid,
            "field": field,
            "field_source": field_source,
            "label": label,
            "path": path,
        }
        rec.update({k: v for k, v in extra.items() if v is not None})
        self.nodes[nid] = rec

    # edges -----------------------------------------------------------
    def edge(self, src: str, dst: str, relation: str, klass: str, source_file: str, source_field: str,
             *, label=None, support=None, note=None) -> None:
        assert klass in CLASSES, klass
        self.inventory[relation] += 1
        if src not in self.nodes or dst not in self.nodes:
            self.unresolved.append(
                {"relation": relation, "from": src, "to": dst, "source_file": source_file, "source_field": source_field}
            )
            return
        key = (relation, src, dst)
        prov = {"file": source_file, "field": source_field}
        if key in self.edges:
            self.edges[key]["mentions"] += 1
            if prov not in self.edges[key]["sources"]:
                self.edges[key]["sources"].append(prov)
            return
        rec = {
            "id": f"{relation}:{src}->{dst}",
            "source": src,
            "target": dst,
            "relation": relation,
            "class": klass,
            "label": label,
            "support": support,
            "sources": [prov],
            "mentions": 1,
        }
        if note:
            rec["note"] = note
        self.edges[key] = rec


def build_fullmap(root: Path) -> dict:
    b = _Builder(root)
    loader = _yaml()

    # ---- nodes -------------------------------------------------------
    stages = _load_yaml_dir(root, "atlas/stages")
    for path, d in stages:
        b.node(d["id"], "stage", d.get("name") or d["id"], path, order=d.get("order"))
    dials = _load_yaml_dir(root, "dials")
    for path, d in dials:
        b.node(d["id"], "dial", d.get("name") or d["id"], path, symbol=d.get("symbol"))
    links = _load_yaml_dir(root, "atlas/links")
    for path, d in links:
        b.node(d["id"], "atlas-link", d.get("plain") or d["id"], path, label=d.get("label"),
               status=d.get("status"), condition=d.get("condition"), page=f"registry.html#link/{d['id']}")
    meanings = []
    for path in sorted((root / "meanings").glob("*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        meanings.append((_rel(root, path), d))
        b.node(d["id"], "meaning", f"{d.get('symbol') or ''} {d['id']}".strip(), _rel(root, path),
               label=None, definition=_short(d.get("definition")))
    cards = []
    for bucket, kind in (("cards", "card"), ("dead-ends", "dead-end")):
        base = root / bucket
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("card.json")):
            d = json.loads(path.read_text(encoding="utf-8"))
            cards.append((_rel(root, path), kind, d))
            b.node(d["id"], kind, (d.get("plain") if isinstance(d.get("plain"), str) else None) or d["id"],
                   _rel(root, path), label=d.get("label"), family=d.get("family"),
                   page=f"registry.html#card/{d['id']}")
    crosslinks = _load_yaml_dir(root, "atlas/crosslinks")
    xl_by_id = {}
    for path, d in crosslinks:
        xl_by_id[d["id"]] = d
        klass, basis = crosslink_class(d)
        a, bb = d.get("a") or {}, d.get("b") or {}
        b.node(d["id"], "crosslink", d.get("plain") if isinstance(d.get("plain"), str) else (d.get("connection") or d["id"]),
               path, field=a.get("field"), label=d.get("label"), status=d.get("status"),
               fields=[a.get("field"), bb.get("field")], claim=d.get("claim"), support=d.get("support"),
               link_type=d.get("link_type"), claim_class=klass, claim_class_basis=basis,
               rival_set=d.get("rival_set"), rival_role=d.get("rival_role"), relation=d.get("relation"),
               a_pattern=_short(a.get("pattern")), b_pattern=_short(bb.get("pattern")),
               page=f"registry.html#crosslink/{d['id']}")
    attempts = {}
    for folder, kind in (("atlas/attempts/programs", "program"), ("atlas/attempts/tests", "test"),
                         ("atlas/attempts/ideas", "idea")):
        attempts[kind] = _load_yaml_dir(root, folder)
        for path, d in attempts[kind]:
            b.node(d["id"], kind, d.get("title") or d["id"], path, field=d.get("field"),
                   label=d.get("label"), verdict=d.get("verdict"), status=d.get("status"))

    # ---- edges: stage chain -----------------------------------------
    for path, d in stages:
        for req in d.get("requires") or []:
            b.edge(req, d["id"], "stage-requires", "causal", path, "requires")
    dial_vars = {d["id"].replace("-", "_"): d["id"] for _, d in dials}
    for path, d in links:
        lab = d.get("label")
        sup = f"{len(d.get('sources') or [])} sources"
        b.edge(d["from"], d["id"], "link-from", "causal", path, "from", label=lab, support=sup)
        b.edge(d["id"], d["to"], "link-to", "causal", path, "to", label=lab, support=sup)
        window = d.get("window") or {}
        if isinstance(window, dict) and window.get("dial"):
            b.edge(window["dial"], d["id"], "dial-constrains", "constraint", path, "window.dial", label=lab)
        tokens = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", str(d.get("condition") or "")))
        for var in sorted(tokens & set(dial_vars)):
            b.edge(dial_vars[var], d["id"], "dial-constrains", "constraint", path, "condition", label=lab)

    # ---- edges: cards ------------------------------------------------
    for path, kind, d in cards:
        for parent in d.get("parents") or []:
            b.edge(parent, d["id"], "card-parent", "provenance", path, "parents", label=d.get("label"))
        for m in d.get("meanings") or []:
            b.edge(d["id"], m, "card-meaning", "thematic", path, "meanings", label=d.get("label"))
        for near in (d.get("novelty") or {}).get("nearest_cards") or []:
            b.edge(d["id"], near, "card-nearest", "thematic", path, "novelty.nearest_cards", label=d.get("label"))

    # ---- field hubs: a crosslink's a.field and b.field are its endpoints ----
    xl_fields = sorted({f for _, d in crosslinks for f in ((d.get("a") or {}).get("field"), (d.get("b") or {}).get("field")) if f})
    for f in xl_fields:
        b.nodes[f"field:{f}"] = {
            "id": f"field:{f}", "kind": "field", "name": f, "field": f, "field_source": "file",
            "label": None, "path": "atlas/crosslinks",
        }

    # ---- edges: crosslinks ------------------------------------------
    questions = {}
    for path, d in crosslinks:
        if d.get("rival_role") == "question" and d.get("rival_set"):
            questions.setdefault(d["rival_set"], d["id"])
    for path, d in crosslinks:
        klass, _basis = crosslink_class(d)
        lab, sup = d.get("label"), d.get("support")
        fa, fb = (d.get("a") or {}).get("field"), (d.get("b") or {}).get("field")
        if fa:
            b.edge(f"field:{fa}", d["id"], "xl-field-a", klass, path, "a.field", label=lab, support=sup)
        if fb:
            b.edge(d["id"], f"field:{fb}", "xl-field-b", klass, path, "b.field", label=lab, support=sup)
        for side in ("a", "b"):
            for ref in (d.get(side) or {}).get("refs") or []:
                target = xl_by_id.get(ref)
                if target is not None and target.get("rival_role") == "question":
                    rel, k = "xl-answers-question", "thematic"
                elif b.nodes.get(ref, {}).get("kind") == "program":
                    rel, k = "xl-program", "thematic"
                else:
                    rel, k = f"xl-{side}-ref", klass
                if side == "a" and rel == f"xl-{side}-ref":
                    b.edge(ref, d["id"], rel, k, path, f"{side}.refs", label=lab, support=sup)
                else:
                    b.edge(d["id"], ref, rel, k, path, f"{side}.refs", label=lab, support=sup)
        for rel_id in d.get("related") or []:
            b.edge(d["id"], rel_id, "xl-related", "thematic", path, "related", label=lab, support=sup)
        rs = d.get("rival_set")
        q = questions.get(rs) if rs else None
        if q and q != d["id"] and d.get("rival_role") in ("rival", "other"):
            b.edge(d["id"], q, "xl-rival-set", "thematic", path, "rival_set", label=lab, support=sup,
                   note=f"rival set {rs} ({d.get('relation')})")
        b.inventory["xl-rivals-listed (not drawn; see rival_set)"] += len(
            [r for r in d.get("rivals") or [] if r != d["id"]]
        )

    # ---- edges: attempts --------------------------------------------
    for path, d in attempts["program"]:
        for ref in d.get("related") or []:
            if b.nodes.get(ref, {}).get("kind") == "test":
                b.edge(ref, d["id"], "test-bears-on", "evidential", path, "related",
                       label=b.nodes[ref].get("verdict"))
            else:
                b.edge(d["id"], ref, "program-related", "thematic", path, "related", label=d.get("label"))
    for kind in ("program", "test", "idea"):
        for path, d in attempts[kind]:
            for item in d.get("explains") or []:
                if isinstance(item, dict) and item.get("target"):
                    b.edge(d["id"], item["target"], "attempt-explains", "thematic", path, "explains",
                           label=d.get("label"), note=f"basis: {item.get('basis')}")
            for e in d.get("lineage") or []:
                if not isinstance(e, dict) or not e.get("to"):
                    continue
                note = e.get("prediction") or e.get("experiment") or e.get("note")
                b.edge(d["id"], e["to"], f"lineage-{e.get('type')}", "lineage", path, "lineage",
                       label=e.get("basis"), note=note)
    for path, d in attempts["test"]:
        for ref in d.get("related") or []:
            b.edge(d["id"], ref, "test-bears-on", "evidential", path, "related", label=d.get("verdict"))
        for ref in d.get("related_pending") or []:
            b.unstructured.append({"file": path, "field": "related_pending", "value": ref})
    for path, d in attempts["idea"]:
        for ref in d.get("related") or []:
            b.edge(d["id"], ref, "idea-related", "thematic", path, "related", label=d.get("label"))
    reg = root / "atlas" / "attempts" / "register.csv"
    if reg.is_file():
        rel = _rel(root, reg)
        with reg.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                pid = row.get("card_id")
                for tid in (row.get("our_tests") or "").split():
                    b.edge(tid, pid, "test-bears-on", "evidential", rel, "our_tests",
                           label=b.nodes.get(tid, {}).get("verdict"))
                for mid in (row.get("main_ids") or "").split():
                    b.edge(pid, mid, "program-in-main-atlas", "thematic", rel, "main_ids")

    # ---- known unstructured relational text (reported, not drawn) ----
    if (root / "atlas" / "backward" / "carers.yaml").is_file():
        b.unstructured.append({"file": "atlas/backward/carers.yaml", "field": "bridge_premises",
                               "value": "free-text premises that name link ids; not parsed"})

    return _finish(b, root)


def _finish(b: _Builder, root: Path) -> dict:
    nodes = [b.nodes[k] for k in sorted(b.nodes)]
    edges = sorted(b.edges.values(), key=lambda e: e["id"])
    degree: Counter = Counter()
    for e in edges:
        degree[e["source"]] += 1
        degree[e["target"]] += 1
    for n in nodes:
        n["degree"] = degree.get(n["id"], 0)

    # connected components (undirected)
    parent = {n["id"]: n["id"] for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for e in edges:
        ra, rb = find(e["source"]), find(e["target"])
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    comp_sizes = Counter(find(n["id"]) for n in nodes)
    sizes = sorted(comp_sizes.values(), reverse=True)

    # field coverage --------------------------------------------------
    def end_field(edge: dict, end: str) -> str:
        node = b.nodes[edge[end]]
        if node["kind"] == "crosslink":
            f = node.get("fields") or [node["field"], node["field"]]
            if edge["sources"][0]["field"] in ("b.refs", "b.field"):
                return f[1] or node["field"]
            return f[0] or node["field"]
        return node["field"]

    fields = sorted({n["field"] for n in nodes} | {f for n in nodes for f in (n.get("fields") or []) if f})
    pair_xl: Counter = Counter()
    pair_edges: Counter = Counter()
    pair_class: dict = defaultdict(Counter)
    for n in nodes:
        if n["kind"] == "crosslink":
            fa, fb = n["fields"]
            key = tuple(sorted([fa, fb]))
            pair_xl[key] += 1
            pair_class[key][n["claim_class"]] += 1
    for e in edges:
        if e["relation"] in ("xl-field-a", "xl-field-b"):
            continue
        key = tuple(sorted([end_field(e, "source"), end_field(e, "target")]))
        pair_edges[key] += 1
        pair_class[key][e["class"]] += 1
    pairs = []
    for fa, fb in combinations_with_replacement(fields, 2):
        key = (fa, fb)
        pairs.append({
            "fields": [fa, fb],
            "crosslinks": pair_xl.get(key, 0),
            "edges": pair_edges.get(key, 0),
            "total": pair_xl.get(key, 0) + pair_edges.get(key, 0),
            "by_class": {k: pair_class[key].get(k, 0) for k in CLASSES},
        })
    per_field = []
    for f in fields:
        fnodes = [n for n in nodes if n["field"] == f or f in (n.get("fields") or [])]
        cross = sum(p["total"] for p in pairs if f in p["fields"] and p["fields"][0] != p["fields"][1])
        per_field.append({
            "field": f,
            "nodes": len(fnodes),
            "orphans": sum(1 for n in fnodes if n["degree"] == 0),
            "cross_field_relations": cross,
            "causal_edges": sum(1 for e in edges if e["class"] == "causal"
                                and f in (end_field(e, "source"), end_field(e, "target"))),
            "constraint_edges": sum(1 for e in edges if e["class"] == "constraint"
                                    and f in (end_field(e, "source"), end_field(e, "target"))),
            "mathematical_edges": sum(1 for e in edges if e["class"] == "mathematical"
                                      and f in (end_field(e, "source"), end_field(e, "target"))),
        })
    orphans = [{"id": n["id"], "kind": n["kind"], "field": n["field"], "label": n["label"], "path": n["path"]}
               for n in nodes if n["degree"] == 0]
    cross_pairs = [p for p in pairs if p["fields"][0] != p["fields"][1]]
    empty_pairs = [p["fields"] for p in cross_pairs if p["total"] == 0]
    thin = sorted([p for p in cross_pairs if p["total"] > 0], key=lambda p: (p["total"], p["fields"]))[:10]

    xl_nodes = [n for n in nodes if n["kind"] == "crosslink"]
    limited_links = {e["target"] for e in edges if e["relation"] == "dial-constrains"}
    n_atlas = sum(1 for n in nodes if n["kind"] == "atlas-link")
    n_req = sum(1 for e in edges if e["relation"] == "stage-requires")
    n_xl_causal = sum(1 for n in xl_nodes if n["claim_class"] == "causal")
    n_xl_constraint = sum(1 for n in xl_nodes if n["claim_class"] == "constraint")
    n_xl_math = sum(1 for n in xl_nodes if n["claim_class"] == "mathematical")
    typed_links = {
        "causal": {"atlas_links": n_atlas, "stage_requires": n_req, "crosslinks": n_xl_causal,
                   "total": n_atlas + n_req + n_xl_causal},
        "constraint": {"crosslinks": n_xl_constraint, "atlas_links_with_dial_limit": len(limited_links),
                       "total": n_xl_constraint + len(limited_links)},
        # Mathematical crosslinks are counted apart: they are neither causal nor constraint records.
        "mathematical": {"crosslinks": n_xl_math, "total": n_xl_math},
        # An atlas link with a dial limit is one record counted once here.
        "distinct_records": n_atlas + n_req + n_xl_causal + n_xl_constraint,
    }
    constraint_crosslinks = [
        {"id": n["id"], "fields": n["fields"], "claim": n.get("claim"), "label": n["label"],
         "status": n.get("status"), "basis": n["claim_class_basis"]}
        for n in xl_nodes if n["claim_class"] == "constraint"
    ]

    counts = {
        "nodes": len(nodes),
        "edges": len(edges),
        "nodes_by_kind": dict(sorted(Counter(n["kind"] for n in nodes).items())),
        "edges_by_relation": dict(sorted(Counter(e["relation"] for e in edges).items())),
        "edges_by_class": {k: sum(1 for e in edges if e["class"] == k) for k in CLASSES},
        "relations_in_files": sum(e["mentions"] for e in edges),
        # Field-hub edges (xl-field-a / xl-field-b) only place a crosslink's ends in a field; they are not claims.
        "mathematical_hub_edges": sum(1 for e in edges if e["class"] == "mathematical" and e["relation"] in HUB_RELATIONS),
        "mathematical_record_edges": sum(1 for e in edges if e["class"] == "mathematical" and e["relation"] not in HUB_RELATIONS),
        "causal_hub_edges": sum(1 for e in edges if e["class"] == "causal" and e["relation"] in HUB_RELATIONS),
        "causal_record_edges": sum(1 for e in edges if e["class"] == "causal" and e["relation"] not in HUB_RELATIONS),
        "constraint_hub_edges": sum(1 for e in edges if e["class"] == "constraint" and e["relation"] in HUB_RELATIONS),
        "constraint_record_edges": sum(1 for e in edges if e["class"] == "constraint" and e["relation"] not in HUB_RELATIONS),
        # A typed link is one record that states a causal or constraint relation. It adds
        # several edges (an atlas link adds a from edge and a to edge; a crosslink adds two
        # field-hub edges), so edges overstate how many claims there are.
        "typed_links": typed_links,
        "crosslinks_by_claim_class": dict(sorted(Counter(n["claim_class"] for n in nodes if n["kind"] == "crosslink").items())),
        "orphans": len(orphans),
        "components": len(sizes),
        "largest_component": sizes[0] if sizes else 0,
        "unresolved_refs": len(b.unresolved),
    }
    return {
        "format": FORMAT,
        "format_version": FORMAT_VERSION,
        "source_commit": git_commit(root),
        "github_blob": GITHUB_BLOB,
        "note": NOTE,
        "classes": {
            "causal": "A produces or brings about B, as written in the file (stage requires, atlas link from/to, crosslink link_type causes, or claim: cause with no link_type).",
            "constraint": "A limits B without producing it: a crosslink typed link_type: constrains, or a dial window/condition on an atlas link. A limit rules outcomes out; it does not cause one.",
            "mathematical": "B follows from A as a mathematical consequence (link_type entails), or A and B share the same equations or universality class (link_type same-mathematics). Only those two link types land here. An untyped crosslink, even with support: mathematics, stays thematic (or causal if claim: cause). Analogy support stays thematic.",
            "evidential": "A test record bears on a claim (tests.related, programs.related to a test, register.csv our_tests). The edge label is the test verdict.",
            "thematic": "Related, nearest, same rival set, shared meaning, co-occurrence, pattern claim, analogy, or an attempt pointing at the stage, dial or atlas link it offers to explain (attempts.explains). Not a causal claim.",
            "field hubs": "A crosslink's two ends are free-text patterns tagged with a field. The map draws a.field -> crosslink -> b.field through one hub node per field, with the crosslink's own class. A hub is not a claim; it only says which field each end sits in.",
            "provenance": "A card was derived from a parent card.",
            "lineage": "The family tree of attempts, from the lineage field of atlas/attempts files: descends-from (A grew out of B), reduces-to (B is recovered from A in a limit or special case), killed-by (A was excluded by B, drawn only when the killing result has its own record) and shares-prediction (A and B predict the same observable). The edge label is the basis: cited, standard or guess.",
        },
        "counts": counts,
        "constraint_crosslinks": constraint_crosslinks,
        "inventory": dict(sorted(b.inventory.items())),
        "nodes": nodes,
        "edges": edges,
        "coverage": {
            "orphans": orphans,
            "fields": per_field,
            "field_pairs": pairs,
            "empty_cross_field_pairs": empty_pairs,
            "thinnest_cross_field_pairs": [
                {"fields": p["fields"], "total": p["total"], "crosslinks": p["crosslinks"], "edges": p["edges"]} for p in thin
            ],
            "component_sizes": sizes,
            "unresolved_refs": b.unresolved,
            "unstructured": b.unstructured,
        },
    }


def check(doc: dict, root: Path) -> None:
    """Raise AssertionError unless ``doc`` is a faithful map of ``root``."""
    expected = build_fullmap(root)
    if doc["counts"] != expected["counts"]:
        raise AssertionError(f"fullmap counts {doc['counts']} != repository {expected['counts']}")
    ids = {n["id"] for n in doc["nodes"]}
    if len(ids) != len(doc["nodes"]):
        raise AssertionError("duplicate node ids")
    seen = set()
    for e in doc["edges"]:
        if e["source"] not in ids or e["target"] not in ids:
            raise AssertionError(f"edge {e['id']} has an endpoint that is not a node")
        if e["class"] not in CLASSES:
            raise AssertionError(f"edge {e['id']} has unknown class {e['class']}")
        if not e.get("sources") or any(not (root / s["file"]).is_file() for s in e["sources"]):
            raise AssertionError(f"edge {e['id']} does not trace to a source file")
        if e["id"] in seen:
            raise AssertionError(f"duplicate edge id {e['id']}")
        seen.add(e["id"])
    if doc["nodes"] != expected["nodes"] or doc["edges"] != expected["edges"]:
        raise AssertionError("fullmap nodes or edges differ from the repository")


def gaps_markdown(doc: dict) -> str:
    """A plain list of the map's holes, for people to fill. It invents nothing."""
    cov, c = doc["coverage"], doc["counts"]
    commit = (doc.get("source_commit") or "local")[:7]
    pseudo = {"chain"}  # stage, dial and atlas-link nodes only; not a field of knowledge
    pairs = [p for p in cov["field_pairs"] if p["fields"][0] != p["fields"][1]
             and not (set(p["fields"]) & pseudo)]
    empty = [p for p in pairs if p["total"] == 0]
    thin = sorted((p for p in pairs if 0 < p["total"] <= 2), key=lambda p: (p["total"], p["fields"]))
    out = [
        "# Holes in the full map",
        "",
        f"Generated by `python3 -m verify.gen_fullmap --gaps docs/fullmap/GAPS.md` from commit `{commit}`. "
        "This is a snapshot; the live list is on the Full map page and in `data/fullmap.json`. "
        "It lists what is missing. It adds no card, link or edge.",
        "",
        f"{c['nodes']} nodes, {c['edges']} edges, {c['orphans']} orphans, {c['components']} separate pieces.",
        "",
        "How to fill a hole with a real relation (no new card needed):",
        "",
        "- A test, idea or program with no edge: add `related:` ids in its `atlas/attempts/` file, or a card/crosslink that already bears on it.",
        "- A card or dead-end with no edge: it has no `parents`, `meanings` or `novelty.nearest_cards` that the map can follow.",
        "- A crosslink with no edge: add `related:` or `refs:` on an end; both are already in the schema.",
        "- An empty or thin field pair: that is a research gap. A crosslink is only worth adding where a real mechanism or source supports it.",
        "",
        f"## Field pairs with no relation at all ({len(empty)})",
        "",
        "Pairs with the pseudo-field `chain` (stages, dials, atlas links) are left out. "
        "Cards and dead-ends count as field `engine` (the atlas's own toy-universe runs), "
        "and meanings as field `prr`, unless their file says otherwise.",
        "",
    ]
    out.append(", ".join(f"{a} × {b}" for a, b in (p["fields"] for p in empty)) or "None.")
    out += ["", f"## Thin field pairs (1 or 2 relations) ({len(thin)})", "", "| pair | relations | crosslinks | other edges | causal | constraint |", "|---|---|---|---|---|---|"]
    for p in thin:
        bc = p["by_class"]
        out.append(f"| {p['fields'][0]} × {p['fields'][1]} | {p['total']} | {p['crosslinks']} | {p['edges']} | {bc['causal']} | {bc['constraint']} |")
    out += ["", "## Fields", "", "| field | nodes | orphans | cross-field relations | causal edges | constraint edges |", "|---|---|---|---|---|---|"]
    for f in cov["fields"]:
        out.append(f"| {f['field']} | {f['nodes']} | {f['orphans']} | {f['cross_field_relations']} | {f['causal_edges']} | {f['constraint_edges']} |")
    by_kind: dict[str, list[dict]] = defaultdict(list)
    for o in cov["orphans"]:
        by_kind[o["kind"]].append(o)
    out += ["", f"## Orphans ({len(cov['orphans'])} nodes with no relation in any file)", ""]
    for kind in sorted(by_kind, key=lambda k: (-len(by_kind[k]), k)):
        items = sorted(by_kind[kind], key=lambda o: (o["field"], o["id"]))
        out += [f"### {kind} ({len(items)})", ""]
        for o in items:
            out.append(f"- `{o['id']}` ({o['field']}{', ' + o['label'] if o.get('label') else ''}) `{o['path']}`")
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def dumps(doc: dict) -> str:
    return json.dumps(doc, ensure_ascii=False, sort_keys=False, separators=(",", ":")) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--gaps", type=Path, default=None, help="Write the plain list of holes (Markdown) to this path.")
    parser.add_argument("--map", type=Path, default=None, help="Existing fullmap.json to check.")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    built = build_fullmap(root)
    if args.check:
        doc = json.loads(args.map.read_text(encoding="utf-8")) if args.map else built
        try:
            check(doc, root)
        except AssertionError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        c = built["counts"]
        print(f"fullmap ok — {c['nodes']} nodes, {c['edges']} edges {c['edges_by_class']}, "
              f"{c['orphans']} orphans, {c['components']} components")
        return 0
    if args.gaps:
        args.gaps.parent.mkdir(parents=True, exist_ok=True)
        args.gaps.write_text(gaps_markdown(built), encoding="utf-8")
        print(f"wrote {args.gaps}")
        if not args.out:
            return 0
    text = dumps(built)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
