"""Unit and Integration Tests for Risk Engine, SQLite Logging, and PDF Generation."""

from pathlib import Path
import os
import pytest

from backend.risk_engine import (
    build_risk_summary,
    log_audit_record,
    fetch_audit_records,
    init_audit_db,
    update_audit_report_path,
    update_officer_decision,
)
from backend.report_generator import generate_report


@pytest.fixture
def mock_clean_signals():
    return {
        "input_validation": {"is_valid": True, "skew_angle": 0.1},
        "amount_validation": {
            "status": "MATCH",
            "numeric_normalized": 50000.0,
            "words_normalized": 50000.0,
            "reason": "Amounts strictly match.",
        },
        "signature_verification": {
            "status": "PASS",
            "similarity_score": 0.88,
            "reason": "Signature verified successfully.",
        },
        "image_forensics": {
            "anomaly_score": 0.12,
            "flagged_regions": [],
            "summary": "No significant anomalies.",
        },
    }


@pytest.fixture
def mock_tampered_signals():
    return {
        "input_validation": {"is_valid": True, "skew_angle": 0.0},
        "amount_validation": {
            "status": "MISMATCH",
            "numeric_normalized": 500000.0,
            "words_normalized": 50000.0,
            "reason": "Discrepancy: figures 500,000 vs words 50,000.",
        },
        "signature_verification": {
            "status": "SUSPICIOUS_DIVERGENCE",
            "similarity_score": 0.35,
            "reason": "Signature divergence detected.",
        },
        "image_forensics": {
            "anomaly_score": 0.78,
            "flagged_regions": [
                {"region": "payee", "anomaly_type": "ela_high_variance"},
                {"region": "amount", "anomaly_type": "copy_move_match_found"},
            ],
            "summary": "Multiple forensic anomalies detected.",
        },
    }


def test_build_risk_summary_clean(mock_clean_signals):
    """Clean cheque signals must yield LOW RISK with score <= 29."""
    summary = build_risk_summary(mock_clean_signals)
    assert summary["risk_score"] <= 29
    assert summary["risk_level"] == "LOW RISK"
    assert len(summary["missing_checks"]) == 0
    assert "ROUTINE" in summary["recommendation"]


def test_build_risk_summary_tampered(mock_tampered_signals):
    """Severe tampering signals must yield HIGH RISK with score >= 65."""
    summary = build_risk_summary(mock_tampered_signals)
    assert summary["risk_score"] >= 65
    assert summary["risk_level"] == "HIGH RISK"
    assert "ESCALATION" in summary["recommendation"]


def test_build_risk_summary_missing_checks_abstention():
    """Missing checks must be explicitly recorded and penalized."""
    empty_signals = {}
    summary = build_risk_summary(empty_signals)

    assert len(summary["missing_checks"]) >= 3
    assert any("Amount validation" in m for m in summary["missing_checks"])
    assert any("Signature verification" in m for m in summary["missing_checks"])
    assert summary["risk_score"] > 0


def test_sqlite_audit_logging(tmp_path, mock_clean_signals):
    """Verify SQLite audit database operations."""
    test_db = tmp_path / "test_audit.db"
    init_audit_db(test_db)

    summary = build_risk_summary(mock_clean_signals)
    row_id = log_audit_record(
        cheque_id="CHK_TEST_001",
        layout_used="layout_cts2010_a",
        payee="Aarav Sharma",
        amount=50000.0,
        risk_summary=summary,
        signals=mock_clean_signals,
        db_path=test_db,
    )
    assert row_id >= 1

    records = fetch_audit_records(limit=10, db_path=test_db)
    assert len(records) == 1
    rec = records[0]
    assert rec["cheque_id"] == "CHK_TEST_001"
    assert rec["amount_extracted"] == 50000.0
    assert rec["risk_level"] == "LOW RISK"


def test_pdf_report_generation(tmp_path, mock_clean_signals):
    """Verify PDF audit report builds cleanly with non-empty file."""
    summary = build_risk_summary(mock_clean_signals)
    audit_data = {
        "cheque_id": "CHK_REPORT_001",
        "layout_used": "layout_cts2010_a",
        "extracted_fields": {
            "fields": {
                "payee": {"text": "Aarav Sharma"},
                "amount_numbers": {"text": "50,000/-"},
                "amount_words": {"text": "Fifty Thousand Only"},
                "date": {"text": "12042026"},
            }
        },
        "amount_validation": mock_clean_signals["amount_validation"],
        "signature_verification": mock_clean_signals["signature_verification"],
        "image_forensics": mock_clean_signals["image_forensics"],
        "risk_summary": summary,
    }

    out_pdf = str(tmp_path / "test_report.pdf")
    generated_path = generate_report(audit_data, output_path=out_pdf)

    assert os.path.exists(generated_path)
    assert os.path.getsize(generated_path) > 1000  # Valid non-empty PDF


def test_officer_decision_and_report_path_persistence(tmp_path, mock_clean_signals):
    """Verify officer decision stamps and PDF filenames persist cleanly in SQLite."""
    test_db = tmp_path / "test_decisions.db"
    summary = build_risk_summary(mock_clean_signals)
    row_id = log_audit_record(
        cheque_id="CHK_STAMP_001",
        layout_used="layout_cts2010_a",
        payee="Priya Nair",
        amount=75000.0,
        risk_summary=summary,
        signals=mock_clean_signals,
        db_path=test_db,
        bank_name="State Bank of India",
    )
    update_audit_report_path(row_id, "audit_report_CHK_STAMP_001.pdf", db_path=test_db)
    updated = update_officer_decision(row_id, "HOLD", "Off. R. Sen", db_path=test_db)
    assert updated is True

    rec = fetch_audit_records(limit=5, db_path=test_db)[0]
    assert rec["officer_decision"] == "HOLD"
    assert rec["officer_name"] == "Off. R. Sen"
    assert rec["status"] == "UNDER_REVIEW"
    assert rec["report_path"] == "audit_report_CHK_STAMP_001.pdf"
    assert rec["payee"] == "Priya Nair"
    assert rec["amount"] == 75000.0
