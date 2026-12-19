"""The AI team registry (TEAMS.yaml) and the gardener confirmation mark.

A record may carry an optional ``confirmed:`` list (schema/confirmation.schema.json). Each entry
names a team from TEAMS.yaml. A record without the list is "not yet confirmed". Confirming never
reads or writes a record's ``label``; label raises stay with the owner.

To add a team, add an entry to TEAMS.yaml. Nothing here needs to change.
"""

from __future__ import annotations

from pathlib import Path

from ruamel.yaml import YAML

TEAMS_FILE = "TEAMS.yaml"


def teams_path(root: Path) -> Path:
    """TEAMS.yaml under root, or this repository's copy (fixture trees reuse it, like schema/)."""
    local = Path(root) / TEAMS_FILE
    if local.is_file():
        return local
    return Path(__file__).resolve().parents[1] / TEAMS_FILE


def load_teams(root: Path) -> dict[str, dict]:
    """Team id -> entry. Raises ValueError when the file is malformed."""
    path = teams_path(root)
    data = YAML(typ="safe").load(path.read_text(encoding="utf-8")) or {}
    teams = data.get("teams") if isinstance(data, dict) else None
    if not isinstance(teams, list):
        raise ValueError(f"{TEAMS_FILE}: expected a 'teams:' list")
    out: dict[str, dict] = {}
    for i, entry in enumerate(teams):
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), str) or not entry["id"].strip():
            raise ValueError(f"{TEAMS_FILE}: teams[{i}] needs an id")
        tid = entry["id"].strip()
        if tid in out:
            raise ValueError(f"{TEAMS_FILE}: team id {tid!r} is listed twice")
        out[tid] = {
            "id": tid,
            "name": str(entry.get("name") or tid),
            "seats": [str(s) for s in entry.get("seats") or []],
        }
    return out


def team_names(root: Path) -> dict[str, str]:
    try:
        return {tid: t["name"] for tid, t in load_teams(root).items()}
    except (OSError, ValueError):
        return {}


def latest(confirmed: object) -> dict | None:
    """The newest confirmation entry (by date; a later entry wins a tie), or None."""
    if not isinstance(confirmed, list):
        return None
    best = None
    for entry in confirmed:
        if not isinstance(entry, dict):
            continue
        if best is None or str(entry.get("date") or "") >= str(best.get("date") or ""):
            best = entry
    return best


def badge(confirmed: object, names: dict[str, str]) -> dict | None:
    """What the site shows: {'team', 'date', 'checked'} from the latest entry, or None (not checked yet).
    When that entry says how the record was checked, also 'how' and 'mark' (the words in MARKS).

    The site reads it as "Checked by <team> <date>: <checked>", so a check of sources alone never
    reads as a check of the whole claim."""
    entry = latest(confirmed)
    if entry is None:
        return None
    team = str(entry.get("team") or "")
    checked = [str(c) for c in entry.get("checked") or [] if isinstance(c, str)]
    out = {"team": names.get(team, team), "date": str(entry.get("date") or ""), "checked": checked}
    if entry.get("how") in MARKS:
        out["how"] = entry["how"]
        out["mark"] = MARKS[entry["how"]]
    return out


# The words a card shows for the kind of check (owner's choice, Dec 19 2026). A record with no
# confirmation shows NOT_CHECKED; a confirmation without ``how`` shows only "Checked by".
MARKS = {"proved": "Proved", "sourced": "Sourced", "modelled": "Modelled by us"}
NOT_CHECKED = "Not checked yet"
