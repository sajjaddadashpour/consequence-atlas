"""Every stored label has one confidence mark, and the marks keep the honesty rules."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "site"))

import build  # noqa: E402


def _schema_labels() -> set[str]:
    data = json.loads((REPO / "schema" / "label.schema.json").read_text(encoding="utf-8"))
    labels: set[str] = set()
    for name in ("cardLabel", "atlasLabel", "crossLabel"):
        labels.update(data["$defs"][name]["enum"])
    return labels


def test_every_schema_label_has_a_mark():
    assert _schema_labels() <= set(build.MARKS)


def test_guesses_are_never_solid_and_red_is_only_failure():
    styles = {label: style for label, (_, style) in build.MARKS.items()}
    assert styles["CONJECTURE"] == "dashed"
    assert styles["ANALOGY-ONLY"] == "dotted"
    assert styles["CONTESTED"] == "double"
    red = {label for label, style in styles.items() if style.startswith("fail")}
    assert red == {"FAILED", "DEAD-END"}


def test_mark_html_keeps_the_stored_label_code():
    html = build.mark_html("ESTABLISHED", 40)
    assert "Strongly supported" in html
    assert '<span class="mark-code">ESTABLISHED</span>' in html
    assert '<span class="pill-n">40</span>' in html


def test_built_pages_load_marks(tmp_path: Path):
    out = tmp_path / "site"
    subprocess.check_call([sys.executable, "site/build.py", "--out", str(out)], cwd=REPO)
    marks = (out / "marks.js").read_text(encoding="utf-8")
    for label in _schema_labels():
        assert json.dumps(label) in marks
    for page in ("registry.html", "lab.html", "graph.html", "fullmap.html"):
        html = (out / page).read_text(encoding="utf-8")
        assert "marks.js" in html
        assert "fonts.googleapis.com" not in html
