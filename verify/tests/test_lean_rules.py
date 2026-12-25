"""The Lean rule set (lean/) must agree with verify.weakest_link on the real repository.

Runs only where the Lean checker is built (`cd lean && lake build`); the Lean workflow in CI builds
it first. Set ATLAS_CHECK to the binary to use another build. With ATLAS_REQUIRE_LEAN=1 (set only
by the Lean workflow) a missing binary or a missing `lake` is a failure, not a skip, so a green check always means
the comparison ran.
"""

from __future__ import annotations

import itertools
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from verify.export_lean_input import export
from verify.validate import CARD_CAP, CARD_DEAD, LINK_CAP, STRENGTH, STRENGTH_RANK, dependency_cap, repo_root
from verify.weakest_link import analyse

ROOT = repo_root()
BIN = Path(os.environ.get("ATLAS_CHECK", ROOT / "lean" / ".lake" / "build" / "bin" / "atlas-check"))

REQUIRE_LEAN = os.environ.get("ATLAS_REQUIRE_LEAN", "") == "1"


def _need(ok: bool, what: str) -> None:
    if not ok:
        if REQUIRE_LEAN:
            pytest.fail(f"{what} (the Lean workflow must not skip the Lean checks)")
        pytest.skip(what)


@pytest.fixture(autouse=True)
def _need_binary():
    _need(BIN.exists(), "Lean checker not built (cd lean && lake build)")


def _lean(records: list[dict], tmp_path: Path) -> dict:
    inp = tmp_path / "records.json"
    inp.write_text(json.dumps(records), encoding="utf-8")
    run = subprocess.run([str(BIN), str(inp)], capture_output=True, text=True, check=True)
    return json.loads(run.stdout)


@pytest.fixture(scope="module")
def both(tmp_path_factory):
    _need(BIN.exists(), "Lean checker not built (cd lean && lake build)")
    tmp = tmp_path_factory.mktemp("lean")
    return analyse(ROOT), _lean(export(ROOT), tmp)


def test_flags_agree(both):
    py, lean = both
    assert lean["flags"] == py["flags"]
    assert lean["proved_flags_match_report"] is True


def test_dead_dependencies_agree(both):
    py, lean = both
    assert lean["dead_dependencies"] == py["dead_dependencies"]


@pytest.mark.parametrize("key", ["hub_refs_skipped", "cross_axis_refs", "cross_axis_capped", "typed_cards"])
def test_counters_agree(both, key):
    py, lean = both
    assert lean[key] == py[key]


def test_question_status_agrees(both):
    py, lean = both
    want = {q["id"]: (q["status"], q["answers"]) for q in py["questions"]}
    got = {q["id"]: (q["status"], q["answers"]) for q in lean["questions"]}
    assert got == want


def test_typed_graph_has_level_certificate(both):
    _, lean = both
    assert lean["typed_cycle_free"] is True


def _rec(i, kind="crosslink", label="CONJECTURE", **kw):
    r = {"id": i, "kind": kind, "path": f"atlas/crosslinks/{i}.yaml", "label": label, "refs": [],
         "rivals": [], "illustrates": [], "rival_role": None, "rival_set": None, "addresses": None}
    r.update(kw)
    return r


def test_synthetic_cases(tmp_path):
    recs = [
        _rec("x.strong", label="ESTABLISHED", depends_on=["x.weak", "c.fail", "l.der"]),
        _rec("x.weak", label="CONJECTURE"),
        _rec("c.fail", kind="card", label="FAILED", path="cards/c.json"),
        _rec("l.der", kind="link", label="DERIVED", path="atlas/links/l.yaml"),
        _rec("x.legacy", label="MAINSTREAM-HYPOTHESIS", refs=["l.dua", "x.rival"], rivals=["x.rival"]),
        _rec("x.rival", label="ANALOGY-ONLY"),
        _rec("l.dua", kind="link", label="DERIVED-UNDER-ASSUMPTION", path="atlas/links/d.yaml"),
        _rec("x.hub", label="CONJECTURE", rival_role="question", refs=["x.weak", "x.rival"]),
        _rec("x.cyc1", label="CONJECTURE", depends_on=["x.cyc2"]),
        _rec("x.cyc2", label="CONJECTURE", depends_on=["x.cyc1"]),
    ]
    out = _lean(recs, tmp_path)
    assert [(f["card"], f["depends_on"]) for f in out["flags"]] == [("x.strong", "x.weak"), ("x.legacy", "l.dua")]
    assert [f["depends_on"] for f in out["dead_dependencies"]] == ["c.fail"]
    assert out["cross_axis_refs"] == 1 and out["cross_axis_capped"] == 1 and out["hub_refs_skipped"] == 2
    assert out["typed_cycle_free"] is False


