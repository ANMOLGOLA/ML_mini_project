"""FastAPI Backend Server for National Cheque Truncation & Forensic Audit Portal.
Serves REST API endpoints for cheque processing, forensic analysis, and historical ledger.
"""

import base64
import json
import sys
from functools import lru_cache
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import yaml
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Universal import resolution
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.preprocessing import preprocess_image
from backend.field_ocr import extract_fields, crop_region
from backend.amount_validation import validate_amounts
from backend.signature_similarity import compare_signature
from backend.image_forensics import detect_image_anomalies
from backend.risk_engine import (
    build_risk_summary,
    log_audit_record,
    fetch_audit_records,
    update_audit_report_path,
    update_officer_decision,
)
from backend.report_generator import generate_report

app = FastAPI(
    title="National Cheque Truncation System (CTS-2010) Audit API",
    description="Government of India & RBI Electronic Cheque Clearing Engine",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PORTAL_DIR = PROJECT_ROOT / "frontend" / "react-portal" / "dist"
PORTAL_DIR.mkdir(parents=True, exist_ok=True)

# Mount static assets from the React build if present
REACT_ASSETS = PORTAL_DIR / "assets"
if REACT_ASSETS.exists():
    app.mount("/assets", StaticFiles(directory=str(REACT_ASSETS)), name="assets")


def ndarray_to_base64_jpeg(arr: np.ndarray, quality: int = 85) -> str:
    """Encodes OpenCV BGR image array to Base64 JPEG string."""
    if arr is None or arr.size == 0:
        return ""
    success, buffer = cv2.imencode(".jpg", arr, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not success:
        return ""
    return "data:image/jpeg;base64," + base64.b64encode(buffer).decode("utf-8")


@app.get("/", response_class=HTMLResponse)
async def serve_portal():
    """Serves the authentic National CTS Government Portal web interface."""
    index_file = PORTAL_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Portal template not found.")
    return HTMLResponse(content=index_file.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _load_sample_summaries(manifest_mtime: float) -> tuple:
    """Caches parsed synthetic dataset manifest summaries keyed by file mtime."""
    manifest_path = PROJECT_ROOT / "data_synthetic" / "dataset_manifest.json"
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return tuple(
        {
            "cheque_id": s["cheque_id"],
            "variant": s["variant"],
            "layout": s.get("layout", "layout_cts2010_a"),
            "split": s.get("split", "test"),
            "is_tampered": s.get("is_tampered", False),
        }
        for s in data.get("samples", [])
    )


@app.get("/api/samples")
async def get_synthetic_samples():
    """Returns pre-generated CTS-2010 synthetic samples with metadata."""
    manifest_path = PROJECT_ROOT / "data_synthetic" / "dataset_manifest.json"
    if not manifest_path.exists():
        return {"samples": []}
    return {"samples": list(_load_sample_summaries(manifest_path.stat().st_mtime))}


@app.get("/api/sample-image/{cheque_id}/{variant}")
async def get_sample_image(cheque_id: str, variant: str):
    """Fetches sample image base64 data by cheque ID and variant."""
    data_dir = PROJECT_ROOT / "data_synthetic"
    if variant == "clean":
        img_name = f"{cheque_id}_clean.png"
    else:
        img_name = f"{cheque_id}_tamper_{variant}.png"

    img_path = data_dir / img_name
    if not img_path.exists():
        raise HTTPException(status_code=404, detail="Sample image not found.")

    bgr = cv2.imread(str(img_path))
    return {
        "cheque_id": cheque_id,
        "variant": variant,
        "image_data": ndarray_to_base64_jpeg(bgr, quality=90),
    }


def _extract_reference_signature_from_clean_sample(sample_id: str, layout_key: str) -> Optional[np.ndarray]:
    """Loads the genuine clean specimen signature ROI from the bank vault sample."""
    clean_path = PROJECT_ROOT / "data_synthetic" / f"{sample_id}_clean.png"
    if not clean_path.exists():
        return None
    clean_bgr = cv2.imread(str(clean_path))
    if clean_bgr is None or clean_bgr.size == 0:
        return None
    layouts_file = PROJECT_ROOT / "config" / "layouts.yaml"
    if not layouts_file.exists():
        return None
    with open(layouts_file, "r", encoding="utf-8") as f:
        layouts = yaml.safe_load(f).get("layouts", {})
    active_layout = layouts.get(layout_key) or layouts.get("layout_cts2010_a")
    if not active_layout:
        return None
    sig_bounds = active_layout.get("regions", {}).get("signature")
    if not sig_bounds:
        return None
    sig_crop, _ = crop_region(clean_bgr, sig_bounds)
    return sig_crop


@app.post("/api/audit")
async def process_cheque_audit(
    file: Optional[UploadFile] = File(None),
    reference_signature: Optional[UploadFile] = File(None),
    cheque_id: str = Form("MANUAL_SCAN"),
    layout_key: str = Form("layout_cts2010_a"),
    bank_name: str = Form("State Bank of India"),
    sample_id: Optional[str] = Form(None),
    sample_variant: Optional[str] = Form(None),
):
    """Master audit endpoint executing the full 5-stage verification pipeline."""
    # 1. Acquire Image
    if file is not None:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        original_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        active_id = Path(file.filename).stem if file.filename else "MANUAL_UPLOAD"
    elif sample_id and sample_variant:
        data_dir = PROJECT_ROOT / "data_synthetic"
        norm_variant = sample_variant.removeprefix("tamper_")
        filename = f"{sample_id}_clean.png" if norm_variant == "clean" else f"{sample_id}_tamper_{norm_variant}.png"
        img_path = data_dir / filename
        if not img_path.exists():
            raise HTTPException(status_code=404, detail=f"Synthetic sample file not found: {filename}")
        original_bgr = cv2.imread(str(img_path))
        active_id = sample_id
    else:
        raise HTTPException(status_code=400, detail="No image file or sample specified.")

    if original_bgr is None or original_bgr.size == 0:
        raise HTTPException(status_code=400, detail="Image could not be decoded.")

    # 2. Stage 1: Preprocessing & Hygiene
    cleaned_bgr, preproc_meta = preprocess_image(original_bgr)
    val_info = preproc_meta["validation"]

    if not val_info["is_valid"]:
        return JSONResponse(status_code=422, content={
            "status": "REJECTED_INPUT",
            "validation": val_info,
            "message": val_info.get("error", "Input failed banking clearing hygiene."),
        })

    # 3. Stage 2: Field Extraction & OCR
    ocr_results = extract_fields(cleaned_bgr, layout_key=layout_key)
    fields = ocr_results["fields"]

    # 4. Stage 3: Triad Autonomous Checks
    # Check 1: Amount Validation
    num_text = fields.get("amount_numbers", {}).get("text", "")
    words_text = fields.get("amount_words", {}).get("text", "")
    amt_result = validate_amounts(
        numeric_input=num_text,
        words_input=words_text,
        ocr_confidence=ocr_results.get("overall_confidence", 0.8),
    )

    # Check 2: Real Signature Similarity (Uploaded Specimen > Bank Vault Clean Sample > Honest Abstention)
    sig_crop = ocr_results.get("signature_crop")
    ref_specimen = None
    if reference_signature is not None:
        ref_bytes = await reference_signature.read()
        if ref_bytes:
            ref_arr = np.frombuffer(ref_bytes, np.uint8)
            ref_specimen = cv2.imdecode(ref_arr, cv2.IMREAD_COLOR)
    elif sample_id and sample_variant:
        ref_specimen = _extract_reference_signature_from_clean_sample(sample_id, layout_key)

    sig_result = compare_signature(sig_crop, ref_specimen, method="combined")

    # Check 3: Digital Image Forensics
    forensic_result = detect_image_anomalies(cleaned_bgr, regions=ocr_results)

    # 5. Stage 4: Risk Engine Synthesis
    signals = {
        "input_validation": {"is_valid": val_info["is_valid"], "skew_angle": preproc_meta.get("skew_angle", 0.0)},
        "amount_validation": amt_result,
        "signature_verification": sig_result,
        "image_forensics": forensic_result,
    }
    risk_summary = build_risk_summary(signals)

    # 6. Stage 5: SQLite Logging & ReportLab PDF Compilation
    record_id = log_audit_record(
        cheque_id=active_id,
        layout_used=layout_key,
        payee=fields.get("payee", {}).get("text", "Unknown"),
        amount=amt_result.get("numeric_normalized"),
        risk_summary=risk_summary,
        signals=signals,
        bank_name=bank_name,
    )

    audit_payload = {
        "cheque_id": active_id,
        "layout_used": layout_key,
        "extracted_fields": ocr_results,
        "amount_validation": amt_result,
        "signature_verification": sig_result,
        "image_forensics": forensic_result,
        "risk_summary": risk_summary,
    }
    pdf_path = generate_report(audit_payload)
    pdf_filename = Path(pdf_path).name
    update_audit_report_path(record_id, pdf_filename)

    # 7. Package Base64 visual crops for frontend display
    crops_base64 = {}
    for f_name, f_data in fields.items():
        if "crop" in f_data and f_data["crop"] is not None:
            crops_base64[f_name] = ndarray_to_base64_jpeg(f_data["crop"], quality=85)

    if sig_crop is not None:
        crops_base64["signature"] = ndarray_to_base64_jpeg(sig_crop, quality=85)

    response_data = {
        "status": "SUCCESS",
        "record_id": record_id,
        "cheque_id": active_id,
        "layout_used": layout_key,
        "preprocessing": {
            "validation": val_info,
            "skew_angle": preproc_meta.get("skew_angle", 0.0),
            "applied_steps": preproc_meta.get("applied_steps", []),
        },
        "fields": {
            "payee": {"text": fields.get("payee", {}).get("text", ""), "confidence": fields.get("payee", {}).get("confidence", 0.0)},
            "amount_numbers": {"text": fields.get("amount_numbers", {}).get("text", ""), "confidence": fields.get("amount_numbers", {}).get("confidence", 0.0)},
            "amount_words": {"text": fields.get("amount_words", {}).get("text", ""), "confidence": fields.get("amount_words", {}).get("confidence", 0.0)},
            "date": {"text": fields.get("date", {}).get("text", ""), "confidence": fields.get("date", {}).get("confidence", 0.0)},
        },
        "triad_checks": {
            "amount_check": amt_result,
            "signature_check": sig_result,
            "forensics_check": {
                "anomaly_score": forensic_result["anomaly_score"],
                "summary": forensic_result["summary"],
                "metrics": forensic_result["metrics"],
                "flagged_regions": forensic_result["flagged_regions"],
            },
        },
        "risk_assessment": risk_summary,
        "visual_assets": {
            "original_cheque": ndarray_to_base64_jpeg(cleaned_bgr, quality=85),
            "heatmap_overlay": ndarray_to_base64_jpeg(forensic_result["heatmap_overlay"], quality=85),
            "crops": crops_base64,
        },
        "pdf_download_url": f"/api/download-report/{pdf_filename}",
    }

    return response_data


@app.get("/api/download-report/{filename}")
async def download_report(filename: str):
    """Serves the generated compliance PDF report."""
    safe_name = Path(filename).name
    reports_dir = PROJECT_ROOT / "reports"
    pdf_path = reports_dir / safe_name
    if not pdf_path.exists() or pdf_path.suffix.lower() != ".pdf":
        raise HTTPException(status_code=404, detail="Requested PDF report does not exist.")
    return FileResponse(
        str(pdf_path),
        media_type="application/pdf",
        filename=safe_name,
    )


class OfficerDecisionPayload(BaseModel):
    decision: str
    officer_name: str = "Off. R. Sen"


@app.get("/api/ledger")
async def get_audit_ledger(limit: int = 50):
    """Fetches historical audit records from SQLite."""
    records = fetch_audit_records(limit=limit)
    return {"records": records}


@app.post("/api/ledger/{record_id}/decision")
async def stamp_officer_decision(record_id: int, payload: OfficerDecisionPayload):
    """Persists a clearing officer's Approve/Hold/Reject stamp into SQLite."""
    try:
        updated = update_officer_decision(
            record_id=record_id,
            decision=payload.decision,
            officer_name=payload.officer_name,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if not updated:
        raise HTTPException(status_code=404, detail=f"Audit record #{record_id} not found.")

    return {
        "status": "SUCCESS",
        "record_id": record_id,
        "officer_decision": payload.decision.strip().upper(),
        "officer_name": payload.officer_name.strip(),
    }


if __name__ == "__main__":
    import uvicorn
    print("Starting National Cheque Truncation Portal API on http://localhost:8000...")
    uvicorn.run("backend.api:app", host="0.0.0.0", port=8000, reload=True)
