"""Causal Kernel v0: weakest link enforced along depends_on, depends_on cycles, standalone
`addresses` answers, and the citation resolver (consequence-atlas#80 follow-ups)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from verify import sources_resolve
from verify.validate import LoadedDocument, _depends_on_rules, dependency_cap, validate_root
from verify.weakest_link import analyse, answers_for, question_status

RIVAL_SET = Path(__file__).parent / "fixtures" / "good" / "rival-set"


ANALOGY = 'analogy: {positive: ["Same shape."], negative: ["Different stuff."], neutral: ["Unknown."]}\n'


def _card(cid: str, label: str = "CONJECTURE", extra: str = "") -> str:
    return (
        f"id: {cid}\n"
        'a: {field: physics, pattern: "A standalone fixture claim."}\n'
        'b: {field: chemistry, pattern: "Its counterpart."}\n'
        'connection: "A fixture card outside any rival set."\n'
        f"label: {label}\n"
        f"support: {'analogy' if label == 'ANALOGY-ONLY' else 'mechanism'}\n"
        "claim: pattern\n"
        'breaks_if: "A measurement that rules this card out."\n'
        "sources: [src.fixture]\n"
        + (ANALOGY if label == "ANALOGY-ONLY" else "")
        + extra
    )


def _tree(tmp_path: Path, cards: dict[str, str] | None = None) -> Path:
    root = tmp_path / "t"
    shutil.copytree(RIVAL_SET, root)
    for name, text in (cards or {}).items():
        (root / "atlas" / "crosslinks" / name).write_text(text, encoding="utf-8")
    return root


def _errors(root: Path) -> str:
    return "\n".join(str(i) for i in validate_root(root).issues)


# --- weakest link along depends_on ---------------------------------------------------------------


def test_stronger_than_dependency_is_an_error(tmp_path):
    root = _tree(tmp_path, {
        "x__base.yaml": _card("x.base", "CONJECTURE"),
        "x__top.yaml": _card("x.top", "MAINSTREAM-HYPOTHESIS", "depends_on: [x.base]\n"),
    })
    text = _errors(root)
    assert "'x.top' is MAINSTREAM-HYPOTHESIS but depends_on 'x.base', which is CONJECTURE" in text


@pytest.mark.parametrize("top", ["CONJECTURE", "ANALOGY-ONLY"])
def test_equal_or_weaker_than_dependency_is_fine(tmp_path, top):
    root = _tree(tmp_path, {
        "x__base.yaml": _card("x.base", "CONJECTURE"),
        "x__top.yaml": _card("x.top", top, "depends_on: [x.base]\n"),
    })
    assert _errors(root) == ""


def test_illustrates_and_untyped_refs_do_not_pass_weakness(tmp_path):
    root = _tree(tmp_path, {
        "x__base.yaml": _card("x.base", "ANALOGY-ONLY"),
        "x__top.yaml": _card(
            "x.top",
            "MAINSTREAM-HYPOTHESIS",
            'illustrates:\n- {ref: x.base, breaks_if: "The example turns out unrelated."}\n',
        ),
    })
    assert _errors(root) == ""
    # Legacy untyped refs are still only reported, never enforced.
    root = _tree(tmp_path / "2", {
        "x__base.yaml": _card("x.base", "ANALOGY-ONLY"),
        "x__top.yaml": _card("x.top", "MAINSTREAM-HYPOTHESIS").replace(
            'pattern: "Its counterpart."}', 'pattern: "Its counterpart.", refs: [x.base]}'
        ),
    })
    assert _errors(root) == ""
    assert [(f["card"], f["typed"]) for f in analyse(root)["flags"]] == [("x.top", False)]


def test_cross_axis_dependency_is_not_compared(tmp_path):
    root = _tree(tmp_path, {"x__top.yaml": _card("x.top", "ESTABLISHED", "depends_on: [l.fixture]\n")})
    link = root / "atlas" / "links"
    link.mkdir(parents=True)
    (link / "fixture.yaml").write_text(
        'id: l.fixture\nfrom: s.a\nto: s.b\nlabel: IMPORTED\ncondition: "true"\nsources: [src.fixture]\n',
        encoding="utf-8",
    )
    assert _errors(root) == ""


def _link_tree(tmp_path: Path, top: str, link_label: str) -> Path:
    root = _tree(tmp_path, {"x__top.yaml": _card("x.top", top, "depends_on: [l.fixture]\n")})
    link = root / "atlas" / "links"
    link.mkdir(parents=True)
    (link / "fixture.yaml").write_text(
        f'id: l.fixture\nfrom: s.a\nto: s.b\nlabel: {link_label}\ncondition: "true"\nsources: [src.fixture]\n'
        + ('assumptions: ["A fixture assumption."]\n' if link_label == "DERIVED-UNDER-ASSUMPTION" else ""),
        encoding="utf-8",
    )
    return root


@pytest.mark.parametrize("link_label", ["CONJECTURE", "DERIVED-UNDER-ASSUMPTION", "CONTESTED"])
def test_unsure_atlas_link_caps_at_conjecture(tmp_path, link_label):
    text = _errors(_link_tree(tmp_path, "ESTABLISHED", link_label))
    assert "'x.top' is ESTABLISHED but depends_on 'l.fixture', which is CONJECTURE" in text
    if link_label != "CONJECTURE":
        assert f"labelled {link_label}, which caps at CONJECTURE" in text


@pytest.mark.parametrize("link_label", ["CONJECTURE", "DERIVED-UNDER-ASSUMPTION", "CONTESTED"])
def test_conjecture_may_rest_on_an_unsure_atlas_link(tmp_path, link_label):
    assert _errors(_link_tree(tmp_path, "CONJECTURE", link_label)) == ""


@pytest.mark.parametrize("link_label", ["DERIVED", "IMPORTED"])
def test_provenance_only_link_sets_no_cap_and_is_counted(tmp_path, link_label):
    root = _link_tree(tmp_path, "ESTABLISHED", link_label)
    assert _errors(root) == ""
    report = analyse(root)
    assert (report["cross_axis_refs"], report["cross_axis_capped"]) == (1, 0)


def test_capped_cross_axis_ref_is_counted_and_flagged_in_report(tmp_path):
    root = _link_tree(tmp_path, "ESTABLISHED", "DERIVED-UNDER-ASSUMPTION")
    report = analyse(root)
    assert report["cross_axis_capped"] == 1
    assert [(f["depends_on"], f["its_label"], f["cap"]) for f in report["flags"]] == [
        ("l.fixture", "DERIVED-UNDER-ASSUMPTION", "CONJECTURE")]


@pytest.mark.parametrize(
    "kind, label, expected",
    [
        ("crosslink", "MAINSTREAM-HYPOTHESIS", ("rank", "MAINSTREAM-HYPOTHESIS")),
        ("attempt", "ESTABLISHED", ("rank", "ESTABLISHED")),
        ("link", "CONJECTURE", ("rank", "CONJECTURE")),
        ("link", "DERIVED-UNDER-ASSUMPTION", ("rank", "CONJECTURE")),
        ("link", "CONTESTED", ("rank", "CONJECTURE")),
        ("link", "ASSUMED", ("rank", "CONJECTURE")),
        ("link", "DERIVED", ("none", "DERIVED")),
        ("link", "IMPORTED", ("none", "IMPORTED")),
        ("card", "CONJECTURE", ("rank", "CONJECTURE")),
        ("card", "REPRODUCED", ("none", "REPRODUCED")),
        ("card", "FAILED", ("dead", "FAILED")),
        ("card", "DEAD-END", ("dead", "DEAD-END")),
        ("card", "INERT-BY-CONSTRUCTION", ("dead", "INERT-BY-CONSTRUCTION")),
        ("stage", None, ("none", None)),
    ],
)
def test_dependency_cap_table(kind, label, expected):
    assert dependency_cap(kind, label) == expected


def _docs(top_label: str, card_label: str) -> list[LoadedDocument]:
    return [
        LoadedDocument(path="atlas/crosslinks/x__top.yaml", kind="crosslink", bucket="atlas",
                       document={"id": "x.top", "label": top_label, "depends_on": ["c.fixture"]}),
        LoadedDocument(path="cards/c.fixture/card.json", kind="card", bucket="cards",
                       document={"id": "c.fixture", "label": card_label}),
    ]


def test_conjecture_card_caps_at_conjecture():
    issues, warnings = _depends_on_rules(_docs("MAINSTREAM-HYPOTHESIS", "CONJECTURE"))
    assert "depends_on 'c.fixture', which is CONJECTURE" in "\n".join(map(str, issues)) and not warnings


@pytest.mark.parametrize("card_label", ["FAILED", "DEAD-END", "INERT-BY-CONSTRUCTION"])
def test_dependency_on_a_failed_card_is_a_warning(card_label):
    issues, warnings = _depends_on_rules(_docs("CONJECTURE", card_label))
    assert not issues
    assert f"an experiment card labelled {card_label}" in "\n".join(map(str, warnings))


def test_reproduced_card_sets_no_cap():
    assert _depends_on_rules(_docs("ESTABLISHED", "REPRODUCED")) == ([], [])


# --- cycles --------------------------------------------------------------------------------------


def test_depends_on_cycle_is_an_error(tmp_path):
    root = _tree(tmp_path, {
        "x__one.yaml": _card("x.one", extra="depends_on: [x.two]\n"),
        "x__two.yaml": _card("x.two", extra="depends_on: [x.three]\n"),
        "x__three.yaml": _card("x.three", extra="depends_on: [x.one]\n"),
    })
    text = _errors(root)
    assert text.count("depends_on cycle") == 1
    assert "x.one -> x.two -> x.three -> x.one" in text


def test_diamond_is_not_a_cycle(tmp_path):
    root = _tree(tmp_path, {
        "x__top.yaml": _card("x.top", extra="depends_on: [x.left, x.right]\n"),
        "x__left.yaml": _card("x.left", extra="depends_on: [x.base]\n"),
        "x__right.yaml": _card("x.right", extra="depends_on: [x.base]\n"),
        "x__base.yaml": _card("x.base"),
    })
    assert _errors(root) == ""


# --- standalone addresses ------------------------------------------------------------------------

Q_STANDALONE = (
    "id: q.solo\nasks: what\nstatement: What is the one fixture answer?\nfields: [physics, chemistry]\n"
    "relation: exclusive\ncard: x.solo-a\nother: x.solo-b\n"
)


def _solo_tree(tmp_path: Path, question: str = Q_STANDALONE) -> Path:
    root = _tree(tmp_path, {
        "x__solo-a.yaml": _card("x.solo-a", "ESTABLISHED", "addresses: q.solo\n"),
        "x__solo-b.yaml": _card("x.solo-b", "CONJECTURE", "addresses: q.solo\n"),
    })
    (root / "atlas" / "questions").mkdir()
    (root / "atlas" / "questions" / "q.solo.yaml").write_text(question, encoding="utf-8")
    return root


def test_question_answered_only_by_standalone_cards_validates(tmp_path):
    root = _solo_tree(tmp_path)
    assert _errors(root) == ""
    q = {x["id"]: x for x in analyse(root)["questions"]}["q.solo"]
    assert (q["answers"], q["status"]) == (2, "answered")


def test_standalone_question_card_must_address_it(tmp_path):
    root = _solo_tree(tmp_path, Q_STANDALONE.replace("card: x.solo-a", "card: x.li-a"))
    assert "card 'x.li-a' must be a crosslink that addresses 'q.solo'" in _errors(root)


def test_question_with_no_answers_at_all_is_an_error(tmp_path):
    root = _tree(tmp_path)
    (root / "atlas" / "questions").mkdir()
    (root / "atlas" / "questions" / "q.solo.yaml").write_text(Q_STANDALONE, encoding="utf-8")
    assert "no crosslink addresses it" in _errors(root)


def test_standalone_card_may_not_address_a_question_with_a_rival_set(tmp_path):
    root = _tree(tmp_path, {"x__stray.yaml": _card("x.stray", "ESTABLISHED", "addresses: q.lithium\n")})
    q_li = next((root / "atlas" / "crosslinks").glob("*li-q.yaml")).read_text(encoding="utf-8")
    assert "rival_set: q.lithium" in q_li  # the fixture's rival set
    text = _errors(root)
    assert "crosslink 'x.stray' addresses 'q.lithium', which has a rival set" in text


def test_answers_combine_rival_set_and_standalone():
    docs = [
        {"id": "q", "rival_set": "q.x", "rival_role": "question", "label": "ESTABLISHED"},
        {"id": "o", "rival_set": "q.x", "rival_role": "other", "label": "ESTABLISHED"},
        {"id": "r", "rival_set": "q.x", "rival_role": "rival", "label": "MAINSTREAM-HYPOTHESIS"},
        {"id": "s", "addresses": "q.x", "label": "MAINSTREAM-HYPOTHESIS"},
        {"id": "elsewhere", "addresses": "q.y", "label": "ESTABLISHED"},
    ]
    assert [d["id"] for d in answers_for("q.x", docs)] == ["r", "s"]
    assert question_status(answers_for("q.x", docs)) == "contested"


# --- citation resolver ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "ident",
    [
        "doi:10.1103/PhysRevLett.116.061102",
        "doi:10.1093/mnras/stab1234",
        "arxiv:2301.01234",
        "arxiv:1207.7214v2",
        "arxiv:0704.0001",
        "doi:10.1016/0370-2693(82)90087-1",
        "doi:10.1002/(SICI)1097-4636(199601)30:1<1::AID-JBM1>3.0.CO;2-#",
        "arxiv:gr-qc/9702052",
        "arxiv:math.GT/0309136",
        "isbn:9780198519492",
        "isbn:0-268-00182-0",
        "isbn:080442957X",
        "url:https://example.org/a/b?c=d",
    ],
)
def test_well_formed_identifiers(ident):
    assert sources_resolve.problems(ident) == []


@pytest.mark.parametrize(
    "ident, expected",
    [
        ("doi:https://doi.org/10.1103/x", "bare DOI"),
        ("doi:10.11/x", "10.<4-9 digits>"),
        ("doi:10.1103/has space", "10.<4-9 digits>"),
        ("arxiv:arXiv:2301.01234", "neither new-style"),
        ("arxiv:2301.123", "neither new-style"),
        ("arxiv:2313.99999", "neither new-style"),
        ("arxiv:0000.0000", "neither new-style"),
        ("arxiv:1234.5678v0", "neither new-style"),
        ("arxiv:0612.1234", "neither new-style"),
        ("arxiv:hep-th/9713200", "neither new-style"),
        ("doi:10.1038/nature12373.", "copied punctuation"),
        ("doi:10.1038/nature12373,", "copied punctuation"),
        ("doi:10.1038/nature12373;", "copied punctuation"),
        ("doi:10.1038/nature12373)", "copied punctuation"),
        ("isbn:9780198519493", "check digit"),
        ("isbn:12345", "check digit"),
        ("url:example.org/page", "absolute http(s)"),
        ("url:https://exa mple.org", "absolute http(s)"),
        ("pmid:12345", "unknown identifier scheme"),
    ],
)
def test_malformed_identifiers(ident, expected):
    assert expected in " ".join(sources_resolve.problems(ident))


def test_links():
    assert sources_resolve.link("doi:10.1103/PhysRevD.110.030001") == "https://doi.org/10.1103/PhysRevD.110.030001"
    assert sources_resolve.link("arxiv:gr-qc/9702052") == "https://arxiv.org/abs/gr-qc/9702052"
    assert sources_resolve.link("isbn:0-268-00182-0") == "https://openlibrary.org/isbn/0268001820"
    assert sources_resolve.link("url:https://example.org/x") == "https://example.org/x"


def test_malformed_identifier_fails_validation(tmp_path):
    root = _tree(tmp_path)
    path = root / "sources" / "sources.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data[0]["identifier"] = "doi:10.11/too-short-registrant"
    path.write_text(json.dumps(data), encoding="utf-8")
    assert "source 'src.fixture': doi" in _errors(root)


def test_verified_source_without_identifier_is_a_warning(tmp_path):
    root = _tree(tmp_path)
    path = root / "sources" / "sources.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    del data[0]["identifier"]
    path.write_text(json.dumps(data), encoding="utf-8")
    report = validate_root(root)
    assert "no identifier a reader can open" in "\n".join(str(w) for w in report.warnings)
    assert "no identifier" not in "\n".join(str(i) for i in report.issues)


def test_online_check_with_a_fake_network():
    answers = {
        "https://doi.org/api/handles/10.1103/ok": (200, b'{"responseCode": 1}'),
        "https://doi.org/api/handles/10.1103/gone": (404, b'{"responseCode": 100}'),
        "https://export.arxiv.org/api/query?id_list=2301.01234": (200, b"<id>http://arxiv.org/abs/2301.01234v1</id>"),
        "https://export.arxiv.org/api/query?id_list=2301.99999": (200, b"<feed></feed>"),
        "https://openlibrary.org/isbn/9780198519492.json": (404, b""),
        "https://example.org/x": (403, b""),
    }

    def fetch(url):
        return answers.get(url, (0, b""))

    assert sources_resolve.check_online("doi:10.1103/ok", fetch) == "ok"
    assert sources_resolve.check_online("doi:10.1103/gone", fetch) == "missing"
    assert sources_resolve.check_online("arxiv:2301.01234v2", fetch) == "unknown"  # versioned query not faked
    assert sources_resolve.check_online("arxiv:2301.01234", fetch) == "ok"
    assert sources_resolve.check_online("arxiv:2301.99999", fetch) == "missing"
    assert sources_resolve.check_online("isbn:9780198519492", fetch) == "unknown"
    assert sources_resolve.check_online("url:https://example.org/x", fetch) == "unknown"


def test_polite_fetch_retries_once_throttles_and_gives_up_on_a_dead_host():
    calls, slept = [], []
    clock = [0.0]

    def fetch(url):
        calls.append(url)
        return (0, b"") if "dead" in url else (200, b"ok")

    def sleep(s):
        slept.append(s)
        clock[0] += s

    polite = sources_resolve.Polite(fetch, delay=0.5, give_up=4, sleep=sleep, clock=lambda: clock[0])
    assert polite("https://live.example/a") == (200, b"ok")
    assert polite("https://live.example/b") == (200, b"ok")
    assert slept == [0.5]  # second request to the same host waits
    for i in range(5):
        assert polite(f"https://dead.example/{i}") == (0, b"")
    dead_calls = [u for u in calls if "dead" in u]
    assert len(dead_calls) == 4  # two tries each for two lookups, then the host is skipped
    assert polite("https://live.example/c") == (200, b"ok")  # other hosts unaffected


def test_polite_fetch_retries_a_transient_failure_once():
    answers = iter([(503, b""), (200, b"ok")])
    polite = sources_resolve.Polite(lambda url: next(answers), delay=0, sleep=lambda s: None)
    assert polite("https://x.example/") == (200, b"ok")


def _sources_tree(tmp_path: Path, idents: list[str]) -> Path:
    root = tmp_path / "s"
    (root / "sources").mkdir(parents=True)
    rows = [{"id": f"s{i}", "identifier": ident, "verified": True} for i, ident in enumerate(idents)]
    (root / "sources" / "sources.json").write_text(json.dumps(rows), encoding="utf-8")
    return root


def test_only_and_cache_limit_online_lookups(tmp_path):
    root = _sources_tree(tmp_path, ["doi:10.1103/old", "doi:10.1103/new", "doi:10.1103/cached"])
    asked = []

    def fetch(url):
        asked.append(url)
        return 200, b'{"responseCode": 1}'

    cache = {"doi:10.1103/cached": 1000.0}
    rows = sources_resolve.analyse(root, online=True, fetch=fetch, only={"doi:10.1103/new", "doi:10.1103/cached"},
                                   cache=cache, now=1000.0 + 86400)["sources"]
    status = {r["identifier"]: r.get("online") for r in rows}
    assert status == {"doi:10.1103/old": None, "doi:10.1103/new": "ok", "doi:10.1103/cached": "ok-cached"}
    assert asked == ["https://doi.org/api/handles/10.1103/new"]
    assert cache["doi:10.1103/new"] == 1000.0 + 86400


def test_changed_since_reads_identifiers_from_git(tmp_path):
    import subprocess

    root = _sources_tree(tmp_path, ["doi:10.1103/old"])
    git = ["git", "-C", str(root), "-c", "user.email=t@t", "-c", "user.name=t"]
    subprocess.run(git + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["commit", "-qm", "base"], check=True)
    assert sources_resolve.identifiers_at(root, "HEAD") == {"doi:10.1103/old"}
    assert sources_resolve.identifiers_at(root, "no-such-ref") is None


def test_repository_sources_are_well_formed():
    from verify.validate import repo_root

    rows = sources_resolve.analyse(repo_root())["sources"]
    assert rows and not [r for r in rows if r["problems"]]