# Every target kind and label the cap rule knows, plus an unknown label and no label.
TARGETS = (
    [("crosslink", lab) for lab in STRENGTH] + [("attempt", lab) for lab in STRENGTH]
    + [("link", lab) for lab in sorted(LINK_CAP) + ["DERIVED", "IMPORTED"]]
    + [("card", lab) for lab in sorted(CARD_CAP) + sorted(CARD_DEAD)
       + ["REPRODUCED", "DIFFERS", "ROBUST", "KNOWN-MECHANISM", "NOVEL-CANDIDATE"]]
    + [("question", "ESTABLISHED"), ("crosslink", "NOT-A-LABEL"), ("link", None), ("card", None)]
)
_PATH = {"crosslink": "atlas/crosslinks/{}.yaml", "attempt": "atlas/attempts/{}.yaml",
         "link": "atlas/links/{}.yaml", "card": "cards/{}.json", "question": "atlas/questions/{}.yaml"}


def _expected(cases):
    """What verify.validate.dependency_cap and the weakest-link rule say for (dependent, target) pairs."""
    flags, dead, uncapped, capped = [], [], 0, 0
    for dep_id, dep_label, t_id, t_kind, t_label in cases:
        mode, cap = dependency_cap(t_kind, t_label)
        if mode == "none":
            uncapped += 1
        elif mode == "dead":
            dead.append((dep_id, t_id))
        else:
            if t_kind not in ("crosslink", "attempt"):
                capped += 1
            if STRENGTH_RANK[dep_label] > STRENGTH_RANK[cap]:
                flags.append((dep_id, t_id))
    return flags, dead, uncapped, capped


@pytest.mark.parametrize("typed", [True, False], ids=["typed-depends_on", "legacy-refs"])
def test_every_cap_rule_agrees_with_dependency_cap(tmp_path, typed):
    """Every target kind x label x dependent strength, compared with verify.validate.dependency_cap
    (the function verify.weakest_link and python3 -m verify use), flags and dead lists edge by edge."""
    recs, cases = [], []
    for n, (t_kind, t_label) in enumerate(TARGETS):
        t_id = f"t{n}.{t_kind}"
        recs.append(_rec(t_id, kind=t_kind, label=t_label, path=_PATH[t_kind].format(t_id)))
    for (n, (t_kind, t_label)), dep_label in itertools.product(enumerate(TARGETS), STRENGTH):
        t_id, dep_id = f"t{n}.{t_kind}", f"x.{n}.{dep_label.lower()}"
        dep = {"depends_on": [t_id]} if typed else {"refs": [t_id]}
        recs.append(_rec(dep_id, label=dep_label, **dep))
        cases.append((dep_id, dep_label, t_id, t_kind, t_label))
    want_flags, want_dead, uncapped, capped = _expected(cases)
    out = _lean(recs, tmp_path)
    got_flags = [(f["card"], f["depends_on"]) for f in out["flags"]]
    # the crosslink targets themselves have no deps; only the x.* dependents can be flagged
    assert got_flags == want_flags
    assert [(f["card"], f["depends_on"]) for f in out["dead_dependencies"]] == want_dead
    assert (out["cross_axis_refs"], out["cross_axis_capped"]) == (uncapped, capped)
    assert out["proved_flags_match_report"] is True
    assert want_flags and want_dead and uncapped and capped  # the table really exercises every mode


def test_legacy_refs_skip_rivals_and_illustrations(tmp_path):
    """A legacy ref also listed under rivals or illustrates is not a dependency (selectedDeps)."""
    recs = [
        _rec("x.weak", label="ANALOGY-ONLY"),
        _rec("x.ill", label="ESTABLISHED", refs=["x.weak"], illustrates=["x.weak"]),
        _rec("x.riv", label="ESTABLISHED", refs=["x.weak"], rivals=["x.weak"]),
        _rec("x.plain", label="ESTABLISHED", refs=["x.weak"]),
    ]
    out = _lean(recs, tmp_path)
    assert [(f["card"], f["depends_on"]) for f in out["flags"]] == [("x.plain", "x.weak")]


