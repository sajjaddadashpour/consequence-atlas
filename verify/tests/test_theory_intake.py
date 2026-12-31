"""The private intake for Check my theory (services/theory-intake/app.py)."""

from __future__ import annotations

import importlib.util
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("theory_intake_app", REPO / "services" / "theory-intake" / "app.py")
app = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(app)

TOKEN = "test-token-not-real"
ORIGIN = "https://toeatlas.si"


def _good(**over):
    body = {
        "title": "Test theory", "name_to_show": "@test_handle", "statement": "Test data.",
        "falsifier": "A test observation.", "areas": ["gravity"], "pieces": ["i.gravity.gr"],
        "predictions": {"gravity.gw_speed_offset": 0.0}, "email": "someone@example.com",
        "consent": {"publish_cc_by": True, "automated_check_understood": True},
    }
    body.update(over)
    return body


@pytest.fixture()
def server(tmp_path):
    srv = app.build_server(0, str(tmp_path / "t.db"), TOKEN, ORIGIN, per_ip_hour=3, per_day=100)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()


def call(base, method, path, body=None, headers=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, dict(resp.headers), json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers), json.loads(err.read() or b"{}")


ADMIN = {"Authorization": f"Bearer {TOKEN}"}


def test_the_open_queue_has_theories_but_never_emails(server):
    _, _, first = call(server, "POST", "/theories", _good(), {"Origin": ORIGIN})
    call(server, "POST", "/theories", _good(title="No email", email=""), {"Origin": ORIGIN})
    code, _, queue = call(server, "GET", "/theories")
    assert code == 200 and len(queue["theories"]) == 2
    assert "someone@example.com" not in json.dumps(queue)
    assert all("email" not in item for item in queue["theories"])
    assert {i["submission"]["title"]: i["follow_up"] for i in queue["theories"]} == {"Test theory": True, "No email": False}
    call(server, "POST", f"/admin/theories/{first['receipt']}", {"status": "declined"}, ADMIN)
    assert [i["submission"]["title"] for i in call(server, "GET", "/theories")[2]["theories"]] == ["No email"]


def test_a_theory_is_kept_with_its_email_apart(server):
    code, headers, out = call(server, "POST", "/theories", _good(), {"Origin": ORIGIN})
    assert code == 201 and out["receipt"].startswith("r-")
    assert headers.get("Access-Control-Allow-Origin") == ORIGIN
    code, _, listed = call(server, "GET", "/admin/theories", headers=ADMIN)
    item = listed["theories"][0]
    assert item["receipt"] == out["receipt"] and item["status"] == "new"
    assert item["email"] == "someone@example.com"
    assert "someone@example.com" not in json.dumps(item["submission"])


def test_admin_needs_the_token(server):
    assert call(server, "GET", "/admin/theories")[0] == 404
    assert call(server, "GET", "/admin/theories", headers={"Authorization": "Bearer wrong"})[0] == 404


def test_missing_consent_name_or_falsifier_is_refused(server):
    for bad in (_good(consent={"publish_cc_by": True}), _good(name_to_show=""), _good(falsifier=" "),
                _good(areas=["astrology"]), _good(link="http://x.example"), _good(email="not-an-email")):
        code, _, out = call(server, "POST", "/theories", bad)
        assert code == 400, bad
    assert call(server, "GET", "/admin/theories", headers=ADMIN)[2]["theories"] == []


def test_bots_filling_the_hidden_field_are_not_stored(server):
    code, _, out = call(server, "POST", "/theories", _good(website="https://spam.example"))
    assert code == 201
    assert call(server, "GET", "/admin/theories", headers=ADMIN)[2]["theories"] == []


def test_other_sites_get_no_cors_and_sending_is_rate_limited(server):
    code, headers, _ = call(server, "POST", "/theories", _good(), {"Origin": "https://elsewhere.example"})
    assert code == 201 and "Access-Control-Allow-Origin" not in headers
    assert call(server, "POST", "/theories", _good())[0] == 201
    assert call(server, "POST", "/theories", _good())[0] == 201
    assert call(server, "POST", "/theories", _good())[0] == 429


def test_status_can_be_marked(server):
    receipt = call(server, "POST", "/theories", _good())[2]["receipt"]
    assert call(server, "POST", f"/admin/theories/{receipt}", {"status": "reviewing"}, ADMIN)[0] == 200
    assert call(server, "GET", "/admin/theories?status=new", headers=ADMIN)[2]["theories"] == []
    assert len(call(server, "GET", "/admin/theories?status=reviewing", headers=ADMIN)[2]["theories"]) == 1
    assert call(server, "POST", f"/admin/theories/{receipt}", {"status": "deleted"}, ADMIN)[0] == 400
