"""The confirmed mark: TEAMS.yaml registry, the optional confirmed list, and the gardener queue."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from verify import teams
from verify.validate import validate_root

REPO = Path(__file__).resolve().parents[2]
RIVAL_SET = Path(__file__).parent / "fixtures" / "good" / "rival-set"
sys.path.insert(0, str(REPO / "tools"))

import garden_queue  # noqa: E402

CONFIRMED = (
    "confirmed:\n"
    "- team: {team}\n"
    "  by: gardening\n"
    "  date: {date}\n"
    "  checked: [sources, links]\n"
)

ATTEMPT = """id: a.prog.lonely
kind: program
title: Lonely program
statement: A program with no sources and no ties.
field: physics
origin:
  type: outside-program
label: CONJECTURE
status: active
verdict: OPEN
changes_if: Something observable.
"""


def _tree(tmp_path: Path) -> Path:
    root = tmp_path / "t"
    shutil.copytree(RIVAL_SET, root)
    return root


def _add(root: Path, name: str, text: str) -> Path:
    path = root / "atlas" / "crosslinks" / name
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")
    return path


def _errors(root: Path) -> str:
    return "\n".join(str(i) for i in validate_root(root).issues)


def test_repository_teams_file_loads():
    known = teams.load_teams(REPO)
    assert {"claude", "grok"} <= set(known)
    assert known["claude"]["name"] == "Claude"


def test_no_confirmed_list_is_valid(tmp_path):
    assert _errors(_tree(tmp_path)) == ""


def test_known_team_is_valid_and_label_is_untouched(tmp_path):
    root = _tree(tmp_path)
    path = _add(root, "physics__chemistry__li-a.yaml", CONFIRMED.format(team="claude", date="'2026-12-16'"))
    before = path.read_text(encoding="utf-8")
    assert _errors(root) == ""
    assert path.read_text(encoding="utf-8") == before
    assert "label: MAINSTREAM-HYPOTHESIS" in before


def test_unknown_team_is_an_error_naming_the_registry(tmp_path):
    root = _tree(tmp_path)
    _add(root, "physics__chemistry__li-a.yaml", CONFIRMED.format(team="openai", date="'2026-12-16'"))
    errors = _errors(root)
    assert "confirmed[0].team 'openai' is not a team id in TEAMS.yaml" in errors
    assert "physics__chemistry__li-a.yaml" in errors


def test_adding_a_team_entry_is_all_it_takes(tmp_path):
    root = _tree(tmp_path)
    _add(root, "physics__chemistry__li-a.yaml", CONFIRMED.format(team="openai", date="'2026-12-16'"))
    text = (REPO / "TEAMS.yaml").read_text(encoding="utf-8")
    (root / "TEAMS.yaml").write_text(text + "- id: openai\n  name: OpenAI\n  seats: [gardening]\n", encoding="utf-8")
    assert _errors(root) == ""
    assert teams.team_names(root)["openai"] == "OpenAI"


def test_entry_shape_is_checked(tmp_path):
    root = _tree(tmp_path)
    _add(root, "physics__chemistry__li-a.yaml", CONFIRMED.format(team="claude", date="2026-12-16").replace("[sources, links]", "[]"))
    errors = _errors(root)
    assert "quoted" in errors
    assert "checked" in errors


def test_badge_uses_the_latest_entry_and_display_name():
    names = {"claude": "Claude", "grok": "Grok"}
    entries = [
        {"team": "grok", "by": "physicist", "date": "2026-12-20", "checked": ["numbers"]},
        {"team": "claude", "by": "gardening", "date": "2026-12-10", "checked": ["sources"]},
    ]
    assert teams.badge(entries, names) == {"team": "Grok", "date": "2026-12-20", "checked": ["numbers"]}
    assert teams.badge(None, names) is None
    assert teams.badge([], names) is None


def test_garden_queue_flags_and_order(tmp_path, capsys):
    root = _tree(tmp_path)
    _add(root, "physics__chemistry__li-a.yaml", CONFIRMED.format(team="claude", date="'2026-12-16'"))
    folder = root / "atlas" / "attempts" / "programs"
    folder.mkdir(parents=True)
    (folder / "lonely.yaml").write_text(ATTEMPT, encoding="utf-8")
    assert _errors(root) == ""

    rows = garden_queue.collect(root)
    by_id = {r["id"]: r for r in rows}
    assert by_id["a.prog.lonely"]["uncited"] and by_id["a.prog.lonely"]["unlinked"]
    assert by_id["x.li-a"]["confirmed"] and not by_id["x.li-a"]["uncited"] and not by_id["x.li-a"]["unlinked"]

    todo = garden_queue.queue(rows)
    assert todo[0]["id"] == "a.prog.lonely"
    assert "x.li-a" not in {r["id"] for r in todo}

    counts = garden_queue.counts(rows)
    assert counts["records"] == len(rows)
    assert counts["confirmed"] == 1
    assert counts["unconfirmed"] == len(rows) - 1
    assert counts["uncited"] == 1 and counts["unlinked"] == 1

    assert garden_queue.main(["--root", str(root), "--json", "--limit", "1"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert [r["id"] for r in data["queue"]] == ["a.prog.lonely"]
    assert data["counts"]["unconfirmed"] == len(rows) - 1

    assert garden_queue.main(["--root", str(root)]) == 0
    out = capsys.readouterr().out
    assert out.startswith("# Gardener queue")
    assert f"- Not yet confirmed: {len(rows) - 1}" in out
    assert "`a.prog.lonely` (attempt): uncited, unlinked, not confirmed." in out


def test_garden_queue_runs_on_the_repository():
    rows = garden_queue.collect(REPO)
    assert rows
    assert {r["kind"] for r in rows} == {"link", "crosslink", "attempt", "question", "card"}


def test_a_check_dated_in_the_future_is_an_error(tmp_path):
    root = _tree(tmp_path)
    _add(root, "physics__chemistry__li-a.yaml", CONFIRMED.format(team="claude", date="'2099-01-01'"))
    assert "confirmed[0].date '2099-01-01' is in the future" in _errors(root)
