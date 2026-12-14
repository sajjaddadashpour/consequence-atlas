"""Authoritative gate attestations: signing a report, writing the gate block, verifying it."""
import json
from pathlib import Path

import pytest

from verify.gate import apply_gate, attest, sign, sign_report

CARD = {"id": "c.syn", "label": "CONJECTURE", "lock": {"hash": "sha256:aa"}, "rules": {"code_hash": "sha256:ee"}}
RESULT = {"card_id": "c.syn", "label": "DIFFERS", "status": "ok", "measure": "x", "full": {"z": 9}, "half": {"z": 7},
          "null_full": {"z": 0.1}, "null_half": {"z": 0.2}, "null_full_confirm": None, "null_half_confirm": None,
          "null_confirmed": None, "q": 0.0, "repro_matched": 25, "repro_checked": 25, "repro_tolerance": 0, "seeds": {"test:full": [1, 2, 3, 4, 5], "control:full": [6, 7, 8, 9, 10]}}


@pytest.fixture()
def keyed(tmp_path):
    k = sign.new_key()
    kd = tmp_path / "keys"
    kd.mkdir()
    (kd / "gate-test.pub.pem").write_bytes(sign.public_pem(k))
    return k, kd


def _signed_card(k, label="DIFFERS", key_id="gate-test"):
    att = sign.sign(attest.payload_for(RESULT, CARD, "sha256:ee", "2026-12-11T00:00:00Z", "node v22"), k, key_id=key_id)
    return {**CARD, "label": label, "label_set_by": "verify", "gate": attest.gate_block(att)}, att


def test_gate_block_verifies(keyed):
    k, kd = keyed
    card, att = _signed_card(k)
    assert att["payload"]["authoritative"] is True and att["payload"]["runtime"] == "node v22"
    assert attest.verify_gate_block(card, kd) == []


def test_label_raised_without_resigning_fails(keyed):
    k, kd = keyed
    card, _ = _signed_card(k, label="ROBUST")
    assert any("label" in e for e in attest.verify_gate_block(card, kd))


def test_tampered_payload_fails(keyed):
    k, kd = keyed
    card, _ = _signed_card(k)
    card["gate"]["payload"]["result"]["q"] = 0.5
    assert any("does not verify" in e for e in attest.verify_gate_block(card, kd))


def test_card_edit_after_signing_fails(keyed):
    k, kd = keyed
    card, _ = _signed_card(k)
    card["notes"] = "edited after the gate signed"
    assert any("card changed" in e for e in attest.verify_gate_block(card, kd))


def test_outputs_edit_after_signing_fails(tmp_path, keyed):
    k, kd = keyed
    (tmp_path / "outputs.json").write_text('{"test": [1]}')
    base = {**CARD, "runs": [{"seed": 1, "output_uri": "outputs.json#/test/0", "output_hash": "x"}]}
    att = sign.sign(attest.payload_for(RESULT, base, "sha256:ee", "t", card_dir=tmp_path), k, key_id="gate-test")
    card = {**base, "label": "DIFFERS", "label_set_by": "verify", "gate": attest.gate_block(att)}
    assert att["payload"]["outputs_sha256"].startswith("sha256:")
    assert attest.verify_gate_block(card, kd, tmp_path) == []
    (tmp_path / "outputs.json").write_text('{"test": [2]}')
    assert any("outputs file changed" in e for e in attest.verify_gate_block(card, kd, tmp_path))


def test_too_few_seeds_fails(keyed):
    k, kd = keyed
    few = {**RESULT, "seeds": {"test:full": [1, 2, 3]}}
    att = sign.sign(attest.payload_for(few, CARD, "sha256:ee", "t"), k, key_id="gate-test")
    card = {**CARD, "label": "DIFFERS", "gate": attest.gate_block(att)}
    assert any("fewer than 5 seeds" in e for e in attest.verify_gate_block(card, kd))


def test_payload_records_rules_and_tolerance(keyed):
    k, _ = keyed
    _, att = _signed_card(k)
    p = att["payload"]
    assert p["repro_rel_tol"] == 1e-9 and p["n_seeds"] == 5 and p["gate_code_sha256"].startswith("sha256:")
    assert p["rules_sha256"].startswith("sha256:") and p["repro_tolerance_fields"] == []


def test_other_key_fails(keyed):
    _, kd = keyed
    card, _ = _signed_card(sign.new_key())
    assert any("does not verify" in e for e in attest.verify_gate_block(card, kd))


