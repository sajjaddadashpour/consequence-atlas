"""Names of the theorems declared in lean/AtlasRules (a static read; Lean itself is not run).

A DERIVED or DERIVED-UNDER-ASSUMPTION atlas link may name the Lean theorems that check its
arithmetic and algebra (``lean:`` in schema/link.schema.json). ``python3 -m verify`` uses this
index to require that every named theorem is declared. The Lean workflow then runs Lean on each
named theorem (verify/tests/test_lean_rules.py) and requires that it rests only on Lean's three
standard axioms, so a named theorem that does not build, or that leans on `sorry`, fails CI.

Read with a plain scan: ``namespace X`` / ``end X`` lines set the prefix, and ``theorem name``
(optionally after ``private``/``protected``) at the start of a line declares ``Prefix.name``.
"""

from __future__ import annotations

import re
from pathlib import Path

_NS = re.compile(r"^namespace\s+([\w.]+)\s*$")
_END = re.compile(r"^end\s+([\w.]+)\s*$")
_THM = re.compile(r"^(?:(?:private|protected)\s+)?theorem\s+([\w.'₀-₉]+)")
_DEF = re.compile(r"^def\s+([\w.'₀-₉]+)")


def lean_dir(root: Path) -> Path:
    """root/lean when it has the rules, otherwise this repository's (fixture trees reuse it)."""
    local = Path(root) / "lean" / "AtlasRules"
    if local.is_dir():
        return local
    return Path(__file__).resolve().parents[1] / "lean" / "AtlasRules"


def declared_theorems(root: Path) -> set[str]:
    out: set[str] = set()
    for path in sorted(lean_dir(root).rglob("*.lean")):
        stack: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if m := _NS.match(line):
                stack.append(m.group(1))
            elif (m := _END.match(line)) and stack and stack[-1] == m.group(1):
                stack.pop()
            elif m := _THM.match(line):
                out.add(".".join([*stack, m.group(1)]))
    return out


def declared_statements(root: Path) -> set[str]:
    """Full names of the statements (``def``) declared under ``Atlas.Statements`` in lean/AtlasRules."""
    out: set[str] = set()
    for path in sorted(lean_dir(root).rglob("*.lean")):
        stack: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if m := _NS.match(line):
                stack.append(m.group(1))
            elif (m := _END.match(line)) and stack and stack[-1] == m.group(1):
                stack.pop()
            elif (m := _DEF.match(line)) and stack and stack[-1].startswith("Atlas.Statements"):
                out.add(".".join([*stack, m.group(1)]))
    return out