def test_dead_target_is_reported_not_flagged(tmp_path):
    """A FAILED card under a typed claim is a dead dependency and never a flag, at every strength."""
    recs = [_rec("c.fail", kind="card", label="FAILED", path="cards/c.json")]
    recs += [_rec(f"x.{s.lower()}", label=s, depends_on=["c.fail"]) for s in STRENGTH]
    out = _lean(recs, tmp_path)
    assert out["flags"] == []
    assert [f["card"] for f in out["dead_dependencies"]] == [f"x.{s.lower()}" for s in STRENGTH]


def test_duplicate_id_last_record_wins(tmp_path):
    """Two records with one id: the last one is used, as Python's {id: doc} keeps the last."""
    recs = [
        _rec("x.dup", label="ESTABLISHED"),
        _rec("x.dup", label="ANALOGY-ONLY"),
        _rec("x.top", label="CONJECTURE", depends_on=["x.dup"]),
    ]
    out = _lean(recs, tmp_path)
    assert [(f["card"], f["depends_on"]) for f in out["flags"]] == [("x.top", "x.dup")]


LEAN_SOURCES = [f for f in (ROOT / "lean").rglob("*.lean") if ".lake" not in f.parts]
BANNED = re.compile(r"\b(sorry|admit|axiom|unsafe|opaque|partial|native_decide|implemented_by|extern)\b|\+native")


def _strip_comments(text: str) -> str:
    """Code only: drops block and doc comments (not nested here), line comments and string literals
    (Audit.lean names the banned words in its messages)."""
    text = re.sub(r"/-.*?-/", " ", text, flags=re.S)
    text = re.sub(r"--[^\n]*", " ", text)
    return re.sub(r'"(?:[^"\\\n]|\\.)*"', '""', text)


@pytest.mark.parametrize("path", LEAN_SOURCES, ids=lambda p: str(p.relative_to(ROOT / "lean")))
def test_no_escape_hatch_in_rules(path):
    """No `sorry`, `admit`, `axiom`, `unsafe`, `opaque`, `partial`, `native_decide`, `+native`,
    `implemented_by` or `extern` in any Lean source, at any position, outside comments. The build
    (warningAsError) and the generated audit catch these too; this is a third, independent guard."""
    code = _strip_comments(path.read_text(encoding="utf-8"))
    hits = sorted({m.group(0) for m in BANNED.finditer(code)})
    assert not hits, f"{path}: {hits}"


def test_lake_turns_warnings_into_errors():
    """A `sorry` is only a warning in Lean; the lakefile makes every warning fail the build."""
    lakefile = (ROOT / "lean" / "lakefile.toml").read_text(encoding="utf-8")
    assert lakefile.count("leanOptions = { warningAsError = true }") == 2


def test_bench_alpha_band_is_the_one_lean_proves(tmp_path):
    """`Atlas.Measured.Alpha.benchBand` is proved to be the five-uncertainty band around the four
    cited measurements, and to exclude Wyler's value. That says something about the bench only while
    `c.alpha-value` uses the same two numbers, so Lean compares them here, exactly."""
    from bench import core

    _need(shutil.which("lake") is not None, "lake not on PATH")
    check = next(c for c in core.load_ledger() if c["id"] == "c.alpha-value")
    low, high = (repr(x) for x in check["check"]["between"])

    def same(lo: str, hi: str) -> bool:
        probe = tmp_path / "Band.lean"
        probe.write_text(
            "import AtlasRules\n"
            f"example : Atlas.Measured.Alpha.benchBand = \u27e8{lo}, {hi}\u27e9 := by decide +kernel\n",
            encoding="utf-8")
        run = subprocess.run(["lake", "env", "lean", str(probe)], cwd=ROOT / "lean", capture_output=True, text=True)
        return run.returncode == 0

    assert same(low, high), f"bench band [{low}, {high}] differs from Atlas.Measured.Alpha.benchBand"
    assert not same("137.0355", high), "the comparison must reject the old, too-wide band"


STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def test_audit_covers_every_declaration():
    """Audit.lean walks every declaration of every AtlasRules module (no hand list) and fails on any
    axiom beyond the standard three, any declared axiom, unsafe, opaque, partial, implemented_by or
    extern. It must run, pass, and have audited at least every `theorem` the sources declare."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    run = subprocess.run(["lake", "env", "lean", "Audit.lean"], cwd=ROOT / "lean", capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    m = re.search(r"audit ok: (\d+) declarations, (\d+) theorems, axioms within \[(.*?)\]", run.stdout)
    assert m, run.stdout
    assert set(x.strip() for x in m.group(3).split(",")) == STANDARD_AXIOMS
    declared = sum(len(re.findall(r"^\s*(?:private\s+)?theorem\s", _strip_comments(f.read_text(encoding="utf-8")), re.M))
                   for f in LEAN_SOURCES if f.parts[-1] not in ("Main.lean", "Audit.lean"))
    assert int(m.group(2)) >= declared > 0


def _bindings() -> list[tuple[str, str, list[str]]]:
    """(link id, theorem, inputs) for every `lean:` entry on an atlas link."""
    from verify.validate import validate_root

    out: list[tuple[str, str, list[str]]] = []
    for d in validate_root(ROOT).documents:
        if d.kind == "link" and isinstance(d.document, dict):
            for e in d.document.get("lean") or []:
                if isinstance(e, dict) and isinstance(e.get("theorem"), str):
                    out.append((d.document["id"], e["theorem"], [i for i in e.get("inputs") or [] if isinstance(i, str)]))
    return out


def _bound_theorems() -> list[str]:
    return sorted({t for _, t, _ in _bindings()})


def _probe(tmp_path: Path, names: list[str]) -> str:
    """Run Lean once on every named theorem: its axioms, and the sources its type cites."""
    probe = tmp_path / "Bound.lean"
    quoted = ", ".join(f"`{n}" for n in names)
    probe.write_text(
        "import AtlasRules\nimport Lean\n"
        + "".join(f"#print axioms {n}\n" for n in names)
        + "open Lean Meta in\n#eval show MetaM Unit from do\n"
        + f"  for n in [{quoted}] do\n"
        + "    let some ci := (← getEnv).find? n | throwError \"missing {n}\"\n"
        + "    IO.println s!\"cites {n}: {String.intercalate \",\" (Atlas.citesOf ci.type).eraseDups}\"\n",
        encoding="utf-8")
    run = subprocess.run(["lake", "env", "lean", str(probe)], cwd=ROOT / "lean", capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    return run.stdout


def test_bound_theorems_build_on_standard_axioms_only(tmp_path):
    """Every theorem an atlas link names (`lean:`) is checked by Lean itself here, not only found by
    name: it must elaborate, and `#print axioms` must show nothing beyond the standard three (no
    sorryAx, no Lean.ofReduceBool)."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    names = _bound_theorems()
    assert names, "no atlas link names a Lean theorem"
    out = _probe(tmp_path, names)
    seen = 0
    for line in out.splitlines():
        if m := re.match(r"'([^']+)' depends on axioms: \[(.*)\]", line):
            seen += 1
            used = {a.strip() for a in m.group(2).split(",") if a.strip()}
            assert used <= STANDARD_AXIOMS, f"{m.group(1)} uses {sorted(used - STANDARD_AXIOMS)}"
        elif re.match(r"'([^']+)' does not depend on any axioms", line):
            seen += 1
    assert seen == len(names), out


