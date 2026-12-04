"""Shared 5-Stage Cheque Audit Pipeline Orchestrator.

Unifies preprocessing, 7-field detection/OCR, parallel triad verification
(Amount + Payee, Signature Biometrics, ELA + Patch CNN/Grad-CAM Forensics),
explainable risk fusion, normalized SQLite persistence, and ReportLab PDF generation.
"""

import time
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

import cv2
import numpy as np

from backend.amount_validation import validate_amounts
from backend.database import (
    DEFAULT_DB_PATH,
    get_latest_signature_embedding,
    save_check_audit,
)
from backend.field_detector import _get_ort_session
from backend.field_ocr import extract_fields, get_ocr_reader
from backend.image_forensics import detect_image_anomalies, get_patch_cnn
from backend.payee_validation import validate_payee
from backend.preprocessing import preprocess_image
from backend.report_generator import generate_report
from backend.risk_engine import build_risk_summary, log_audit_record
from backend.security import sha256_bytes
from backend.signature_similarity import (
    compare_signature,
    compare_signature_embedding,
    get_siamese_network,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
HEATMAPS_DIR = PROJECT_ROOT / "reports" / "heatmaps"


def warmup_models() -> None:
    """Pre-warms all local CPU models (preprocessing, ONNX detector, EasyOCR CRNN, Siamese, Forensics+CAM)."""
    try:
        cv2.ocl.setUseOpenCL(False)
        dummy_bgr = np.full((550, 1200, 3), 250, dtype=np.uint8)
        # Draw representative ink strokes/text so EasyOCR CRAFT + CRNN and Siamese fully warm up
        cv2.putText(dummy_bgr, "Aarav Sharma", (160, 155), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (20, 20, 40), 2)
        cv2.putText(dummy_bgr, "50000", (940, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (20, 20, 40), 2)
        cv2.line(dummy_bgr, (850, 400), (1050, 420), (15, 25, 80), 3)

        cleaned, _ = preprocess_image(dummy_bgr)
        ocr_res = extract_fields(cleaned, layout_key="layout_cts2010_a")
        _get_ort_session()
        get_siamese_network()
        get_patch_cnn()
        get_ocr_reader()
        sig_crop = ocr_res.get("signature_crop")
        if sig_crop is not None:
            dummy_emb = np.ones(128, dtype=np.float32)
            compare_signature_embedding(sig_crop, dummy_emb)
        detect_image_anomalies(cleaned, regions=ocr_res, ela_source=dummy_bgr)
    except Exception:
        pass


def _evaluate_cheque_document_presence(
    cleaned_bgr: np.ndarray,
    ocr_results: Dict[str, Any],
    amt_result: Dict[str, Any],
) -> Dict[str, Any]:
    """Verifies whether the uploaded/scanned image actually resembles a valid CTS-2010 cheque leaf."""
    import re

    fields = ocr_results.get("fields", {})
    core_keys = ("payee", "amount_numbers", "amount_words", "date", "micr_band")

    populated_fields = 0
    for key in core_keys:
        f_info = fields.get(key, {})
        txt = (f_info.get("text") or "").strip()
        conf = float(f_info.get("confidence") or 0.0)
        alnum_len = sum(ch.isalnum() for ch in txt)
        if alnum_len >= 2 and conf >= 0.25:
            populated_fields += 1

    # Structural CTS-2010 field proofs (distinguishes real cheques from screenshots, docs, photos)
    words_norm = amt_result.get("words_normalized")
    num_norm = amt_result.get("numeric_normalized")
    amt_num_conf = float(fields.get("amount_numbers", {}).get("confidence") or 0.0)
    amt_words_txt = (fields.get("amount_words", {}).get("text") or "").strip().lower()
    payee_txt = (fields.get("payee", {}).get("text") or "").strip()
    payee_conf = float(fields.get("payee", {}).get("confidence") or 0.0)
    date_txt = (fields.get("date", {}).get("text") or "").strip()
    micr_txt = (fields.get("micr_band", {}).get("text") or "").strip()

    has_words_amount = words_norm is not None and float(words_norm) > 0
    has_numeric_amount = num_norm is not None and float(num_norm) > 0 and amt_num_conf >= 0.25

    # MICR band at bottom of a real CTS-2010 cheque is predominantly digits (>= 6 digits, >= 55% numeric)
    micr_digits = sum(ch.isdigit() for ch in micr_txt)
    micr_alnum = sum(ch.isalnum() for ch in micr_txt)
    has_micr_digits = micr_digits >= 6 and (micr_digits / max(micr_alnum, 1)) >= 0.55

    # Date field in top-right box has >= 4 digits (e.g. DD/MM/YYYY or DDMMYYYY)
    date_digits = sum(ch.isdigit() for ch in date_txt)
    has_date_pattern = date_digits >= 4 and bool(re.search(r"\d{2}[/\-\.\s]?\d{2}[/\-\.\s]?\d{2,4}|\d{6,8}", date_txt))

    # Payee field has >= 3 alphabetic chars with decent confidence
    has_payee_text = sum(ch.isalpha() for ch in payee_txt) >= 3 and payee_conf >= 0.30

    # Currency word cue (even if partially occluded/tampered)
    currency_cues = ("thousand", "hundred", "lakh", "crore", "rupee", "only", "paise")
    has_currency_cue = any(w in amt_words_txt for w in currency_cues)

    gray = cv2.cvtColor(cleaned_bgr, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(cleaned_bgr, cv2.COLOR_BGR2HSV)
    mean_brightness = float(np.mean(gray))
    bright_pixel_ratio = float(np.mean(gray > 145))
    mean_saturation = float(np.mean(hsv[:, :, 1]))

    # Natural photos, dark rooms, colorful posters, dark-mode UI screenshots fail paper appearance
    is_non_paper_scene = (bright_pixel_ratio < 0.45) or (mean_saturation > 68.0) or (mean_brightness < 115.0)

    # Count distinct CTS-2010 structural cheque proofs
    strong_cheque_proofs = sum([
        has_words_amount or has_currency_cue,
        has_micr_digits,
        has_numeric_amount,
        has_date_pattern,
    ])

    # Hard Non-Cheque Gate:
    # 1. No readable fields at all
    # 2. Non-paper natural/dark/colorful scene without strong multi-field cheque proof (words/MICR)
    # 3. Bright non-cheque screenshot/document/photo lacking BOTH currency words AND MICR digits
    #    unless all 3 of (numeric amount + cheque date + payee) are cleanly present
    lacks_core_cheque_markers = (not has_words_amount and not has_currency_cue and not has_micr_digits) and not (
        has_numeric_amount and has_date_pattern and has_payee_text
    )

    if (
        populated_fields == 0
        or (is_non_paper_scene and not ((has_words_amount or has_currency_cue) and has_micr_digits))
        or lacks_core_cheque_markers
        or strong_cheque_proofs == 0
    ):
        return {
            "status": "NOT_A_CHEQUE",
            "populated_fields": populated_fields,
            "strong_cheque_proofs": strong_cheque_proofs,
            "mean_brightness": round(mean_brightness, 1),
            "bright_pixel_ratio": round(bright_pixel_ratio, 3),
            "mean_saturation": round(mean_saturation, 1),
            "reason": (
                f"Input is not a valid CTS-2010 bank cheque leaf "
                f"(cheque proofs={strong_cheque_proofs}/4, fields={populated_fields}/5, "
                f"MICR={'yes' if has_micr_digits else 'no'}, currency_words={'yes' if (has_words_amount or has_currency_cue) else 'no'}, "
                f"brightness={mean_brightness:.0f}, saturation={mean_saturation:.0f})."
            ),
        }

    if populated_fields <= 1 and strong_cheque_proofs <= 1:
        return {
            "status": "UNREADABLE_DOCUMENT",
            "populated_fields": populated_fields,
            "strong_cheque_proofs": strong_cheque_proofs,
            "mean_brightness": round(mean_brightness, 1),
            "bright_pixel_ratio": round(bright_pixel_ratio, 3),
            "mean_saturation": round(mean_saturation, 1),
            "reason": (
                f"Insufficient CTS-2010 cheque structure ({populated_fields}/5 fields, {strong_cheque_proofs}/4 cheque proofs) — "
                f"document authenticity cannot be confirmed."
            ),
        }

    return {
        "status": "CHEQUE_DETECTED",
        "populated_fields": populated_fields,
        "strong_cheque_proofs": strong_cheque_proofs,
        "mean_brightness": round(mean_brightness, 1),
        "bright_pixel_ratio": round(bright_pixel_ratio, 3),
        "mean_saturation": round(mean_saturation, 1),
        "reason": f"Valid CTS-2010 cheque structure detected ({populated_fields}/5 fields, {strong_cheque_proofs}/4 proofs).",
    }


def run_cheque_audit(
    image_bgr: np.ndarray,
    raw_bytes: Optional[bytes] = None,
    cheque_id: Optional[str] = None,
    account_id: Optional[str] = None,
    expected_payee: Optional[str] = None,
    expected_amount: Optional[float] = None,
    layout_key: str = "layout_cts2010_a",
    reference_crop: Optional[np.ndarray] = None,
    submitted_by: str = "auditor",
    db_path: Path = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    """Executes the complete end-to-end cheque audit pipeline on CPU."""
    t_start = time.perf_counter()

    if raw_bytes is None:
        ok, buf = cv2.imencode(".png", image_bgr)
        raw_bytes = buf.tobytes() if ok else image_bgr.tobytes()
    image_hash = sha256_bytes(raw_bytes)
    check_uuid = cheque_id or str(uuid.uuid4())

    # Stage 1: Preprocessing & Hygiene
    cleaned_bgr, preproc_meta = preprocess_image(image_bgr)
    val_info = preproc_meta["validation"]
    if not val_info["is_valid"]:
        return {
            "status": "REJECTED_INPUT",
            "validation": val_info,
            "message": val_info.get("error", "Input failed banking clearing hygiene."),
        }

    # Stage 2: 7-Field Detection & Offline OCR
    ocr_results = extract_fields(cleaned_bgr, layout_key=layout_key)
    fields = ocr_results["fields"]

    # Stage 3: Parallel Triad Checks
    num_text = fields.get("amount_numbers", {}).get("text", "")
    words_text = fields.get("amount_words", {}).get("text", "")
    payee_text = fields.get("payee", {}).get("text", "")
    sig_crop = ocr_results.get("signature_crop")

    def _run_text_integrity():
        amt = validate_amounts(
            numeric_input=num_text,
            words_input=words_text,
            ocr_confidence=ocr_results.get("overall_confidence", 0.8),
            expected_amount=expected_amount,
        )
        pay = validate_payee(extracted_payee=payee_text, expected_payee=expected_payee)
        return amt, pay

    def _run_signature_check():
        if reference_crop is not None:
            return compare_signature(sig_crop, reference_crop, method="combined")
        if account_id:
            enrolled = get_latest_signature_embedding(account_id=account_id, db_path=db_path)
            if enrolled is not None:
                return compare_signature_embedding(sig_crop, enrolled["embedding"])
        return compare_signature(sig_crop, None, method="combined")

    def _run_forensics():
        ela_src = (
            image_bgr
            if (not preproc_meta.get("perspective_corrected") and abs(preproc_meta.get("skew_angle", 0.0)) < 0.2)
            else None
        )
        return detect_image_anomalies(cleaned_bgr, regions=ocr_results, ela_source=ela_src)

    # Execute Stage 3 branches directly on warmed thread (~0.13s total; avoids worker thread re-init)
    amt_result, payee_result = _run_text_integrity()
    sig_result = _run_signature_check()
    forensic_result = _run_forensics()
    doc_check = _evaluate_cheque_document_presence(cleaned_bgr, ocr_results, amt_result)

    # Stage 4: Risk Fusion
    signals = {
        "input_validation": {
            "is_valid": val_info["is_valid"],
            "skew_angle": preproc_meta.get("skew_angle", 0.0),
        },
        "document_check": doc_check,
        "amount_validation": amt_result,
        "payee_validation": payee_result,
        "signature_verification": sig_result,
        "image_forensics": forensic_result,
    }
    risk_summary = build_risk_summary(signals)
    breakdown = risk_summary["breakdown"]

    # Save Heatmap Overlay to disk
    HEATMAPS_DIR.mkdir(parents=True, exist_ok=True)
    safe_cid = "".join(c if c.isalnum() or c in "-_" else "_" for c in check_uuid)
    heatmap_filename = f"heatmap_{safe_cid}_{uuid.uuid4().hex[:8]}.jpg"
    heatmap_file = HEATMAPS_DIR / heatmap_filename
    cv2.imwrite(str(heatmap_file), forensic_result["heatmap_overlay"], [int(cv2.IMWRITE_JPEG_QUALITY), 85])

    # Generate ReportLab PDF
    audit_payload = {
        "cheque_id": check_uuid,
        "layout_used": layout_key,
        "extracted_fields": ocr_results,
        "amount_validation": amt_result,
        "payee_validation": payee_result,
        "signature_verification": sig_result,
        "image_forensics": forensic_result,
        "risk_summary": risk_summary,
    }
    pdf_path = generate_report(audit_payload)
    pdf_filename = Path(pdf_path).name

    # Stage 5: Persist to 5-table SQLite + legacy table
    branch_scores = {
        "amount_score": float(breakdown.get("amount_check", 0)),
        "payee_score": float(breakdown.get("payee_check", 0)),
        "sig_score": float(breakdown.get("signature_check", 0)),
        "tamper_score": float(breakdown.get("image_forensics", 0)),
    }
    db_saved = save_check_audit(
        check_id=check_uuid,
        account_id=account_id,
        layout_used=layout_key,
        image_hash=image_hash,
        expected_payee=expected_payee,
        expected_amount=expected_amount,
        submitted_by=submitted_by,
        extracted_fields=ocr_results,
        risk_summary=risk_summary,
        branch_scores=branch_scores,
        heatmap_path=str(heatmap_file),
        report_path=str(pdf_path),
        db_path=db_path,
    )
    legacy_id = log_audit_record(
        cheque_id=check_uuid,
        layout_used=layout_key,
        payee=payee_text or "Unknown",
        amount=amt_result.get("numeric_normalized"),
        risk_summary=risk_summary,
        signals=signals,
        db_path=db_path,
    )

    elapsed_s = round(time.perf_counter() - t_start, 3)

    return {
        "status": "SUCCESS",
        "check_id": db_saved["check_id"],
        "audit_id": db_saved["audit_id"],
        "record_id": legacy_id,
        "image_hash": image_hash,
        "latency_seconds": elapsed_s,
        "layout_used": layout_key,
        "detector_source": ocr_results.get("detector_source", "layout_template"),
        "cleaned_bgr": cleaned_bgr,
        "preproc_meta": preproc_meta,
        "ocr_results": ocr_results,
        "amount_result": amt_result,
        "payee_result": payee_result,
        "sig_result": sig_result,
        "forensic_result": forensic_result,
        "risk_summary": risk_summary,
        "heatmap_filename": heatmap_filename,
        "heatmap_url": f"/api/heatmaps/{heatmap_filename}",
        "pdf_path": pdf_path,
        "pdf_filename": pdf_filename,
        "pdf_download_url": f"/api/download-report/{pdf_filename}",
    }