def test_local_and_unknown_keys_never_promote(keyed):
    k, kd = keyed
    local, _ = _signed_card(k, key_id="local-test-key-NOT-AUTHORITATIVE")
    assert any("key_id" in e for e in attest.verify_gate_block(local, kd))
    unknown, _ = _signed_card(k, key_id="gate-unpublished")
    assert any("no public key" in e for e in attest.verify_gate_block(unknown, kd))


def test_blank_or_missing_gate_fails(keyed):
    _, kd = keyed
    assert attest.verify_gate_block({**CARD, "label": "DIFFERS"}, kd)
    assert attest.verify_gate_block({**CARD, "label": "DIFFERS", "gate": {"checker": "verify", "signature": "x"}}, kd)


def test_sign_report_reads_key_from_env_only(tmp_path, monkeypatch, keyed):
    k, kd = keyed
    monkeypatch.setattr(attest, "KEYS_DIR", kd)
    cp = tmp_path / "c.syn" / "card.json"
    cp.parent.mkdir()
    cp.write_text(json.dumps({**CARD, "rules": {"code_hash": "sha256:ee"}}, indent=2))
    monkeypatch.setattr(sign_report, "find_card", lambda cid: cp if cid == "c.syn" else None)
    monkeypatch.setattr(sign_report, "engine_sha", lambda: "sha256:ee")
    rep = tmp_path / "report.json"
    rows = [RESULT, {**RESULT, "card_id": "c.held", "status": "HELD", "label": "CONJECTURE"}]
    rep.write_text(json.dumps({"engine_sha256": "sha256:ee", "runtime": "node v22", "results": rows}))
    out = tmp_path / "att.json"
    # no key in the environment: nothing signed, exit 0
    monkeypatch.delenv("GATE_SIGNING_KEY", raising=False)
    assert sign_report.main(["--report", str(rep), "--out", str(out)]) == 0
    assert json.loads(out.read_text()) == []
    from cryptography.hazmat.primitives import serialization
    pem = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
    monkeypatch.setenv("GATE_SIGNING_KEY", pem)
    monkeypatch.setenv("GATE_KEY_ID", "gate-test")
    assert sign_report.main(["--report", str(rep), "--out", str(out)]) == 0
    atts = json.loads(out.read_text())
    assert [a["payload"]["card_id"] for a in atts] == ["c.syn"]  # the HELD card is not signed
    # a key that does not match the committed public key is refused
    monkeypatch.setenv("GATE_SIGNING_KEY", sign.new_key().private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                                           serialization.NoEncryption()).decode())
    assert sign_report.main(["--report", str(rep), "--out", str(out)]) == 2
    # apply writes label, label_set_by and a gate block that verifies; card format kept
    changed = apply_gate.apply(atts, keys_dir=kd, finder=lambda cid: cp if cid == "c.syn" else None)
    assert changed == ["c.syn"]
    card = json.loads(cp.read_text())
    assert card["label"] == "DIFFERS" and card["label_set_by"] == "verify" and attest.verify_gate_block(card, kd) == []
    assert cp.read_text().startswith('{\n  "id"')


def test_sign_report_accepts_openssh_key(keyed):
    from cryptography.hazmat.primitives import serialization
    k, _ = keyed
    ssh = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.OpenSSH, serialization.NoEncryption()).decode()
    assert "OPENSSH PRIVATE KEY" in ssh
    got = sign_report.load_private_key(ssh.replace("\n", "\r\n"))  # pasted from Windows
    assert sign.public_pem(got) == sign.public_pem(k)
    pkcs8 = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
    assert sign.public_pem(sign_report.load_private_key(pkcs8)) == sign.public_pem(k)


def test_published_keys_are_ed25519():
    for p in Path(attest.KEYS_DIR).glob("*.pub.pem"):
        assert attest.KEY_ID_RE.match(p.name[: -len(".pub.pem")]), p.name
        sign.load_public(p.read_bytes())


def test_n_seeds_must_match_seed_lists(keyed):
    k, kd = keyed
    att = sign.sign({**attest.payload_for(RESULT, CARD, "sha256:ee", "t"), "seeds": {"test:full": [1]}}, k, key_id="gate-test")
    card = {**CARD, "label": "DIFFERS", "gate": attest.gate_block(att)}
    assert any("does not match the signed seed lists" in e for e in attest.verify_gate_block(card, kd))