def test_bound_theorems_cite_exactly_their_declared_inputs(tmp_path):
    """A theorem that takes an imported fact as `Cites src P` names `src` in its own type. The
    sources Lean finds there must be exactly the non-`derive.*` inputs the link declares for that
    theorem: nothing cited that the link does not declare, and nothing declared that the theorem
    does not take as a `Cites` hypothesis. `derive.*` inputs are our own scripts, not sources, and
    are never cited. So the match of hypotheses to sources is checked by machine on every link."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    bindings = _bindings()
    out = _probe(tmp_path, sorted({t for _, t, _ in bindings}))
    cites = {}
    for line in out.splitlines():
        if m := re.match(r"cites (\S+): (.*)$", line):
            cites[m.group(1)] = {c for c in m.group(2).split(",") if c}
    assert set(cites) == {t for _, t, _ in bindings}, out
    for link, theorem, inputs in bindings:
        declared = {i for i in inputs if not i.startswith("derive.")}
        extra = cites[theorem] - declared
        assert not extra, f"{link}: {theorem} cites {sorted(extra)}, not in the binding's inputs {inputs}"
        missing = declared - cites[theorem]
        assert not missing, (f"{link}: {theorem} lists {sorted(missing)} as inputs but does not take "
                             f"them as Cites hypotheses")

def _statement_bindings() -> list[tuple[str, str, str, str]]:
    """(link id, theorem, statement, shows) for every `lean:` entry on an atlas link."""
    from verify.validate import validate_root

    out = []
    for d in validate_root(ROOT).documents:
        if d.kind == "link" and isinstance(d.document, dict):
            for e in d.document.get("lean") or []:
                if isinstance(e, dict):
                    out.append((d.document["id"], e.get("theorem"), e.get("statement"), e.get("shows")))
    return out


def test_bound_theorems_prove_exactly_their_statements(tmp_path):
    """Needs and promises (docs/design/checking-kernel.md): each bound theorem's statement lives in
    lean/AtlasRules/Statements/, apart from its proof. Lean must find the theorem's type equal to
    the statement's body (`Expr` equality, which ignores only binder names), so the proof cannot
    prove something weaker that happens to typecheck; the statement is a `Prop` definition; and the
    link's `shows:` is the statement's doc comment, so the plain words and the Lean say one thing."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    rows = _statement_bindings()
    assert rows and all(t and st for _, t, st, _ in rows), rows
    pairs = sorted({(t, st) for _, t, st, _ in rows})
    probe = tmp_path / "Statements.lean"
    probe.write_text(
        "import AtlasRules\nimport Lean\n"
        + "open Lean Meta in\n#eval show MetaM Unit from do\n"
        + "  let env ← getEnv\n"
        + f"  for (t, s) in [{', '.join(f'(`{t}, `{st})' for t, st in pairs)}] do\n"
        + "    let some ti := env.find? t | throwError \"missing theorem {t}\"\n"
        + "    let some si := env.find? s | throwError \"missing statement {s}\"\n"
        + "    let some v := si.value? | throwError \"{s} is not a definition\"\n"
        + "    let isProp := si.type == .sort .zero\n"
        + "    let doc := ((← findDocString? env s).getD \"\").replace \"\\n\" \" \"\n"
        + "    IO.println s!\"stmt {t} {s} {ti.type == v} {isProp}\"\n"
        + "    IO.println s!\"doc {s} {doc}\"\n",
        encoding="utf-8")
    run = subprocess.run(["lake", "env", "lean", str(probe)], cwd=ROOT / "lean", capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    match, docs = {}, {}
    for line in run.stdout.splitlines():
        if m := re.match(r"stmt (\S+) (\S+) (true|false) (true|false)$", line):
            match[(m.group(1), m.group(2))] = (m.group(3) == "true", m.group(4) == "true")
        elif m := re.match(r"doc (\S+) ?(.*)$", line):
            docs[m.group(1)] = " ".join(m.group(2).split())
    assert set(match) == set(pairs), run.stdout
    for (t, st), (same, is_prop) in match.items():
        assert is_prop, f"{st} is not a Prop"
        assert same, f"{t} does not prove exactly {st}"
    for link, t, st, shows in rows:
        assert docs.get(st) == " ".join(str(shows).split()), (
            f"{link}: shows: for {t} differs from the doc comment of {st}")


def test_rival_sets_in_lean_match_the_atlas(tmp_path):
    """Step 4 (lean/AtlasRules/Defeasible.lean): every `RivalSet` written in
    lean/AtlasRules/Defeasible/ is a copy of an atlas rival set: its question, relation, other
    branch, named rivals, each rival's `breaks_if` word for word, and the rivals the atlas records
    as killed. Editing the cards without the copy, or the copy without the cards, fails here."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    from verify import kernel
    from verify.validate import validate_root
    names = []
    for f in sorted((ROOT / "lean" / "AtlasRules" / "Defeasible").glob("*.lean")):
        ns = re.search(r"^namespace (\S+)", f.read_text(encoding="utf-8"), re.M).group(1)
        names += [f"{ns}.{n}" for n in re.findall(r"^def (\w+) : RivalSet", f.read_text(encoding="utf-8"), re.M)]
    assert names
    probe = tmp_path / "Rivals.lean"
    probe.write_text(
        "import AtlasRules\nopen Atlas.Defeasible\n"
        + "def rel : Relation → String\n  | .exclusive => \"exclusive\"\n  | .combinable => \"combinable\"\n"
        + "".join(
            f"#eval do\n  let s := {n}\n"
            "  IO.println s!\"set\\t{s.question}\\t{rel s.relation}\\t{s.other}\"\n"
            "  for r in s.rivals do IO.println s!\"rival\\t{s.question}\\t{r}\"\n"
            "  for r in s.killed do IO.println s!\"killed\\t{s.question}\\t{r}\"\n"
            "  for (r, t) in s.breaksIf do IO.println s!\"breaks\\t{s.question}\\t{r}\\t{t}\"\n"
            for n in names),
        encoding="utf-8")
    run = subprocess.run(["lake", "env", "lean", str(probe)], cwd=ROOT / "lean", capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    lean: dict[str, dict] = {}
    for line in run.stdout.splitlines():
        kind, q, *rest = line.split("\t")
        s = lean.setdefault(q, {"rivals": [], "killed": [], "breaks": {}})
        if kind == "set":
            s["relation"], s["other"] = rest
        elif kind == "breaks":
            s["breaks"][rest[0]] = rest[1]
        else:
            s[{"rival": "rivals", "killed": "killed"}[kind]].append(rest[0])
    assert len(lean) == len(names), run.stdout
    records = {d.document["id"]: (d.kind, d.document) for d in validate_root(ROOT).documents
               if isinstance(d.document, dict) and isinstance(d.document.get("id"), str)}
    atlas = kernel.rival_sets(records)
    for q, s in lean.items():
        assert q in atlas, f"{q}: no such rival set in the atlas"
        a = atlas[q]
        assert (s["relation"], s["other"]) == (a["relation"], a["other"]), q
        assert sorted(s["rivals"]) == a["rivals"], q
        assert sorted(s["killed"]) == a["killed"], f"{q}: the atlas records {a['killed']} as killed"
        assert set(s["breaks"]) == set(a["rivals"]), q
        for r, text in s["breaks"].items():
            assert text == records[r][1]["breaks_if"], f"{q}: {r}'s breaks_if differs from the atlas"
def test_bound_theorems_rest_on_their_declared_layer(tmp_path):
    """Step 3 (lean/AtlasRules/Layers.lean): each `lean:` entry names the layer its theorem rests
    on, and Lean reads it from the theorem's type with `Atlas.layerOf`: core when no hypothesis is
    borrowed, borrowed when one is a `Cites`, measured when one puts a value in a range outside any
    `Cites`. The declared layer must be what Lean reads."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    rows = []
    from verify.validate import validate_root
    for d in validate_root(ROOT).documents:
        if d.kind == "link" and isinstance(d.document, dict):
            for e in d.document.get("lean") or []:
                if isinstance(e, dict):
                    rows.append((d.document["id"], e.get("theorem"), e.get("layer")))
    assert rows
    names = sorted({t for _, t, _ in rows})
    probe = tmp_path / "Layers.lean"
    probe.write_text(
        "import AtlasRules\nimport Lean\n"
        + "open Lean Meta in\n#eval show MetaM Unit from do\n"
        + f"  for n in [{', '.join('`' + n for n in names)}] do\n"
        + "    let some ci := (← getEnv).find? n | throwError \"missing {n}\"\n"
        + "    IO.println s!\"layer {n} {(Atlas.layerOf ci.type).name}\"\n",
        encoding="utf-8")
    run = subprocess.run(["lake", "env", "lean", str(probe)], cwd=ROOT / "lean", capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    read = dict(re.findall(r"^layer (\S+) (\S+)$", run.stdout, re.M))
    assert set(read) == set(names), run.stdout
    for link, theorem, layer in rows:
        assert read[theorem] == layer, f"{link}: {theorem} is declared {layer!r}, Lean reads {read[theorem]!r}"


def test_layer_of_reads_hypotheses_only(tmp_path):
    """`layerOf` on small theorems: a range hypothesis outside `Cites` is measured; the same range
    inside a `Cites` is borrowed; a range only in the conclusion assumes nothing (core)."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    probe = tmp_path / "LayerCases.lean"
    probe.write_text(
        "import AtlasRules\nimport Lean\n"
        "def Atlas.Interval.probeIn (x : Rat) : Prop := 0 ≤ x\n"
        "theorem probe_core (x : Rat) (h : 0 ≤ x) : 0 ≤ x := h\n"
        "theorem probe_borrowed (x : Rat) (h : Atlas.Cites \"s\" (0 ≤ x)) : 0 ≤ x := h.holds\n"
        "theorem probe_measured (x : Rat) (h : Atlas.Interval.probeIn x) : 0 ≤ x := h\n"
        "theorem probe_cited_range (x : Rat) (h : Atlas.Cites \"s\" (Atlas.Interval.probeIn x)) : 0 ≤ x := h.holds\n"
        "theorem probe_conclusion (x : Rat) (h : 0 ≤ x) : Atlas.Interval.probeIn x := h\n"
        "theorem probe_mixed (x : Rat) (h : Atlas.Cites \"s\" (0 ≤ x)) (k : Atlas.Interval.probeIn x) : 0 ≤ x := k\n"
        "open Lean Meta in\n#eval show MetaM Unit from do\n"
        "  for n in [`probe_core, `probe_borrowed, `probe_measured, `probe_cited_range, `probe_conclusion, `probe_mixed] do\n"
        "    let some ci := (← getEnv).find? n | throwError \"missing\"\n"
        "    IO.println s!\"layer {n} {(Atlas.layerOf ci.type).name}\"\n",
        encoding="utf-8")
    run = subprocess.run(["lake", "env", "lean", str(probe)], cwd=ROOT / "lean", capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    read = dict(re.findall(r"^layer (\S+) (\S+)$", run.stdout, re.M))
    assert read == {"probe_core": "core", "probe_borrowed": "borrowed", "probe_measured": "measured",
                    "probe_cited_range": "borrowed", "probe_conclusion": "core", "probe_mixed": "measured"}, read


def test_bound_theorems_list_their_defined_numbers(tmp_path):
    """Review of PR 177: `layerOf` reads hypotheses only, so a measured value written into a
    definition (alpha0, beta0, m_e) does not show in the layer. `Atlas.numbersOf` finds every
    Rat-valued definition a theorem's type reaches, at any depth, and each `lean:` entry must list
    exactly those under `numbers:` (none: leave it out)."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    rows = []
    from verify.validate import validate_root
    for d in validate_root(ROOT).documents:
        if d.kind == "link" and isinstance(d.document, dict):
            for e in d.document.get("lean") or []:
                if isinstance(e, dict):
                    rows.append((d.document["id"], e.get("theorem"), sorted(e.get("numbers") or [])))
    names = sorted({t for _, t, _ in rows})
    probe = tmp_path / "Numbers.lean"
    probe.write_text(
        "import AtlasRules\nimport Lean\n"
        "def Atlas.probeNum : Rat := 1 / 137\n"
        "def Atlas.probeProp (x : Rat) : Prop := x < Atlas.probeNum\n"
        "theorem Atlas.probe_hidden : Atlas.probeProp 0 := by unfold Atlas.probeProp Atlas.probeNum; decide +kernel\n"
        "open Lean Meta in\n#eval show MetaM Unit from do\n"
        f"  for n in [`Atlas.probe_hidden, {', '.join('`' + n for n in names)}] do\n"
        "    let some ci := (← getEnv).find? n | throwError \"missing {n}\"\n"
        "    IO.println s!\"numbers {n} {String.intercalate \",\" (Atlas.numbersOf (← getEnv) ci.type)}\"\n",
        encoding="utf-8")
    run = subprocess.run(["lake", "env", "lean", str(probe)], cwd=ROOT / "lean", capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    read = {n: sorted(v.split(",")) if v else [] for n, v in re.findall(r"^numbers (\S+) ?(\S*)$", run.stdout, re.M)}
    # a number two definitions deep is still found
    assert read.pop("Atlas.probe_hidden") == ["Atlas.probeNum"], run.stdout
    assert set(read) == set(names), run.stdout
    for link, theorem, numbers in rows:
        assert read[theorem] == numbers, f"{link}: {theorem} uses {read[theorem]}, the entry lists {numbers}"


def _bound_theorem_names() -> list[str]:
    from verify.validate import validate_root
    return sorted({e["theorem"] for d in validate_root(ROOT).documents
                   if d.kind == "link" and isinstance(d.document, dict)
                   for e in d.document.get("lean") or [] if isinstance(e, dict) and e.get("theorem")})


def test_no_bound_fact_rests_on_a_value(tmp_path):
    """Step 5 (lean/AtlasRules/Ethics.lean): a value is never a fact. A theorem bound to an atlas
    link states a factual claim, so `Atlas.valuesOf` must find no `Values` hypothesis in its type;
    and `valuesOf` does find one where it is written."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    names = _bound_theorem_names()
    assert names
    probe = tmp_path / "Values.lean"
    probe.write_text(
        "import AtlasRules\nimport Lean\n"
        "theorem probe_valued (P : Prop) (h : Atlas.Values \"tradition-a\" P) : P := h.holds\n"
        "open Lean Meta in\n#eval show MetaM Unit from do\n"
        f"  for n in [`probe_valued, {', '.join('`' + n for n in names)}] do\n"
        "    let some ci := (← getEnv).find? n | throwError \"missing {n}\"\n"
        "    IO.println s!\"values {n} {Atlas.valuesOf ci.type}\"\n",
        encoding="utf-8")
    run = subprocess.run(["lake", "env", "lean", str(probe)], cwd=ROOT / "lean", capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    read = dict(re.findall(r"^values (\S+) (.*)$", run.stdout, re.M))
    assert read.pop("probe_valued") == "[tradition-a]", run.stdout
    assert set(read) == set(names), run.stdout
    assert {n: v for n, v in read.items() if v != "[]"} == {}


def test_ethics_theorems_apply_to_a_small_example(tmp_path):
    """The ethics theorems on two made-up traditions (no atlas content yet): a reader who accepts
    only tradition A's value gets A's conclusion; a reader who accepts both gets neither; renaming
    the values changes nothing. The file only builds if each step is proved."""
    _need(shutil.which("lake") is not None, "lake not on PATH")
    probe = tmp_path / "EthicsExample.lean"
    probe.write_text("""import AtlasRules
open Atlas.Ethics Atlas.Defeasible
def forA : MoralArg := { claim := "c", affirms := true, values := ["value-a"] }
def againstB : MoralArg := { claim := "c", affirms := false, values := ["value-b"] }
def ex : Ethic := { values := [{ id := "value-a", heldBy := "tradition-a" }, { id := "value-b", heldBy := "tradition-b" }],
                    args := [forA, againstB] }
example : (ex.af (· = "value-a")).In (.arg forA) := by
  apply follows_from_values
  · intro v hv; simpa [forA] using hv
  · intro b hb hc
    simp [ex] at hb
    rcases hb with rfl | rfl
    · exact absurd hc.2 (by decide)
    · exact ⟨"value-b", by simp [againstB], by decide⟩
example : ¬ (ex.af (fun _ => True)).In (.arg forA) ∧ ¬ (ex.af (fun _ => True)).In (.arg againstB) :=
  have h := accepted_conflict_open ex (fun _ => True) (a := forA) (b := againstB) (by simp [ex]) (by simp [ex])
    ⟨rfl, by decide⟩ (fun _ _ => trivial) (fun _ _ => trivial)
  ⟨h forA (by simp [ex]) rfl, h againstB (by simp [ex]) rfl⟩
example : ¬ (ex.af (fun _ => True)).In (.arg againstB) ↔
    ¬ ((ex.rename id).af (fun v => True)).In ((EArg.arg againstB).rename id) :=
  not_congr (rename_invariant ex (fun _ => True) (σ := id) (τ := id) (fun _ => rfl) (fun _ => rfl) _)
""", encoding="utf-8")
    run = subprocess.run(["lake", "env", "lean", str(probe)], cwd=ROOT / "lean", capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
