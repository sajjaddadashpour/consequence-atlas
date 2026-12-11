"""Citation resolver: turn each source identifier into a link, and check it.

    python3 -m verify.sources_resolve             # offline: every identifier well formed (exit 1 if not)
    python3 -m verify.sources_resolve --json      # the same, with the resolved link for each source
    python3 -m verify.sources_resolve --online    # also ask doi.org / arXiv / Open Library / the URL
                                                  # whether each one resolves (report only, exit 0)
    python3 -m verify.sources_resolve --online --strict   # exit 1 if any identifier is missing

Offline rules (also enforced by ``python3 -m verify`` on every source record, so CI fails on them):

- ``doi:`` 10.<registrant>/<suffix>, the registrant 4 to 9 digits, no spaces; no ``https://doi.org/``
  prefix inside the value.
- ``arxiv:`` a new-style id (``2301.01234``, optional ``v2``) or an old-style id
  (``hep-th/9711200``, ``gr-qc/9702052``); no ``arXiv:`` or URL inside the value.
- ``isbn:`` 10 or 13 digits (hyphens allowed) whose check digit is right.
- ``url:`` an absolute http(s) URL without spaces.

Online mode never runs in the Validate workflow: a publisher being down must not block a PR. It
runs on a schedule (``.github/workflows/sources-online.yml``) and by hand, and only reports. A
``missing`` result (the registry answered that the id does not exist) is worth a look; an
``unknown`` result (blocked, timed out, not in Open Library) says nothing either way.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
ARXIV_NEW_RE = re.compile(r"^\d{4}\.\d{4,5}(v\d+)?$")
ARXIV_OLD_RE = re.compile(r"^[a-z][a-z-]*(\.[A-Z]{2})?/\d{7}(v\d+)?$")
URL_RE = re.compile(r"^https?://[^\s/]+\.[^\s/]+(/\S*)?$")
SCHEMES = ("doi", "arxiv", "isbn", "url")


def split(identifier: str) -> tuple[str, str]:
    scheme, _, value = identifier.partition(":")
    return scheme.lower(), value


def isbn_ok(value: str) -> bool:
    digits = value.replace("-", "").replace(" ", "")
    if len(digits) == 10 and digits[:9].isdigit() and (digits[9].isdigit() or digits[9] in "Xx"):
        total = sum((10 - i) * (10 if c in "Xx" else int(c)) for i, c in enumerate(digits))
        return total % 11 == 0
    if len(digits) == 13 and digits.isdigit():
        total = sum((1 if i % 2 == 0 else 3) * int(c) for i, c in enumerate(digits))
        return total % 10 == 0
    return False


def problems(identifier: str) -> list[str]:
    """What is wrong with one identifier's form. Empty list: well formed."""
    scheme, value = split(identifier)
    if scheme not in SCHEMES:
        return [f"unknown identifier scheme {scheme!r}"]
    if value != value.strip() or not value:
        return [f"{scheme} identifier has no value or has outer spaces"]
    if scheme == "doi":
        if value.lower().startswith(("http", "doi.org", "dx.doi.org")):
            return ["doi value must be the bare DOI (10.xxxx/...), not a URL"]
        if not DOI_RE.match(value):
            return [f"doi {value!r} is not of the form 10.<4-9 digits>/<suffix>"]
    elif scheme == "arxiv":
        if not (ARXIV_NEW_RE.match(value) or ARXIV_OLD_RE.match(value)):
            return [f"arxiv id {value!r} is neither new-style (2301.01234) nor old-style (hep-th/9711200)"]
    elif scheme == "isbn":
        if not isbn_ok(value):
            return [f"isbn {value!r} is not 10 or 13 digits with a valid check digit"]
    elif scheme == "url":
        if not URL_RE.match(value):
            return [f"url {value!r} is not an absolute http(s) URL without spaces"]
    return []


def link(identifier: str) -> str:
    """The page a reader opens for this identifier."""
    scheme, value = split(identifier)
    if scheme == "doi":
        return "https://doi.org/" + urllib.parse.quote(value, safe="/:;()._-<>")
    if scheme == "arxiv":
        return "https://arxiv.org/abs/" + value
    if scheme == "isbn":
        return "https://openlibrary.org/isbn/" + value.replace("-", "").replace(" ", "")
    return value


# --- online -------------------------------------------------------------------------------------

Fetch = Callable[[str], tuple[int, bytes]]