def _git(repo, *args):
    import subprocess
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout.strip()


def test_keys_guard(tmp_path, monkeypatch):
    from verify.gate import keys_guard
    repo = tmp_path / "r"
    (repo / "verify/gate/keys").mkdir(parents=True)
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "t@t"), _git(repo, "config", "user.name", "t")
    good, bad = sign.new_key(), sign.new_key()
    (repo / "verify/gate/keys/gate-2026.pub.pem").write_bytes(sign.public_pem(good))
    (repo / "verify/legacy_unverified.tsv").write_text("# x\nc.a\tREPRODUCED\nc.b\tREPRODUCED\n")
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "base")
    base = _git(repo, "rev-parse", "HEAD")
    monkeypatch.chdir(repo)
    ok_fp = keys_guard.fingerprint(sign.public_pem(good))
    assert keys_guard.check(base, base, {ok_fp}) == []
    assert keys_guard.check(base, base, set())  # key not approved
    # a dropped-in key fails; shrinking the legacy list is fine, growing it is not
    (repo / "verify/gate/keys/gate-attacker.pub.pem").write_bytes(sign.public_pem(bad))
    (repo / "verify/legacy_unverified.tsv").write_text("c.a\tREPRODUCED\n")
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "drop")
    head = _git(repo, "rev-parse", "HEAD")
    probs = keys_guard.check(base, head, {ok_fp})
    assert len(probs) == 1 and "gate-attacker" in probs[0]
    (repo / "verify/legacy_unverified.tsv").write_text("c.a\tREPRODUCED\nc.new\tDIFFERS\n")
    (repo / "verify/gate/keys/gate-attacker.pub.pem").unlink()
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "grow")
    assert any("may only shrink" in p for p in keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), {ok_fp}))
    (repo / "verify/legacy_unverified.tsv").unlink()
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "delete")
    assert any("deleted" in p for p in keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), {ok_fp}))
    # one-tree mode (main, before signing) checks keys only
    assert keys_guard.check(None, base, {ok_fp}) == [] and keys_guard.check(None, base, set())


def _guard_repo(tmp_path, monkeypatch):
    from verify.gate import keys_guard
    repo = tmp_path / "g"
    (repo / "verify/gate/keys").mkdir(parents=True)
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "t@t"), _git(repo, "config", "user.name", "t")
    good = sign.new_key()
    (repo / "verify/gate/keys/gate-2026.pub.pem").write_bytes(sign.public_pem(good))
    (repo / "verify/gate/keys/README.md").write_text("keys\n")
    (repo / "verify/legacy_unverified.tsv").write_text("c.a\tREPRODUCED\n")
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "base")
    monkeypatch.chdir(repo)
    return repo, _git(repo, "rev-parse", "HEAD"), {keys_guard.fingerprint(sign.public_pem(good))}, keys_guard


def test_keys_guard_newline_name(tmp_path, monkeypatch):
    repo, base, ok, keys_guard = _guard_repo(tmp_path, monkeypatch)
    assert keys_guard.check(base, base, ok) == []
    (repo / "verify/gate/keys/gate-evil\n.pub.pem").write_bytes(sign.public_pem(sign.new_key()))
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "nl")
    probs = keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), ok)
    assert any("gate-evil\\n" in p for p in probs), probs
    assert not attest.KEY_ID_RE.match("gate-evil\n")


def test_keys_guard_stray_file(tmp_path, monkeypatch):
    repo, base, ok, keys_guard = _guard_repo(tmp_path, monkeypatch)
    (repo / "verify/gate/keys/notes.txt").write_text("x")
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "stray")
    assert any("only README.md" in p for p in keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), ok))


@pytest.mark.parametrize("target", ["verify/gate/keys", "verify/gate"])
def test_keys_guard_symlinked_dir(tmp_path, monkeypatch, target):
    import os
    import shutil
    repo, base, ok, keys_guard = _guard_repo(tmp_path, monkeypatch)
    src = repo / target
    alt = repo / "attacker"
    shutil.move(str(src), str(alt))
    os.symlink(os.path.relpath(alt, src.parent), src)
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "link")
    probs = keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), ok)
    assert any("must be a directory" in p for p in probs), probs
    assert any("120000" in p for p in probs)


