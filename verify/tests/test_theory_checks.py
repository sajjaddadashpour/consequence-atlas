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
    (tmp_path / "theory-checks" / "intake.yaml").write_text("open: true\nendpoint: http://not-https.example\n", encoding="utf-8")
    assert tc.check_all(verdicts) == []

    sys.path.insert(0, str(REPO / "site"))
    import build  # noqa: E402

    data = json.loads(build.checks_json(tmp_path))
    assert [r["id"] for r in data["verdicts"]] == ["tc.2026-12-18.test-newer", "tc.2026-12-17.test-older"]
    assert data["verdicts"][0]["name_to_show"] == "test-author"
    assert data["intake"] == {"open": False, "endpoint": None}  # only an https address opens sending


def test_intake_theories_become_submissions_without_the_email():
    item = {
        "receipt": "r-0123456789",
        "received_at": "2026-12-17T01:30:00Z",
        "status": "new",
        "email": "someone@example.com",
        "submission": {
            "title": "Test theory from the intake", "name_to_show": "@test_handle",
            "statement": "Test data.", "falsifier": "A test observation.",
            "areas": ["gravity", "other"], "pieces": ["i.gravity.gr"],
            "predictions": {"gravity.gw_speed_offset": 0.0, "gravity.ppn_gamma": 1.0},
            "ai_helped": None, "link": None,
            "consent": {"publish_cc_by": True, "automated_check_understood": True},
        },
    }
    sub, has_email = tc.from_intake(item)
    assert has_email
    assert "someone@example.com" not in json.dumps(sub)
    assert "someone@example.com" not in tc._dump(sub)
    assert sub["submitted"] == "2026-12-17T01:30:00Z"
    assert sub["areas"] == ["gravity", "other"]
    assert sub["consent"] == {"publish_cc_by": True, "automated_check_understood": True}
    rec = tc.draft(sub, "tc.2026-12-17.test-intake")
    assert rec["bench"]["result"] in ("SURVIVES-SO-FAR", "PASSES-ALL-HARD")


def test_inbox_files_carry_no_email_and_drop_reviewed_theories(tmp_path: Path):
    def item(receipt, title, follow_up):
        return {"receipt": receipt, "received_at": "2026-12-18T01:00:00Z", "status": "new", "follow_up": follow_up,
                "submission": {"title": title, "name_to_show": "@t", "statement": "Test data.",
                               "falsifier": "A test observation.", "areas": ["other"],
                               "consent": {"publish_cc_by": True, "automated_check_understood": True}}}
    out = tmp_path / "theories"
    lines = tc.write_inbox([item("r-0000000001", "First", True), item("r-0000000002", "Second", False),
                            item("not-a-receipt", "Bad", False)], out, done=set())
    assert len(lines) == 2
    first = yaml.safe_load((out / "submission-r-0000000001.yaml").read_text())
    assert first["receipt"] == "r-0000000001" and first["follow_up"] is True and "email" not in first
    tc.write_inbox([item("r-0000000001", "First", True), item("r-0000000002", "Second", False)], out,
                   done={"r-0000000001"})
    assert sorted(p.name for p in out.iterdir()) == ["submission-r-0000000002.yaml"]
    rec = tc.draft(first, "tc.2026-12-18.first")
    assert rec["receipt"] == "r-0000000001" and "follow_up" not in rec


def test_dropped_list_takes_receipt_and_reason_only(tmp_path: Path):
    good = tmp_path / "ok.yaml"
    good.write_text("dropped:\n  - {receipt: r-00000000aa, reason: spam}\n")
    assert tc.check_dropped(good) == []
    bad = tmp_path / "bad.yaml"
    bad.write_text("dropped:\n  - {receipt: r-00000000aa, reason: boring, email: a@b.co}\n")
    assert tc.check_dropped(bad)
    assert tc.check_dropped() == []


def test_pull_refuses_a_folder_inside_the_repository():
    assert tc.main(["pull", "--out", str(REPO / "tmp-private")]) == 1
    assert not (REPO / "tmp-private").exists()
