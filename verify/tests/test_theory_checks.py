"""Check my theory: published records follow the rules, and the site lists them newest first.

The records here are test data made up for the checks, not real submissions.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import yaml

from verify import theory_checks as tc

REPO = Path(__file__).resolve().parents[2]

SUBMISSION = {
    "title": "Test theory: gravity waves outrun light",
    "name_to_show": "test-author",
    "submitted": "2026-12-17T01:00:00Z",
    "statement": "Test data. Gravitational waves travel a little faster than light.",
    "falsifier": "A neutron-star merger whose light and gravitational waves arrive together.",
    "areas": ["gravity"],
    "predictions": {"gravity.gw_speed_offset": 1.0e-10},
    "consent": {"publish_cc_by": True, "automated_check_understood": True},
}


def _record(**changes) -> dict:
    rec = tc.draft(copy.deepcopy(SUBMISSION), "tc.2026-12-17.test-gw-speed")
    rec["reviewers"] = [
        {"model": "Claude", "verdict": "ruled-out", "reasons": "Test reasons."},
        {"model": "Grok", "verdict": "ruled-out", "reasons": "Test reasons."},
    ]
    rec["verdict"] = tc.combine(rec)
    rec.update(changes)
    return rec


def test_published_records_are_valid():
    assert tc.check_all() == []


def test_bench_rules_out_a_broken_limit():
    rec = _record()
    assert rec["bench"]["result"] == "FAILS"
    assert "c.gw-speed" in rec["bench"]["fails"]
    assert rec["verdict"] == "ruled-out"
    assert tc.validate_record(rec) == []


def test_bench_outranks_votes():
    rec = _record()
    rec["reviewers"][0]["verdict"] = "worth-testing"
    rec["reviewers"][1]["verdict"] = "worth-testing"
    assert tc.combine(rec) == "ruled-out"


def test_votes_alone_cannot_rule_out():
    sub = copy.deepcopy(SUBMISSION)
    sub["predictions"] = {}
    rec = tc.draft(sub, "tc.2026-12-17.test-no-bench")
    assert rec["bench"]["result"] == "NOT-RUN"
    rec["reviewers"] = [{"model": "Claude", "verdict": "ruled-out", "reasons": "Test reasons."}]
    rec["verdict"] = tc.combine(rec)
    assert any("never to votes alone" in p for p in tc.validate_record(rec))
    rec["reviewers"][0]["measurements"] = [{"what": "Test measurement", "source": "arxiv:1710.05834"}]
    assert tc.validate_record(rec) == []


def test_disagreement_is_shown_as_such():
    sub = copy.deepcopy(SUBMISSION)
    sub["predictions"] = {}
    rec = tc.draft(sub, "tc.2026-12-17.test-split")
    rec["reviewers"] = [
        {"model": "Claude", "verdict": "worth-testing", "reasons": "Test reasons."},
        {"model": "Grok", "verdict": "not-testable-yet", "reasons": "Test reasons."},
    ]
    assert tc.combine(rec) == "reviewers-disagree"


def test_private_fields_and_missing_consent_are_refused():
    rec = _record(email="someone@example.com")
    assert any("unknown fields" in p for p in tc.validate_record(rec))
    rec = _record(consent={"publish_cc_by": False, "automated_check_understood": True})
    assert any("consent" in p for p in tc.validate_record(rec))
    rec = _record(name_to_show="")
    assert any("name_to_show" in p for p in tc.validate_record(rec))
    rec = _record(falsifier=" ")
    assert any("falsifier" in p for p in tc.validate_record(rec))


def test_site_lists_verdicts_newest_first(tmp_path: Path):
    verdicts = tmp_path / "theory-checks" / "verdicts"
    verdicts.mkdir(parents=True)
    older = _record(id="tc.2026-12-17.test-older", reviewed="2026-12-17T06:00:00Z")
    newer = _record(id="tc.2026-12-18.test-newer", reviewed="2026-12-18T00:00:00Z", submitted="2026-12-17T02:00:00Z")
    for rec in (older, newer):
        (verdicts / f"{rec['id']}.yaml").write_text(yaml.safe_dump(rec, sort_keys=False), encoding="utf-8")
    (tmp_path / "theory-checks" / "intake.yaml").write_text("open: true\nurl: http://not-https.example\n", encoding="utf-8")
    assert tc.check_all(verdicts) == []

    sys.path.insert(0, str(REPO / "site"))
    import build  # noqa: E402

    data = json.loads(build.checks_json(tmp_path))
    assert [r["id"] for r in data["verdicts"]] == ["tc.2026-12-18.test-newer", "tc.2026-12-17.test-older"]
    assert data["verdicts"][0]["name_to_show"] == "test-author"
    assert data["intake"] == {"open": False, "url": None}  # only an https address opens sending


def test_form_answers_become_submissions_without_the_email():
    row = {
        "Timestamp": "12/17/2026 01:30:00",
        "Title": "Test theory from the form",
        "Name to show": "@test_handle",
        "Your theory": "Test data.",
        "What observation would show it wrong?": "A test observation.",
        "Areas": "gravity, other",
        "Pieces from the atlas catalog (optional)": "i.gravity.gr",
        "Predictions (optional)": "gravity.gw_speed_offset: 0.0\ngravity.ppn_gamma: 1.0",
        "Which AI helped, if any (optional)": "",
        "Link to a longer write-up (optional)": "",
        "Email for follow-up (optional)": "someone@example.com",
        "Consent": "Publish it under CC BY 4.0 once it is reviewed, I understand this is an automated check by AI models, not peer review",
    }
    sub, has_email = tc.from_form_row(row)
    assert has_email
    assert "someone@example.com" not in json.dumps(sub)
    assert sub["submitted"] == "2026-12-17T01:30:00Z"
    assert sub["areas"] == ["gravity", "other"]
    assert sub["predictions"] == {"gravity.gw_speed_offset": 0.0, "gravity.ppn_gamma": 1.0}
    assert sub["consent"] == {"publish_cc_by": True, "automated_check_understood": True}
    rec = tc.draft(sub, "tc.2026-12-17.test-form")
    assert rec["bench"]["result"] in ("SURVIVES-SO-FAR", "PASSES-ALL-HARD")


def test_form_script_matches_the_reader():
    script = (REPO / "theory-checks" / "google-form.gs").read_text(encoding="utf-8")
    for title in list(tc.QUESTIONS.values()) + [tc.EMAIL_QUESTION]:
        assert f"'{title}'" in script, title
