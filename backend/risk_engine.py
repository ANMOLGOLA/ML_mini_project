"""Explainable Rule-Based Risk Engine and SQLite Audit Logging.

Contract:
    build_risk_summary(signals) -> score, reasons, missing_checks, recommendation, breakdown
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml

DB_PATH = Path("reports/audit_history.db")
DEFAULT_RISK_WEIGHTS_PATH = Path(__file__).resolve().parent.parent / "config" / "risk_weights.yaml"


def load_risk_config(config_path: str = str(DEFAULT_RISK_WEIGHTS_PATH)) -> Dict[str, Any]:
    """Loads risk scoring configuration from YAML with safe fallback."""
    cfg_file = Path(config_path)
    if cfg_file.exists():
        with open(cfg_file, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)["risk_scoring"]
    return {
        "thresholds": {"low_risk_max": 29, "medium_risk_max": 64, "high_risk_min": 65},
        "amount_validation": {"status_weights": {"MATCH": 0, "MISMATCH": 45, "UNABLE_TO_DETERMINE": 15, "MISSING_CHECK": 10}},
        "payee_validation": {"similarity_threshold": 0.85, "weights": {"MATCH": 0, "PARTIAL_SUSPICIOUS": 20, "MISMATCH": 35, "NO_EXPECTED_PAYEE": 0, "UNABLE_TO_DETERMINE": 10}},
        "signature_verification": {"weights": {"PASS": 0, "SUSPICIOUS_DIVERGENCE": 35, "UNABLE_TO_DETERMINE": 15, "NO_REFERENCE_PROVIDED": 10}},
        "image_forensics": {"weights": {"ela_high_variance": 20, "copy_move_match_found": 25, "noise_variance_inconsistent": 15, "edge_blur_discontinuity": 10, "patch_cnn_tamper_detected": 25, "max_forensics_cap": 45}},
        "input_validation": {"weights": {"low_resolution": 15, "excessive_skew": 10}},
    }


def update_risk_thresholds(
    low_risk_max: int,
    medium_risk_max: int,
    config_path: str = str(DEFAULT_RISK_WEIGHTS_PATH),
) -> Dict[str, Any]:
    """Validates and updates risk thresholds in config/risk_weights.yaml."""
    if not (5 <= low_risk_max < medium_risk_max <= 95):
        raise ValueError("Thresholds must satisfy 5 <= low_risk_max < medium_risk_max <= 95.")
    cfg_file = Path(config_path)
    with open(cfg_file, "r", encoding="utf-8") as f:
        full_cfg = yaml.safe_load(f)
    full_cfg["risk_scoring"]["thresholds"] = {
        "low_risk_max": int(low_risk_max),
        "medium_risk_max": int(medium_risk_max),
        "high_risk_min": int(medium_risk_max + 1),
    }
    with open(cfg_file, "w", encoding="utf-8") as f:
        yaml.safe_dump(full_cfg, f, sort_keys=False)
    return full_cfg["risk_scoring"]["thresholds"]


def init_audit_db(db_path: Path = DB_PATH):
    """Initializes legacy audit_history table for backward compatibility."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                cheque_id TEXT,
                layout_used TEXT,
                payee_extracted TEXT,
                amount_extracted REAL,
                amount_status TEXT,
                signature_status TEXT,
                signature_score REAL,
                forensic_anomaly_score REAL,
                risk_score INTEGER,
                risk_level TEXT,
                missing_checks_count INTEGER,
                reasons_summary TEXT,
                officer_decision TEXT DEFAULT 'PENDING',
                officer_name TEXT DEFAULT '',
                report_path TEXT DEFAULT '',
                bank_name TEXT DEFAULT 'State Bank of India'
            )
        """)
        # Safe schema migration for existing SQLite databases
        existing_cols = {
            row[1] for row in conn.execute("PRAGMA table_info(audit_history)").fetchall()
        }
        migrations = {
            "officer_decision": "TEXT DEFAULT 'PENDING'",
            "officer_name": "TEXT DEFAULT ''",
            "report_path": "TEXT DEFAULT ''",
            "bank_name": "TEXT DEFAULT 'State Bank of India'",
        }
        for col_name, col_def in migrations.items():
            if col_name not in existing_cols:
                conn.execute(f"ALTER TABLE audit_history ADD COLUMN {col_name} {col_def}")
        conn.commit()


def log_audit_record(
    cheque_id: str,
    layout_used: str,
    payee: str,
    amount: Optional[float],
    risk_summary: Dict[str, Any],
    signals: Dict[str, Any],
    db_path: Path = DB_PATH,
    report_path: str = "",
    bank_name: str = "State Bank of India",
) -> int:
    """Logs a summary record into audit_history and returns the row ID."""
    init_audit_db(db_path)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    amt_status = signals.get("amount_validation", {}).get("status", "NOT_RUN")
    sig_info = signals.get("signature_verification", {})
    sig_status = sig_info.get("status", "NOT_RUN")
    sig_score = sig_info.get("similarity_score", 0.0)
    forensic_score = signals.get("image_forensics", {}).get("anomaly_score", 0.0)

    reasons_str = "; ".join(risk_summary.get("reasons", []))

    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO audit_history (
                timestamp, cheque_id, layout_used, payee_extracted, amount_extracted,
                amount_status, signature_status, signature_score, forensic_anomaly_score,
                risk_score, risk_level, missing_checks_count, reasons_summary,
                officer_decision, officer_name, report_path, bank_name
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            now, cheque_id, layout_used, payee, amount,
            amt_status, sig_status, sig_score, forensic_score,
            risk_summary["risk_score"], risk_summary["risk_level"],
            len(risk_summary["missing_checks"]), reasons_str,
            "PENDING", "", report_path, bank_name,
        ))
        conn.commit()
        return cur.lastrowid


def update_audit_report_path(
    record_id: int,
    report_path: str,
    db_path: Path = DB_PATH,
) -> None:
    """Attaches generated PDF report filename to an existing audit row."""
    init_audit_db(db_path)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "UPDATE audit_history SET report_path = ? WHERE id = ?",
            (report_path, record_id),
        )
        conn.commit()


def update_officer_decision(
    record_id: int,
    decision: str,
    officer_name: str = "Off. R. Sen",
    db_path: Path = DB_PATH,
) -> bool:
    """Persists clearing officer decision (APPROVED / HOLD / REJECTED / PENDING) in SQLite."""
    valid_decisions = {"APPROVED", "HOLD", "REJECTED", "PENDING"}
    norm_decision = decision.strip().upper()
    if norm_decision not in valid_decisions:
        raise ValueError(f"Invalid decision '{decision}'. Must be one of {valid_decisions}.")

    init_audit_db(db_path)
    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE audit_history SET officer_decision = ?, officer_name = ? WHERE id = ?",
            (norm_decision, officer_name.strip(), record_id),
        )
        conn.commit()
        return cur.rowcount > 0


def _derive_settlement_status(row: Dict[str, Any]) -> str:
    """Maps officer decision (if stamped) or risk band to Clearing Ledger settlement status."""
    decision = (row.get("officer_decision") or "PENDING").upper()
    if decision == "APPROVED":
        return "CLEARED"
    if decision == "HOLD":
        return "UNDER_REVIEW"
    if decision == "REJECTED":
        return "REJECTED"

    risk_level = (row.get("risk_level") or "").upper()
    if "LOW" in risk_level:
        return "CLEARED"
    if "HIGH" in risk_level:
        return "REJECTED"
    return "UNDER_REVIEW"


def fetch_audit_records(limit: int = 50, db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    """Retrieves recent audit log records with normalized frontend aliases."""
    init_audit_db(db_path)
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM audit_history ORDER BY id DESC LIMIT ?", (limit,))
        records = []
        for raw_row in cur.fetchall():
            rec = dict(raw_row)
            rec["payee"] = rec.get("payee_extracted") or "Unparsed Payee"
            rec["amount"] = rec.get("amount_extracted")
            rec["bank"] = rec.get("bank_name") or "State Bank of India"
            rec["officer_decision"] = rec.get("officer_decision") or "PENDING"
            rec["officer_name"] = rec.get("officer_name") or ""
            rec["report_path"] = rec.get("report_path") or ""
            rec["status"] = _derive_settlement_status(rec)
            records.append(rec)
        return records


def build_risk_summary(
    signals: Dict[str, Any],
    config_path: str = str(DEFAULT_RISK_WEIGHTS_PATH),
) -> Dict[str, Any]:
    """Calculates transparent risk score [0, 100] from Amount, Payee, Signature, Forensics, and Hygiene signals."""
    cfg = load_risk_config(config_path)

    reasons: List[str] = []
    missing_checks: List[str] = []
    breakdown: Dict[str, int] = {}
    total_score = 0

    # 1. Input Validation Hygiene
    val_info = signals.get("input_validation", {})
    val_points = 0
    if val_info:
        if not val_info.get("is_valid", True):
            val_points += 20
            reasons.append(f"Image hygiene failure: {val_info.get('error', 'Unspecified error')}")
        if abs(val_info.get("skew_angle", 0.0)) > 5.0:
            val_points += cfg["input_validation"]["weights"].get("excessive_skew", 10)
            reasons.append(f"Excessive rotational skew detected ({val_info.get('skew_angle'):.1f} deg)")
    breakdown["input_hygiene"] = val_points
    total_score += val_points

    # 1B. Cheque Document Presence / Authenticity Gate (guarantees non-cheques are ALWAYS HIGH RISK)
    doc_info = signals.get("document_check")
    doc_points = 0
    is_non_cheque = False
    if doc_info is not None:
        doc_status = doc_info.get("status", "CHEQUE_DETECTED")
        if doc_status == "NOT_A_CHEQUE":
            doc_points = 75
            is_non_cheque = True
            missing_checks.append("No valid CTS-2010 bank cheque leaf detected in image.")
            reasons.append(f"NON-CHEQUE DOCUMENT DETECTED (+{doc_points} pts): {doc_info.get('reason', '')}")
        elif doc_status == "UNREADABLE_DOCUMENT":
            doc_points = 65
            is_non_cheque = True
            missing_checks.append("Critical cheque fields missing or unreadable.")
            reasons.append(f"NON-CHEQUE / UNVERIFIABLE DOCUMENT (+{doc_points} pts): {doc_info.get('reason', '')}")
    breakdown["document_authenticity"] = doc_points
    total_score += doc_points

    # 2. Amount Discrepancy
    amt_info = signals.get("amount_validation")
    amt_weights = cfg["amount_validation"]["status_weights"]
    if amt_info is None:
        missing_checks.append("Amount validation check was not executed.")
        amt_pts = amt_weights.get("MISSING_CHECK", 10)
        reasons.append(f"Amount verification check missing (+{amt_pts} pts)")
    else:
        amt_status = amt_info.get("status", "UNABLE_TO_DETERMINE")
        amt_pts = amt_weights.get(amt_status, 15)
        if amt_status == "MISMATCH":
            reasons.append(f"Critical amount mismatch between words and figures (+{amt_pts} pts): {amt_info.get('reason', '')}")
        elif amt_status == "UNABLE_TO_DETERMINE":
            missing_checks.append("Unable to determine amount match due to low OCR confidence or illegible wording.")
            reasons.append(f"Amount verification inconclusive (+{amt_pts} pts)")
        elif amt_status == "MATCH":
            reasons.append(f"Amount in figures matches legal words: Rs. {amt_info.get('numeric_normalized', 0):,.2f}")
    breakdown["amount_check"] = amt_pts
    total_score += amt_pts

    # 3. Payee RapidFuzz Verification (optional expected payee)
    payee_info = signals.get("payee_validation")
    payee_weights = cfg.get("payee_validation", {}).get(
        "weights", {"MATCH": 0, "PARTIAL_SUSPICIOUS": 20, "MISMATCH": 35, "NO_EXPECTED_PAYEE": 0, "UNABLE_TO_DETERMINE": 10}
    )
    payee_pts = 0
    if payee_info is not None:
        p_status = payee_info.get("status", "NO_EXPECTED_PAYEE")
        payee_pts = payee_weights.get(p_status, 0)
        if p_status in ("MISMATCH", "PARTIAL_SUSPICIOUS"):
            reasons.append(f"Payee verification flag (+{payee_pts} pts): {payee_info.get('reason', '')}")
        elif p_status == "UNABLE_TO_DETERMINE":
            missing_checks.append("Extracted payee was unreadable against expected payee.")
            reasons.append(f"Payee verification inconclusive (+{payee_pts} pts)")
        elif p_status == "MATCH":
            reasons.append(payee_info.get("reason", "Payee matches expected recipient."))
    breakdown["payee_check"] = payee_pts
    total_score += payee_pts

    # 4. Signature Verification
    sig_info = signals.get("signature_verification")
    sig_weights = cfg["signature_verification"]["weights"]
    if sig_info is None:
        missing_checks.append("Signature verification was not executed.")
        sig_pts = sig_weights.get("NO_REFERENCE_PROVIDED", 10)
        reasons.append(f"Signature verification missing (+{sig_pts} pts)")
    else:
        sig_status = sig_info.get("status", "UNABLE_TO_DETERMINE")
        sig_pts = sig_weights.get(sig_status, 15)
        if sig_status == "SUSPICIOUS_DIVERGENCE":
            reasons.append(f"Signature divergence: Score ({sig_info.get('similarity_score', 0):.2f}) below threshold (+{sig_pts} pts)")
        elif sig_status == "NO_REFERENCE_PROVIDED":
            missing_checks.append("No specimen reference signature on file for comparison.")
            reasons.append(f"Signature reference missing (+{sig_pts} pts)")
        elif sig_status == "UNABLE_TO_DETERMINE":
            missing_checks.append("Signature area unreadable or insufficient ink detected.")
            reasons.append(f"Signature verification inconclusive (+{sig_pts} pts)")
        elif sig_status == "PASS":
            reasons.append(f"Signature matches registered account specimen (similarity: {sig_info.get('similarity_score', 0):.2f})")
    breakdown["signature_check"] = sig_pts
    total_score += sig_pts

    # 5. Image Forensics
    forensics_info = signals.get("image_forensics")
    f_weights = cfg["image_forensics"]["weights"]
    forensics_pts = 0
    if forensics_info is None:
        missing_checks.append("Image forensics scan was not executed.")
        forensics_pts = 5
        reasons.append(f"Forensics scan missing (+{forensics_pts} pts)")
    else:
        flagged = forensics_info.get("flagged_regions", [])
        for flag in flagged:
            atype = flag.get("anomaly_type", "")
            if "ela" in atype:
                forensics_pts += f_weights.get("ela_high_variance", 20)
                reasons.append(f"Forensic indicator: JPEG compression level discrepancy on {flag.get('region')}")
            elif "copy_move" in atype:
                forensics_pts += f_weights.get("copy_move_match_found", 25)
                reasons.append("Forensic indicator: Duplicate cloned image patches detected (copy-move)")
            elif "noise" in atype:
                forensics_pts += f_weights.get("noise_variance_inconsistent", 15)
                reasons.append("Forensic indicator: Non-uniform sensor noise across background")
            elif "blur" in atype:
                forensics_pts += f_weights.get("edge_blur_discontinuity", f_weights.get("blur_or_edge_artifact", 10))
                reasons.append(f"Forensic indicator: Smudge / localized blur artifact on {flag.get('region')}")
            elif "patch_cnn" in atype:
                forensics_pts += f_weights.get("patch_cnn_tamper_detected", 25)
                reasons.append("Forensic indicator: Patch CNN detected localized tampering artifact (Grad-CAM highlighted)")

        max_f_cap = f_weights.get("max_forensics_cap", 45)
        forensics_pts = min(forensics_pts, max_f_cap)

        if not flagged:
            reasons.append("Forensics: No significant compression, copy-move, or noise anomalies detected.")

    breakdown["image_forensics"] = forensics_pts
    total_score += forensics_pts

    final_score = min(100, max(0, total_score))

    thresh = cfg["thresholds"]
    if final_score <= thresh["low_risk_max"]:
        risk_level = "LOW RISK"
        recommendation = "ROUTINE PROCESSING: All verification checks passed or within acceptable variance. Proceed with standard clearing workflow."
    elif final_score <= thresh["medium_risk_max"]:
        risk_level = "MEDIUM RISK"
        recommendation = "MANUAL REVIEW ADVISED: Secondary officer verification required. Inspect highlighted Grad-CAM/ELA crops and submit Approve or Reject decision."
    else:
        risk_level = "HIGH RISK"
        if is_non_cheque:
            recommendation = "REJECT / NON-CHEQUE INPUT: Uploaded or scanned image does not appear to be a valid CTS-2010 bank cheque leaf. Capture a clear, well-lit cheque image."
        else:
            recommendation = "IMMEDIATE SUPERVISOR ESCALATION: Severe discrepancy or forensic tampering indicators detected. Hold/Reject payment pending account holder confirmation."

    return {
        "risk_score": final_score,
        "risk_level": risk_level,
        "reasons": reasons,
        "missing_checks": missing_checks,
        "recommendation": recommendation,
        "breakdown": breakdown,
    }
