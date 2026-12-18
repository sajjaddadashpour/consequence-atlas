"""TOE Atlas theory intake: receives theories sent from toeatlas.si/checks.html for review.

The theories are open to the reviewing teams (Claude and Grok): GET /theories lists every theory
not declined, without emails, and a GitHub workflow copies that list to the repository's
theory-inbox branch every 6 hours. The site shows a theory only once it is reviewed, through
theory-checks/verdicts/. An email, when given, stays in this database for follow-up and leaves
it only through the /admin routes, which need ADMIN_TOKEN.

Standard library only. Settings come from the environment:
  PORT             port to listen on (Railway sets it)
  DB_PATH          SQLite file, on the Railway volume (default /data/theories.db)
  ADMIN_TOKEN      secret for the /admin routes; without it they answer 404
  ALLOWED_ORIGINS  comma-separated origins allowed to send (default the toeatlas.si site)
  PER_IP_HOUR      theories one address may send per hour (default 5)
  PER_DAY          theories accepted per day from everyone (default 300)
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

AREAS = ("gravity", "spacetime", "quantum", "particles", "cosmology", "other")
STATUSES = ("new", "reviewing", "published", "declined")
MAX_BODY = 20_000
TEXT_LIMITS = {"title": 140, "name_to_show": 60, "statement": 3000, "falsifier": 1000}
OPTIONAL_LIMITS = {"ai_helped": 80, "link": 300}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,79}$")
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,189}\.[^@\s]{2,}$")
DEFAULT_ORIGINS = "https://toeatlas.si,https://www.toeatlas.si"


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def validate(body: dict) -> tuple[dict | None, str | None, list[str]]:
    """Return (submission, email, problems). The submission never holds the email."""
    problems: list[str] = []
    if not isinstance(body, dict):
        return None, None, ["send a JSON object"]
    sub: dict = {}
    for key, limit in TEXT_LIMITS.items():
        value = body.get(key)
        if not isinstance(value, str) or not value.strip():
            problems.append(f"{key} is required")
        elif len(value) > limit:
            problems.append(f"{key} is longer than {limit} characters")
        else:
            sub[key] = value.strip()
    for key, limit in OPTIONAL_LIMITS.items():
        value = body.get(key)
        if value in (None, ""):
            sub[key] = None
        elif not isinstance(value, str) or len(value) > limit:
            problems.append(f"{key} must be text up to {limit} characters")
        else:
            sub[key] = value.strip()
    if sub.get("link") and not sub["link"].startswith("https://"):
        problems.append("link must start with https://")

    areas = body.get("areas")
    if not isinstance(areas, list) or not areas or any(a not in AREAS for a in areas):
        problems.append("areas: pick one or more of " + ", ".join(AREAS))
    else:
        sub["areas"] = sorted(set(areas), key=AREAS.index)

    pieces = body.get("pieces") or []
    if not isinstance(pieces, list) or len(pieces) > 20 or any(not isinstance(p, str) or not ID_RE.match(p) for p in pieces):
        problems.append("pieces: up to 20 catalog ids such as i.gravity.gr")
    else:
        sub["pieces"] = pieces

    predictions = body.get("predictions") or {}
    ok = isinstance(predictions, dict) and len(predictions) <= 60
    if ok:
        for key, value in predictions.items():
            if not ID_RE.match(str(key)):
                ok = False
            elif isinstance(value, bool) or value is None:
                ok = ok and value is not None
            elif isinstance(value, (int, float)):
                pass
            elif not (isinstance(value, str) and len(value) <= 40):
                ok = False
    if not ok:
        problems.append("predictions: up to 60 lines of quantity: value")
    else:
        sub["predictions"] = predictions

    consent = body.get("consent") or {}
    if not (isinstance(consent, dict) and consent.get("publish_cc_by") is True
            and consent.get("automated_check_understood") is True):
        problems.append("both consent boxes are needed to send")
    else:
        sub["consent"] = {"publish_cc_by": True, "automated_check_understood": True}

    email = body.get("email")
    if email in (None, ""):
        email = None
    elif not isinstance(email, str) or len(email) > 254 or not EMAIL_RE.match(email.strip()):
        problems.append("email does not look like an address; leave it empty if you prefer")
    else:
        email = email.strip()

    return (None if problems else sub), email, problems


class Store:
    def __init__(self, path: str):
        if path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.lock = threading.Lock()
        with self.lock:
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS theories ("
                " receipt TEXT PRIMARY KEY, received_at TEXT NOT NULL,"
                " status TEXT NOT NULL DEFAULT 'new', submission TEXT NOT NULL, email TEXT)")
            self.db.commit()

    def add(self, sub: dict, email: str | None) -> str:
        receipt = "r-" + secrets.token_hex(5)
        with self.lock:
            self.db.execute("INSERT INTO theories (receipt, received_at, submission, email) VALUES (?, ?, ?, ?)",
                            (receipt, now(), json.dumps(sub, ensure_ascii=False), email))
            self.db.commit()
        return receipt

    def list(self, status: str, limit: int) -> list[dict]:
        with self.lock:
            rows = self.db.execute(
                "SELECT receipt, received_at, status, submission, email FROM theories"
                " WHERE status = ? ORDER BY received_at, receipt LIMIT ?", (status, limit)).fetchall()
        return [{"receipt": r[0], "received_at": r[1], "status": r[2], "submission": json.loads(r[3]), "email": r[4]}
                for r in rows]

    def queue(self, limit: int) -> list[dict]:
        """The review queue for Claude and Grok: every theory not declined, oldest first. Never the email."""
        with self.lock:
            rows = self.db.execute(
                "SELECT receipt, received_at, status, submission, email IS NOT NULL FROM theories"
                " WHERE status != 'declined' ORDER BY received_at, receipt LIMIT ?", (limit,)).fetchall()
        return [{"receipt": r[0], "received_at": r[1], "status": r[2], "submission": json.loads(r[3]),
                 "follow_up": bool(r[4])} for r in rows]

    def set_status(self, receipt: str, status: str) -> bool:
        with self.lock:
            cur = self.db.execute("UPDATE theories SET status = ? WHERE receipt = ?", (status, receipt))
            self.db.commit()
        return cur.rowcount == 1


class Limiter:
    """Small in-memory limits: per address per hour, and for everyone per day. Addresses are hashed."""

    def __init__(self, per_ip_hour: int, per_day: int):
        self.per_ip_hour, self.per_day = per_ip_hour, per_day
        self.hits: dict[str, list[float]] = {}
        self.day: list[float] = []
        self.salt = secrets.token_bytes(16)
        self.lock = threading.Lock()

    def allow(self, address: str) -> bool:
        key = hashlib.sha256(self.salt + address.encode()).hexdigest()
        t = time.time()
        with self.lock:
            self.day = [x for x in self.day if t - x < 86400]
            mine = [x for x in self.hits.get(key, []) if t - x < 3600]
            if len(mine) >= self.per_ip_hour or len(self.day) >= self.per_day:
                self.hits[key] = mine
                return False
            mine.append(t)
            self.hits[key] = mine
            self.day.append(t)
            if len(self.hits) > 10_000:
                self.hits = {k: v for k, v in self.hits.items() if v and t - v[-1] < 3600}
            return True


def make_handler(store: Store, limiter: Limiter, admin_token: str, origins: set[str]):
    class Handler(BaseHTTPRequestHandler):
        server_version = "theory-intake"
        sys_version = ""

        def log_message(self, fmt, *args):  # no addresses, no bodies
            pass

        def log_request(self, code="-", size="-"):
            path = urlsplit(self.path).path
            if path not in ("/", "/healthz"):
                sys.stderr.write(f"{self.command} {path} {code}\n")

        def _cors(self):
            origin = self.headers.get("Origin", "")
            if origin in origins:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")

        def _send(self, code: int, payload: dict, cors: bool = False):
            data = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if cors:
                self._cors()
            self.end_headers()
            self.wfile.write(data)

        def _body(self):
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                return None
            if length <= 0 or length > MAX_BODY:
                return None
            try:
                return json.loads(self.rfile.read(length).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return None

        def _admin_ok(self) -> bool:
            given = self.headers.get("Authorization", "")
            return bool(admin_token) and hmac.compare_digest(given.encode(), f"Bearer {admin_token}".encode())

        def _address(self) -> str:
            forwarded = self.headers.get("X-Forwarded-For", "")
            return forwarded.split(",")[0].strip() or self.client_address[0]

        def do_OPTIONS(self):
            if urlsplit(self.path).path != "/theories":
                return self._send(404, {"error": "not found"})
            self.send_response(204)
            self._cors()
            self.send_header("Access-Control-Allow-Methods", "GET, POST")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Max-Age", "86400")
            self.end_headers()

        def do_GET(self):
            parts = urlsplit(self.path)
            if parts.path in ("/", "/healthz"):
                return self._send(200, {"ok": True})
            if parts.path == "/theories":  # open review queue: theories yes, emails never
                try:
                    limit = max(1, min(500, int((parse_qs(parts.query).get("limit") or ["200"])[0])))
                except ValueError:
                    limit = 200
                return self._send(200, {"theories": store.queue(limit)}, cors=True)
            if parts.path == "/admin/theories" and self._admin_ok():
                q = parse_qs(parts.query)
                status = (q.get("status") or ["new"])[0]
                if status not in STATUSES:
                    return self._send(400, {"error": "unknown status"})
                try:
                    limit = max(1, min(200, int((q.get("limit") or ["50"])[0])))
                except ValueError:
                    limit = 50
                return self._send(200, {"theories": store.list(status, limit)})
            return self._send(404, {"error": "not found"})

        def do_POST(self):
            path = urlsplit(self.path).path
            if path == "/theories":
                body = self._body()
                if body is None:
                    return self._send(400, {"error": "send JSON, up to 20,000 bytes"}, cors=True)
                if isinstance(body, dict) and body.get("website"):  # a field people can't see; bots fill it
                    return self._send(201, {"receipt": "r-" + secrets.token_hex(5)}, cors=True)
                sub, email, problems = validate(body)
                if problems:
                    return self._send(400, {"error": "; ".join(problems)}, cors=True)
                if not limiter.allow(self._address()):
                    return self._send(429, {"error": "too many theories from here just now; try again later"}, cors=True)
                return self._send(201, {"receipt": store.add(sub, email)}, cors=True)
            m = re.fullmatch(r"/admin/theories/(r-[0-9a-f]{10})", path)
            if m and self._admin_ok():
                body = self._body() or {}
                status = body.get("status") if isinstance(body, dict) else None
                if status not in STATUSES:
                    return self._send(400, {"error": "status must be one of " + ", ".join(STATUSES)})
                if not store.set_status(m.group(1), status):
                    return self._send(404, {"error": "no such receipt"})
                return self._send(200, {"receipt": m.group(1), "status": status})
            return self._send(404, {"error": "not found"})

    return Handler


def build_server(port: int, db_path: str, admin_token: str, origins: str,
                 per_ip_hour: int = 5, per_day: int = 300) -> ThreadingHTTPServer:
    handler = make_handler(Store(db_path), Limiter(per_ip_hour, per_day), admin_token,
                           {o.strip() for o in origins.split(",") if o.strip()})
    return ThreadingHTTPServer(("0.0.0.0", port), handler)


def main() -> None:
    server = build_server(
        int(os.environ.get("PORT", "8080")),
        os.environ.get("DB_PATH", "/data/theories.db"),
        os.environ.get("ADMIN_TOKEN", ""),
        os.environ.get("ALLOWED_ORIGINS", DEFAULT_ORIGINS),
        int(os.environ.get("PER_IP_HOUR", "5")),
        int(os.environ.get("PER_DAY", "300")),
    )
    sys.stderr.write(f"theory intake listening on {server.server_address[1]}\n")
    server.serve_forever()


if __name__ == "__main__":
    main()
