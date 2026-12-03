"""Unit Tests for 5-Table SQLite Schema, Append-Only Triggers, Encryption, and Hashing."""

import json
import sqlite3

import numpy as np
import pytest

from backend.database import (
    enroll_signature_reference,
    fetch_paginated_log,
    get_check_record,
    get_latest_signature_embedding,
    init_database,
    save_check_audit,
    update_reviewer_decision,
)
from backend.security import decrypt_embedding, encrypt_embedding, sha256_bytes


def test_five_tables_and_append_only_triggers(tmp_path):
    db_path = tmp_path / "norm_audit.db"
    init_database(db_path)

    with sqlite3.connect(db_path) as conn:
        tables = {
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        assert {"Account", "SignatureRef", "Check", "ExtractedField", "AuditResult"}.issubset(tables)

    # Enroll encrypted signature embedding
    vec = np.linspace(0.01, 0.99, 128, dtype=np.float32)
    vec /= np.linalg.norm(vec)
    enrolled = enroll_signature_reference(
        account_id="ACC_TEST_01",
        holder_name="Aarav Sharma",
        embedding=vec,
        enrolled_by="admin",
        db_path=db_path,
    )
    assert enrolled["ref_id"]

    # Verify stored blob is encrypted (not equal to raw float32 bytes)
    with sqlite3.connect(db_path) as conn:
        blob = conn.execute(
            "SELECT embedding_enc FROM SignatureRef WHERE ref_id = ?",
            (enrolled["ref_id"],),
        ).fetchone()[0]
        assert bytes(blob) != vec.tobytes()

    fetched = get_latest_signature_embedding("ACC_TEST_01", db_path=db_path)
    assert fetched is not None
    assert np.allclose(fetched["embedding"], vec, atol=1e-6)

    # Save Check + ExtractedField + AuditResult
    saved = save_check_audit(
        check_id=None,
        account_id="ACC_TEST_01",
        layout_used="layout_cts2010_a",
        image_hash=sha256_bytes(b"synthetic_check_bytes"),
        expected_payee="Aarav Sharma",
        expected_amount=50000.0,
        submitted_by="auditor",
        extracted_fields={
            "fields": {
                "payee": {"text": "Aarav Sharma", "raw_text": "Aarav Sharma", "confidence": 0.95, "bounding_box": [10, 20, 100, 40]},
            }
        },
        risk_summary={"risk_score": 45, "risk_level": "MEDIUM RISK", "reasons": ["Test reason"], "missing_checks": []},
        branch_scores={"amount_score": 45.0, "payee_score": 0.0, "sig_score": 0.0, "tamper_score": 0.0},
        heatmap_path="reports/heatmaps/test.jpg",
        report_path="reports/test.pdf",
        db_path=db_path,
    )
    cid = saved["check_id"]
    rec = get_check_record(cid, db_path=db_path)
    assert rec is not None
    assert rec["audit"]["reasons"] == ["Test reason"]
    assert rec["audit"]["reviewer_decision"] is None

    # Transition lifecycle: None -> hold -> approve succeeds; approve -> reject is blocked
    upd_hold = update_reviewer_decision(cid, "hold", "auditor", reviewer_notes="Needs secondary check", db_path=db_path)
    assert upd_hold["reviewer_decision"] == "hold"

    upd = update_reviewer_decision(cid, "approve", "auditor", reviewer_notes="Verified specimen", db_path=db_path)
    assert upd["reviewer_decision"] == "approve"
    assert upd["reviewer_notes"] == "Verified specimen"

    # Second decision update after finalization ('approve') is blocked by trigger / business guard
    with pytest.raises(PermissionError):
        update_reviewer_decision(cid, "reject", "auditor", db_path=db_path)

    with sqlite3.connect(db_path) as conn:
        with pytest.raises(sqlite3.DatabaseError):
            conn.execute("UPDATE AuditResult SET reviewer_decision = 'reject' WHERE check_id = ?", (cid,))

    # Direct DELETE on Check / AuditResult must abort via append-only trigger
    with sqlite3.connect(db_path) as conn:
        with pytest.raises(sqlite3.DatabaseError):
            conn.execute('DELETE FROM "Check" WHERE check_id = ?', (cid,))
        with pytest.raises(sqlite3.DatabaseError):
            conn.execute("DELETE FROM AuditResult WHERE check_id = ?", (cid,))

    # Paginated log
    log_page = fetch_paginated_log(page=1, page_size=10, risk_level="MEDIUM", decision="approve", db_path=db_path)
    assert log_page["total"] == 1
    assert log_page["items"][0]["check_id"] == cid
