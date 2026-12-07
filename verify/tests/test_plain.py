"""Plain-English layer: schema, wording checks, link_type, site display, index."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

REPO = Path(__file__).resolve().parents[2]
SITE = REPO / "site"
if str(SITE) not in sys.path:
    sys.path.insert(0, str(SITE))

from verify.plain import check_block, link_type_warnings  # noqa: E402
from plain_display import display_name, status_sentences  # noqa: E402

GOOD = {
    "summary": "A short plain line that says what the card is about.",
    "says": "This card says something plain, in everyday words.",
    "evidence": "The evidence is a published review and a short calculation.",
    "result": "The result is stated here, with the figure 1234 from the record.",
    "would_change_mind": "A different measurement would change our mind.",
    "why_matters": "It matters because other cards lean on it.",
}


def _validator() -> Draft202012Validator:
    schemas = {p.name: json.loads(p.read_text()) for p in (REPO / "schema").glob("*.json")}
    registry = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in schemas.values() if "$id" in s])
    return Draft202012Validator(schemas["plain.schema.json"], registry=registry)


def test_good_block_passes_schema():
    assert not list(_validator().iter_errors(GOOD))


@pytest.mark.parametrize("mutate", [
    lambda b: b.pop("result"),
    lambda b: b.update(summary="short"),
    lambda b: b.update(summary="two\nlines in the summary are not allowed here"),
    lambda b: b.update(says="x" * 700),
    lambda b: b.update(extra="not allowed"),
])
def test_bad_blocks_fail_schema(mutate):
    block = copy.deepcopy(GOOD)
    mutate(block)
    assert list(_validator().iter_errors(block))


def _record(label="CONJECTURE", **plain):
    block = {**GOOD, **plain}
    return {"id": "x.t", "label": label, "connection": "the figure 1234 appears here", "plain": block}


def test_clean_block_has_no_warnings():
    assert check_block(_record()) == []


def test_strong_words_warn_on_weak_labels_but_not_when_negated():
    warnings = check_block(_record(says="This proves the claim."))
    assert any("proves" in w for w in warnings)
    assert check_block(_record(says="This does not prove the claim; it is only a guess.")) == []
    assert check_block(_record(label="ESTABLISHED", says="Published work confirmed this.")) == []


def test_invented_numbers_warn_but_roundings_and_small_ints_do_not():
    assert any("9999" in w for w in check_block(_record(result="The figure was 9999.")))
    rec = _record(result="The figure is 1.18 and about 5.")
    rec["z"] = -1.1766968
    assert check_block(rec) == []


def test_other_label_name_warns():
    assert any("ESTABLISHED" in w for w in check_block(_record(says="This is ESTABLISHED already.")))


def test_link_type_consistency():
    assert link_type_warnings({"claim": "pattern", "support": "mathematics"}) == []
    assert link_type_warnings({"link_type": "entails", "claim": "pattern", "support": "mathematics", "label": "ESTABLISHED"}) == []
    assert link_type_warnings({"link_type": "causes", "claim": "cause", "support": "mechanism", "label": "CONJECTURE"}) == []
    assert link_type_warnings({"link_type": "causes", "claim": "pattern", "support": "mechanism"})
    assert link_type_warnings({"link_type": "constrains", "claim": "pattern", "support": "mathematics", "label": "ESTABLISHED"}) == []
    assert link_type_warnings({"link_type": "constrains", "claim": "cause", "support": "mechanism", "label": "ESTABLISHED"}) == []
    assert link_type_warnings({"link_type": "entails", "claim": "cause", "support": "mechanism"})
    assert link_type_warnings({"link_type": "analogy-only", "claim": "pattern", "support": "mechanism", "label": "CONJECTURE"})
    assert link_type_warnings({"link_type": "co-occurs", "claim": "pattern", "support": "mechanism", "label": "MAINSTREAM-HYPOTHESIS"}) == []
    warnings = link_type_warnings({"link_type": "co-occurs", "claim": "cause", "support": "mechanism", "label": "CONJECTURE"})
    assert any("co-occurs" in w and "claim=cause" in w for w in warnings)


def test_crosslink_schema_accepts_six_link_types_only():
    schema = json.loads((REPO / "schema" / "crosslink.schema.json").read_text())
    assert schema["properties"]["link_type"]["enum"] == ["causes", "constrains", "entails", "same-mathematics", "analogy-only", "co-occurs"]
    assert "claim=cause" not in schema["properties"]["link_type"]["description"].split("constrains:")[1].split("entails:")[0]
    assert "produces or constrains" not in schema["properties"]["claim"]["description"]


def test_status_sentences_follow_the_label_and_never_overstate():
    x = {"type": "crosslink", "label": "CONJECTURE", "claim": "pattern", "a_field": "physics", "b_field": "biology", "status": "killed"}
    text = " ".join(status_sentences(x))
    assert "guess we have not confirmed" in text and "did not hold up" in text
    x["link_type"] = "entails"
    assert "follows mathematically from" in " ".join(status_sentences(x))
    x["link_type"] = "co-occurs"
    assert "happen together in the record; no mechanism shown" in " ".join(status_sentences(x))
    x["link_type"] = "constrains"
    constrains_text = " ".join(status_sentences(x))
    assert "limits what is possible" in constrains_text
    assert "produces" not in constrains_text
    card = {"type": "card", "label": "REPRODUCED", "legacy": True}
    assert "legacy record" in " ".join(status_sentences(card))
    assert "toy simulation" in status_sentences({"type": "card", "label": "CONJECTURE"})[0]


def test_display_name_from_slug():
    assert display_name({"type": "card", "id": "c.v3o.071.gauge-fitness.sf-temp"}) == "Gauge fitness, with only \u201ctemp\u201d changed"
    assert display_name({"type": "card", "id": "c.v3o.071.gauge-fitness"}) == "Gauge fitness"


def test_site_index_carries_plain_and_sentences(tmp_path: Path):
    out = tmp_path / "site"
    subprocess.check_call([sys.executable, "site/build.py", "--out", str(out), "--cname", "toeatlas.si"], cwd=REPO)
    index = json.loads((out / "data" / "index.json").read_text())
    x = next(c for c in index["crosslinks"] if c["id"] == "x.chemistry.hoyle-state-fine-tuning-reading")
    assert x["plain"]["summary"] == x["summary"]
    assert any("guess we have not confirmed" in s for s in x["status_sentences"])
    assert index["counts"]["plain"]["crosslinks"]["with_plain"] >= 1
    assert all("status_sentences" in r for r in index["cards"] + index["links"] + index["crosslinks"])
    assert 'id="plain"' in (out / "registry.html").read_text()


def test_repository_plain_blocks_have_no_wording_warnings():
    from verify.validate import repo_root, validate_root

    report = validate_root(repo_root())
    assert not report.issues
    assert not [w for w in report.warnings if "plain block of" in w.message]


def test_crosslink_and_attempt_schemas_list_the_same_fields_including_mathematics():
    xl = json.loads((REPO / "schema" / "crosslink.schema.json").read_text())["$defs"]["field"]["enum"]
    at = json.loads((REPO / "schema" / "attempt.schema.json").read_text())["properties"]["field"]["enum"]
    assert "mathematics" in xl
    assert xl == at