def test_keys_guard_symlink_anywhere_under_verify(tmp_path, monkeypatch):
    import os
    repo, base, ok, keys_guard = _guard_repo(tmp_path, monkeypatch)
    (repo / "verify/other").write_text("x")
    os.symlink("other", repo / "verify/validate.py")
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "link")
    probs = keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), ok)
    assert any("validate.py" in p and "120000" in p for p in probs), probs


def test_keys_guard_tracked_bytecode(tmp_path, monkeypatch):
    repo, base, ok, keys_guard = _guard_repo(tmp_path, monkeypatch)
    (repo / "verify/gate/__pycache__").mkdir()
    (repo / "verify/gate/__pycache__/attest.cpython-311.pyc").write_bytes(b"\x00")
    _git(repo, "add", "-f", "-A"), _git(repo, "commit", "-qm", "pyc")
    probs = keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), ok)
    assert any("compiled Python" in p for p in probs), probs


# One case per clause of the bytecode rule (Mathematician 0041b N1): each would survive if its clause,
# or the whole-tree scope, were dropped.
@pytest.mark.parametrize("path", [
    "x.pyc",                                  # repository root: catches a scan narrowed to verify/
    "verify/gate/attest.pyc",                 # sourceless .pyc next to the source: the .pyc suffix clause
    "verify/gate/attest.pyo",                 # the .pyo suffix clause
    "verify/gate/__pycache__/notes.txt",      # any file in __pycache__: the directory clause
    "engine/__pycache__/x.cpython-311.pyc",   # outside verify/
    "verify/gate/attest.PYC",                 # upper case (Physicist 0041b)
    "verify/gate/attest.pyc ",                # trailing space (Physicist 0041b)
    "verify/gate/__PyCache__/attest.txt",     # directory name in another case
])
def test_keys_guard_bytecode_each_clause(tmp_path, monkeypatch, path):
    repo, base, ok, keys_guard = _guard_repo(tmp_path, monkeypatch)
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_bytes(b"\x00")
    _git(repo, "add", "-f", "-A"), _git(repo, "commit", "-qm", "bytecode")
    probs = keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), ok)
    assert any("compiled Python" in p for p in probs), (path, probs)


@pytest.mark.parametrize("path", ["verify/m.py", "docs/pyc-notes.md", "verify/pycache_notes.md"])
def test_keys_guard_bytecode_not_overbroad(tmp_path, monkeypatch, path):
    repo, base, ok, keys_guard = _guard_repo(tmp_path, monkeypatch)
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text("x\n")
    _git(repo, "add", "-A"), _git(repo, "commit", "-qm", "ok")
    assert keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), ok) == []


def test_keys_guard_submodule_under_verify(tmp_path, monkeypatch):
    """A gitlink (mode 160000) under verify/ is refused, not only symlinks (Mathematician 0041b N2)."""
    repo, base, ok, keys_guard = _guard_repo(tmp_path, monkeypatch)
    _git(repo, "update-index", "--add", "--cacheinfo", f"160000,{base},verify/gate/sub")
    _git(repo, "commit", "-qm", "gitlink")
    probs = keys_guard.check(base, _git(repo, "rev-parse", "HEAD"), ok)
    assert any("verify/gate/sub" in p and "160000" in p for p in probs), probs


def test_attest_refuses_symlinked_keys(tmp_path, keyed):
    import os
    k, kd = keyed
    card, _ = _signed_card(k)
    link = tmp_path / "linked"
    os.symlink(kd, link)
    assert any("symlink" in e for e in attest.verify_gate_block(card, link))
    assert attest.verify_gate_block(card, kd) == []


def test_sign_report_requires_key_and_engine(tmp_path, monkeypatch, keyed):
    from cryptography.hazmat.primitives import serialization
    k, kd = keyed
    monkeypatch.setattr(attest, "KEYS_DIR", kd)
    monkeypatch.setattr(sign_report, "engine_sha", lambda: "sha256:ee")
    rep, out = tmp_path / "r.json", tmp_path / "o.json"
    rep.write_text(json.dumps({"runtime": "node v22", "results": [RESULT]}))
    monkeypatch.delenv("GATE_SIGNING_KEY", raising=False)
    assert sign_report.main(["--report", str(rep), "--out", str(out), "--require-key"]) == 1
    monkeypatch.setenv("GATE_SIGNING_KEY", k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                           serialization.NoEncryption()).decode())
    monkeypatch.setenv("GATE_KEY_ID", "gate-test")
    assert sign_report.main(["--report", str(rep), "--out", str(out)]) == 2  # no engine_sha256 in the report
