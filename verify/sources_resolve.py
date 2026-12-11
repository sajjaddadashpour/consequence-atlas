"""Citation resolver: turn each source identifier into a link, and check it.

    python3 -m verify.sources_resolve             # offline: every identifier well formed (exit 1 if not)
    python3 -m verify.sources_resolve --json      # the same, with the resolved link for each source
    python3 -m verify.sources_resolve --online    # also ask doi.org / arXiv / Open Library / the URL
                                                  # whether each one resolves (report only, exit 0)
    python3 -m verify.sources_resolve --online --strict   # exit 1 if any identifier is missing
    python3 -m verify.sources_resolve --online --strict --changed-since origin/main
                                                  # only identifiers added or changed since that ref

Offline rules (also enforced by ``python3 -m verify`` on every source record, so CI fails on them):

- ``doi:`` 10.<registrant>/<suffix>, the registrant 4 to 9 digits, no spaces; no ``https://doi.org/``
  prefix inside the value; no trailing ``.`` ``,`` ``;`` and no unbalanced trailing ``)`` (copy-paste
  artifacts).
- ``arxiv:`` a new-style id (``2301.01234``, optional ``v2``; month 01-12, from 0704 on, version 1 or
  more) or an old-style id (``hep-th/9711200``, ``gr-qc/9702052``; month 01-12); no ``arXiv:`` or URL
  inside the value.
- ``isbn:`` 10 or 13 digits (hyphens allowed) whose check digit is right.
- ``url:`` an absolute http(s) URL without spaces.

What CI catches, exactly:

- Every pull request and push (Validate): a malformed identifier fails (offline rules above).
- Every pull request (Validate, job "Sources changed in this PR"): each identifier added or changed in
  the PR is looked up online, and the job fails only on a definite ``missing`` (doi.org 404 or no
  handle, arXiv returns no entry, a URL answers 404/410). ``unknown`` (timeout, blocked, rate limit,
  a book Open Library does not hold) never fails. Each lookup is retried once.
- Weekly (Sources online): every identifier is looked up with ``--strict``; a ``missing`` fails the
  job and opens an issue. Results that were ``ok`` in the last 28 days are taken from a cache, hosts
  are throttled, and a host that stops answering is skipped for the rest of the run, so the run stays
  well inside its time limit.

A DOI that is well formed but registered nowhere is therefore caught when it is added (in that PR) and,
for identifiers already in the atlas, by the weekly run, not by the offline check.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
_MONTH = r"(0[1-9]|1[0-2])"
ARXIV_NEW_RE = re.compile(r"^(\d{2})" + _MONTH + r"\.\d{4,5}(v[1-9]\d*)?$")
ARXIV_OLD_RE = re.compile(r"^[a-z][a-z-]*(\.[A-Z]{2})?/\d{2}" + _MONTH + r"\d{3}(v[1-9]\d*)?$")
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
        if value[-1] in ".,;" or (value.endswith(")") and value.count(")") > value.count("(")):
            return [f"doi {value!r} ends in {value[-1]!r}, which looks like copied punctuation"]
    elif scheme == "arxiv":
        new = ARXIV_NEW_RE.match(value)
        if new and int(new.group(1) + new.group(2)) < 704:
            new = None  # new-style ids start in April 2007 (0704)
        if not (new or ARXIV_OLD_RE.match(value)):
            return [f"arxiv id {value!r} is neither new-style (2301.01234, month 01-12, from 0704, version >= 1) "
                    "nor old-style (hep-th/9711200)"]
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


def _fetch(url: str, timeout: float = 10.0) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": "consequence-atlas-source-check/0 (+https://toeatlas.si)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (fixed schemes only)
            return resp.status, resp.read(200_000)
    except urllib.error.HTTPError as exc:
        return exc.code, b""
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, b""


RETRY_STATUS = frozenset({0, 429, 500, 502, 503, 504})


class Polite:
    """Wrap a fetch: at most one request per host every ``delay`` seconds, one retry on a transient
    failure, and after ``give_up`` transient failures in a row from one host, stop asking that host
    for the rest of the run (its lookups come back unknown). Bounds the worst case of a full run."""

    def __init__(self, fetch: Fetch = _fetch, delay: float = 0.5, give_up: int = 5,
                 sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic):
        self.fetch, self.delay, self.give_up, self.sleep, self.clock = fetch, delay, give_up, sleep, clock
        self.last: dict[str, float] = {}
        self.fails: dict[str, int] = {}

    def __call__(self, url: str) -> tuple[int, bytes]:
        host = urllib.parse.urlsplit(url).netloc.lower()
        status, body = 0, b""
        for _ in range(2):
            if self.fails.get(host, 0) >= self.give_up:
                return 0, b""
            wait = self.last.get(host, -1e9) + self.delay - self.clock()
            if wait > 0:
                self.sleep(wait)
            self.last[host] = self.clock()
            status, body = self.fetch(url)
            if status not in RETRY_STATUS:
                self.fails[host] = 0
                return status, body
            self.fails[host] = self.fails.get(host, 0) + 1
        return status, body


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


def identifiers_at(root: Path, ref: str) -> set[str] | None:
    """Every identifier in sources/*.json at git ref ``ref`` (lower-cased), or None if git cannot say."""
    try:
        names = subprocess.run(["git", "-C", str(root), "ls-tree", "--name-only", ref, "sources/"],
                               capture_output=True, text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        return None
    out: set[str] = set()
    for name in names:
        if not name.endswith(".json"):
            continue
        try:
            text = subprocess.run(["git", "-C", str(root), "show", f"{ref}:{name}"],
                                  capture_output=True, text=True, check=True).stdout
            data = json.loads(text)
        except (OSError, subprocess.CalledProcessError, ValueError):
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and isinstance(item.get("identifier"), str):
                out.add(item["identifier"].lower())
    return out


CACHE_DAYS = 28


def load_cache(path: Path | None) -> dict[str, float]:
    if path is None or not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return {}
    return {k: float(v) for k, v in data.items() if isinstance(k, str) and isinstance(v, (int, float))}


def analyse(root: Path, online: bool = False, fetch: Fetch = _fetch, only: set[str] | None = None,
            cache: dict[str, float] | None = None, now: float | None = None) -> dict:
    """``only``: look up online only these identifiers (lower-cased); ``cache``: identifier -> time it
    was last ok; entries younger than CACHE_DAYS are not looked up again (reported as ok-cached) and
    every ok result is written back into the dict."""
    now = time.time() if now is None else now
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
                key = ident.lower()
                if online and (only is None or key in only):
                    if cache is not None and now - cache.get(key, -1e18) < CACHE_DAYS * 86400:
                        row["online"] = "ok-cached"
                    else:
                        row["online"] = check_online(ident, fetch)
                        if cache is not None and row["online"] == "ok":
                            cache[key] = now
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
    ap.add_argument("--changed-since", metavar="GIT_REF",
                    help="with --online: look up only identifiers that are not in sources/ at this ref")
    ap.add_argument("--cache", type=Path, help=f"with --online: JSON cache of ok results (skip if ok < {CACHE_DAYS} days)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    root = (args.root or repo_root()).resolve()
    only = None
    if args.changed_since:
        before = identifiers_at(root, args.changed_since)
        if before is None:
            print(f"cannot read sources/ at {args.changed_since!r}; looking up every identifier", file=sys.stderr)
        else:
            only = {s["identifier"].lower() for s in load_sources(root)
                    if isinstance(s.get("identifier"), str)} - before
            print(f"identifiers added or changed since {args.changed_since}: {len(only)}")
    cache = load_cache(args.cache) if args.cache else None
    result = analyse(root, online=args.online, fetch=Polite(), only=only, cache=cache)
    if args.cache and cache is not None:
        args.cache.parent.mkdir(parents=True, exist_ok=True)
        args.cache.write_text(json.dumps(cache, indent=0, sort_keys=True), encoding="utf-8")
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
            print("online: " + (", ".join(f"{k} {v}" for k, v in sorted(tally.items())) or "nothing looked up"))
            for r in missing:
                print(f"  missing: {r['id']} {r['identifier']} -> {r['link']}")
    if bad:
        return 1
    return 1 if (args.online and args.strict and missing) else 0


if __name__ == "__main__":
    sys.exit(main())