def _fetch(url: str, timeout: float = 20.0) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": "consequence-atlas-source-check/0 (+https://toeatlas.si)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (fixed schemes only)
            return resp.status, resp.read(200_000)
    except urllib.error.HTTPError as exc:
        return exc.code, b""
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, b""


def check_online(identifier: str, fetch: Fetch = _fetch) -> str:
    """ok, missing (the registry says it does not exist) or unknown (could not tell)."""
    scheme, value = split(identifier)
    if scheme == "doi":
        status, body = fetch("https://doi.org/api/handles/" + urllib.parse.quote(value, safe="/"))
        if status == 200:
            try:
                return "ok" if json.loads(body or b"{}").get("responseCode") == 1 else "missing"
            except ValueError:
                return "unknown"
        return "missing" if status == 404 else "unknown"
    if scheme == "arxiv":
        status, body = fetch("https://export.arxiv.org/api/query?id_list=" + urllib.parse.quote(value, safe="/"))
        if status != 200:
            return "unknown"
        base = re.sub(r"v\d+$", "", value)
        return "ok" if f"arxiv.org/abs/{base}".encode() in body else "missing"
    if scheme == "isbn":
        status, _ = fetch(link(identifier) + ".json")
        return "ok" if status == 200 else "unknown"  # Open Library does not hold every book
    status, _ = fetch(value)
    if 200 <= status < 400:
        return "ok"
    return "missing" if status in (404, 410) else "unknown"


# --- report -------------------------------------------------------------------------------------


def load_sources(root: Path) -> list[dict]:
    out: list[dict] = []
    for path in sorted((root / "sources").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                out.append(item)
    return out


def analyse(root: Path, online: bool = False, fetch: Fetch = _fetch) -> dict:
    rows, by_identifier = [], {}
    for src in load_sources(root):
        ident = src.get("identifier")
        row = {"id": src["id"], "identifier": ident, "verified": src.get("verified"),
               "kind": src.get("kind", "bibliographic")}
        if isinstance(ident, str):
            row["problems"] = problems(ident)
            if not row["problems"]:
                row["link"] = link(ident)
                by_identifier.setdefault(ident.lower(), []).append(src["id"])
                if online:
                    row["online"] = check_online(ident, fetch)
        else:
            row["problems"] = []
            row["no_identifier"] = True
        rows.append(row)
    shared = {k: v for k, v in sorted(by_identifier.items()) if len(v) > 1}
    return {"sources": rows, "shared_identifiers": shared}


def main(argv: list[str] | None = None) -> int:
    from verify.validate import repo_root

    ap = argparse.ArgumentParser(description="Resolve and check source identifiers.")
    ap.add_argument("--root", type=Path, default=None)
    ap.add_argument("--online", action="store_true", help="ask each registry whether the identifier exists")
    ap.add_argument("--strict", action="store_true", help="with --online: exit 1 on any 'missing'")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    result = analyse((args.root or repo_root()).resolve(), online=args.online)
    rows = result["sources"]
    bad = [r for r in rows if r["problems"]]
    missing = [r for r in rows if r.get("online") == "missing"]
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        counts: dict[str, int] = {}
        for r in rows:
            key = split(r["identifier"])[0] if r["identifier"] else "none"
            counts[key] = counts.get(key, 0) + 1
        print(f"sources: {len(rows)} (" + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + ")")
        print(f"malformed identifiers: {len(bad)}")
        for r in bad:
            print(f"  {r['id']}: {'; '.join(r['problems'])}")
        unlinked = [r for r in rows if r.get("no_identifier") and r["kind"] != "placeholder"]
        print(f"verified or non-placeholder sources without identifier: {len(unlinked)}")
        for r in unlinked:
            print(f"  {r['id']} (verified={r['verified']}, kind={r['kind']})")
        print(f"identifiers shared by several records: {len(result['shared_identifiers'])}")
        for ident, ids in result["shared_identifiers"].items():
            print(f"  {ident}: {', '.join(ids)}")
        if args.online:
            tally: dict[str, int] = {}
            for r in rows:
                if "online" in r:
                    tally[r["online"]] = tally.get(r["online"], 0) + 1
            print("online: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
            for r in missing:
                print(f"  missing: {r['id']} {r['identifier']} -> {r['link']}")
    if bad:
        return 1
    return 1 if (args.online and args.strict and missing) else 0


if __name__ == "__main__":
    sys.exit(main())
