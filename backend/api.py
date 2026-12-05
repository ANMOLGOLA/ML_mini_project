"""FastAPI Backend Server for National Cheque Truncation & Forensic Audit Portal.

Implements all 5 core REST contracts + RBAC Auth + Health/Thresholds:
- POST /api/auth/token                (Local JWT token issuance for Auditor/Admin)
- POST /api/signatures/enroll         (Admin: encrypt & enroll Siamese embedding)
- POST /api/audit                     (Auditor/Admin: 5-stage audit -> check_id, risk, reasons, heatmap_url)
- GET  /api/checks/{id}               (Auditor/Admin: full stored Check + ExtractedField + AuditResult)
- POST /api/checks/{id}/review        (Auditor/Admin: record approve/reject/hold reviewer_decision)
- GET  /api/log                       (Auditor/Admin: paginated audit trail)
- GET  /api/ledger                    (Alias formatted for React LedgerPage)
- GET/PUT /api/thresholds             (Admin: view/tune risk thresholds)
"""

import base64
import json
import sys
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Optional

import cv2
import numpy as np
import yaml
from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.data_generator import build_full_dataset
from backend.database import (
    DEFAULT_DB_PATH,
    enroll_signature_reference,
    fetch_paginated_log,
    get_account_details,
    get_check_record,
    init_database,
    list_enrolled_accounts,
    update_reviewer_decision,
)
from backend.field_detector import load_layout_regions
from backend.field_ocr import crop_region
from backend.pipeline import HEATMAPS_DIR, run_cheque_audit, warmup_models
from backend.risk_engine import (
    fetch_audit_records,
    load_risk_config,
    update_audit_report_path,
    update_officer_decision,
    update_risk_thresholds,
)
from backend.security import (
    MAX_UPLOAD_BYTES,
    authenticate_demo_user,
    require_role,
)
from backend.signature_similarity import extract_signature_embedding


def _seed_demo_cbs_accounts() -> None:
    """Idempotently seeds 10 synthetic CBS bank accounts with enrolled Siamese signature embeddings."""
    try:
        existing = list_enrolled_accounts(DEFAULT_DB_PATH)
        if len(existing) >= 10:
            return
        manifest_path = PROJECT_ROOT / "data_synthetic" / "dataset_manifest.json"
        if not manifest_path.exists():
            return
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        clean_samples = sorted(
            [s for s in manifest.get("samples", []) if s.get("variant") == "clean"],
            key=lambda s: s.get("cheque_id", ""),
        )[:10]
        bank_catalog = [
            ("State Bank of India", "New Delhi Main (00691)", "SBIN0000691", "SBIN"),
            ("Punjab National Bank", "Connaught Place (00420)", "PUNB0004200", "PUNB"),
            ("HDFC Bank", "Mumbai Fort (00060)", "HDFC0000060", "HDFC"),
            ("ICICI Bank", "Bandra Kurla Complex (00555)", "ICIC0000555", "ICIC"),
        ]
        for idx, sample in enumerate(clean_samples, start=1):
            cid = sample.get("cheque_id", f"CHK_{idx:04d}")
            layout_key = sample.get("layout", "layout_cts2010_a")
            bank_name, branch_name, ifsc, prefix = bank_catalog[(idx - 1) % len(bank_catalog)]
            acc_id = f"{prefix}00010{idx:02d}"
            if get_account_details(acc_id, DEFAULT_DB_PATH) is not None:
                continue
            meta_file = PROJECT_ROOT / "data_synthetic" / f"{cid}_clean.json"
            holder = f"Synthetic Holder {idx}"
            if meta_file.exists():
                try:
                    m = json.loads(meta_file.read_text(encoding="utf-8"))
                    holder = m.get("payee") or m.get("account_holder") or holder
                except Exception:
                    pass
            sig_crop = _extract_reference_signature_from_clean_sample(cid, layout_key)
            if sig_crop is None:
                continue
            emb = extract_signature_embedding(sig_crop)
            if emb is None:
                continue
            preview = ndarray_to_base64_jpeg(sig_crop, quality=80)
            enroll_signature_reference(
                account_id=acc_id,
                holder_name=holder,
                embedding=emb,
                enrolled_by="cbs_seed",
                bank_code=bank_name,
                branch_name=branch_name,
                ifsc_code=ifsc,
                account_type="Current" if idx % 3 == 0 else "Savings",
                account_status="ACTIVE",
                specimen_preview=preview,
                db_path=DEFAULT_DB_PATH,
            )
    except Exception:
        pass


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_database(DEFAULT_DB_PATH)
    sample_check = PROJECT_ROOT / "data_synthetic" / "CHK_0001_clean.png"
    if not sample_check.exists():
        build_full_dataset(num_clean=30, output_dir=str(PROJECT_ROOT / "data_synthetic"))
    warmup_models()
    _seed_demo_cbs_accounts()
    yield

app = FastAPI(
    title="National Cheque Truncation System (CTS-2010) Audit API",
    description="100% Local CPU-Only Autonomous Cheque Forgery & Payee Discrepancy Engine",
    version="2.0.0",
    lifespan=lifespan,
)

# Allow explicit local dashboard origins + Vercel production/preview frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

PORTAL_DIR = PROJECT_ROOT / "frontend" / "react-portal" / "dist"
PORTAL_DIR.mkdir(parents=True, exist_ok=True)
for _sub in ("assets", "images", "icons"):
    _sub_dir = PORTAL_DIR / _sub
    if _sub_dir.exists():
        app.mount(f"/{_sub}", StaticFiles(directory=str(_sub_dir)), name=_sub)


@app.get("/manifest.webmanifest")
async def serve_manifest():
    f = PORTAL_DIR / "manifest.webmanifest"
    if not f.exists():
        raise HTTPException(status_code=404, detail="Manifest not found")
    return FileResponse(str(f), media_type="application/manifest+json")


@app.get("/sw.js")
async def serve_service_worker():
    f = PORTAL_DIR / "sw.js"
    if not f.exists():
        raise HTTPException(status_code=404, detail="Service worker not found")
    return FileResponse(
        str(f),
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate", "Service-Worker-Allowed": "/"},
    )


@app.get("/emblem.svg")
async def serve_emblem():
    f = PORTAL_DIR / "emblem.svg"
    if not f.exists():
        raise HTTPException(status_code=404, detail="Emblem not found")
    return FileResponse(str(f), media_type="image/svg+xml")


class AuthRequest(BaseModel):
    username: str
    password: str


class ReviewRequest(BaseModel):
    decision: str  # "approve" | "reject" | "hold"
    notes: Optional[str] = None


class ThresholdUpdateRequest(BaseModel):
    low_risk_max: int
    medium_risk_max: int


def ndarray_to_base64_jpeg(arr: np.ndarray, quality: int = 85) -> str:
    """Encodes OpenCV BGR image array to Base64 JPEG data URL."""
    if arr is None or arr.size == 0:
        return ""
    success, buffer = cv2.imencode(".jpg", arr, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not success:
        return ""
    return "data:image/jpeg;base64," + base64.b64encode(buffer).decode("utf-8")


@app.get("/", response_class=HTMLResponse)
async def serve_portal():
    index_file = PORTAL_DIR / "index.html"
    if not index_file.exists():
        return HTMLResponse(
            content="<h1>CTS-2010 Cheque Audit Engine API Online</h1><p>See <a href='/docs'>/docs</a></p>"
        )
    return HTMLResponse(content=index_file.read_text(encoding="utf-8"))


@app.post("/api/auth/token")
async def login_for_access_token(body: AuthRequest):
    """Issues a local JWT token for demo Auditor or Admin accounts."""
    auth_res = authenticate_demo_user(body.username, body.password)
    if auth_res is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )
    return auth_res


@lru_cache(maxsize=1)
def _load_sample_summaries(manifest_mtime: float) -> tuple:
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
    manifest_path = PROJECT_ROOT / "data_synthetic" / "dataset_manifest.json"
    if not manifest_path.exists():
        return {"samples": []}
    return {"samples": list(_load_sample_summaries(manifest_path.stat().st_mtime))}


@app.get("/api/sample-image/{cheque_id}/{variant}")
async def get_sample_image(cheque_id: str, variant: str):
    data_dir = PROJECT_ROOT / "data_synthetic"
    img_name = f"{cheque_id}_clean.png" if variant == "clean" else f"{cheque_id}_tamper_{variant}.png"
    img_path = data_dir / img_name
    if not img_path.exists():
        raise HTTPException(status_code=404, detail="Sample image not found.")
    bgr = cv2.imread(str(img_path))
    return {
        "cheque_id": cheque_id,
        "variant": variant,
        "image_data": ndarray_to_base64_jpeg(bgr, quality=90),
    }


@app.post("/api/signatures/enroll", status_code=status.HTTP_201_CREATED)
async def enroll_signature(
    account_id: str = Form(...),
    holder_name: str = Form("Account Holder"),
    bank_code: str = Form("State Bank of India"),
    branch_name: str = Form("New Delhi Main (00691)"),
    ifsc_code: str = Form("SBIN0000691"),
    account_type: str = Form("Savings"),
    file: UploadFile = File(...),
    user: Dict[str, Any] = Depends(require_role("admin")),
):
    """Admin-only: Enrolls a customer account + specimen signature as an encrypted 128-d Siamese embedding."""
    contents = await file.read()
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Signature image exceeds 10 MB upload limit.")
    nparr = np.frombuffer(contents, np.uint8)
    bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if bgr is None or bgr.size == 0:
        raise HTTPException(status_code=400, detail="Signature image could not be decoded.")

    emb = extract_signature_embedding(bgr)
    if emb is None:
        raise HTTPException(status_code=422, detail="Insufficient ink strokes detected in specimen signature.")

    # Compact preview thumbnail for clearing officer visual confirmation (max 320px wide)
    ph, pw = bgr.shape[:2]
    if pw > 320:
        thumb = cv2.resize(bgr, (320, max(1, int(ph * 320 / pw))), interpolation=cv2.INTER_AREA)
    else:
        thumb = bgr
    preview_b64 = ndarray_to_base64_jpeg(thumb, quality=80)

    rec = enroll_signature_reference(
        account_id=account_id.strip().upper(),
        holder_name=holder_name.strip(),
        embedding=emb,
        enrolled_by=user.get("sub", "admin"),
        bank_code=bank_code.strip(),
        branch_name=branch_name.strip(),
        ifsc_code=ifsc_code.strip().upper(),
        account_type=account_type.strip(),
        account_status="ACTIVE",
        specimen_preview=preview_b64,
        db_path=DEFAULT_DB_PATH,
    )
    return {
        "status": "ENROLLED",
        "ref_id": rec["ref_id"],
        "account_id": rec["account_id"],
        "holder_name": rec["holder_name"],
        "bank_code": rec["bank_code"],
        "branch_name": rec["branch_name"],
        "ifsc_code": rec["ifsc_code"],
        "account_type": rec["account_type"],
        "account_status": rec["account_status"],
        "specimen_preview": rec["specimen_preview"],
        "embedding_sha256": rec["embedding_sha256"],
        "created_at": rec["created_at"],
    }


@app.get("/api/accounts")
async def get_accounts(user: Dict[str, Any] = Depends(require_role("auditor", "admin"))):
    return {"accounts": list_enrolled_accounts(DEFAULT_DB_PATH)}


@app.get("/api/accounts/{account_id}")
async def lookup_account(
    account_id: str,
    user: Dict[str, Any] = Depends(require_role("auditor", "admin")),
):
    """CBS Account Lookup: Returns customer KYC details and registered specimen preview."""
    acc = get_account_details(account_id, DEFAULT_DB_PATH)
    if acc is None:
        raise HTTPException(status_code=404, detail=f"Account '{account_id}' not found in CBS vault.")
    return acc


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
    if sig_crop is not None and sig_crop.shape[0] > 40:
        sig_crop = sig_crop[:max(30, int(sig_crop.shape[0] * 0.78)), :].copy()
    return sig_crop


@app.post("/api/audit")
async def process_cheque_audit(
    file: Optional[UploadFile] = File(None),
    reference_signature: Optional[UploadFile] = File(None),
    cheque_id: Optional[str] = Form(None),
    account_id: Optional[str] = Form(None),
    expected_payee: Optional[str] = Form(None),
    expected_amount: Optional[float] = Form(None),
    layout_key: str = Form("layout_cts2010_a"),
    bank_name: str = Form("State Bank of India"),
    sample_id: Optional[str] = Form(None),
    sample_variant: Optional[str] = Form(None),
    user: Dict[str, Any] = Depends(require_role("auditor", "admin")),
):
    """Executes the full 5-stage local CPU cheque audit and persists results."""
    # Validate layout_key gracefully before image processing
    try:
        load_layout_regions(layout_key=layout_key)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    raw_bytes: Optional[bytes] = None
    if file is not None:
        raw_bytes = await file.read()
        if len(raw_bytes) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Uploaded cheque image exceeds 10 MB limit.")
        nparr = np.frombuffer(raw_bytes, np.uint8)
        original_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        active_id = cheque_id or (Path(file.filename).stem if file.filename else None)
    elif sample_id and sample_variant:
        data_dir = PROJECT_ROOT / "data_synthetic"
        norm_variant = sample_variant.removeprefix("tamper_")
        filename = f"{sample_id}_clean.png" if norm_variant == "clean" else f"{sample_id}_tamper_{norm_variant}.png"
        img_path = data_dir / filename
        if not img_path.exists():
            raise HTTPException(status_code=404, detail=f"Synthetic sample file not found: {filename}")
        raw_bytes = img_path.read_bytes()
        original_bgr = cv2.imread(str(img_path))
        active_id = cheque_id or f"{sample_id}_{sample_variant}"
    else:
        raise HTTPException(status_code=400, detail="No image file or sample specified.")

    if original_bgr is None or original_bgr.size == 0:
        raise HTTPException(status_code=400, detail="Image could not be decoded.")

    # Optional specimen signature crop (uploaded or synthetic clean vault)
    ref_specimen: Optional[np.ndarray] = None
    if reference_signature is not None:
        ref_bytes = await reference_signature.read()
        if ref_bytes:
            if len(ref_bytes) > MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=413, detail="Reference signature exceeds 10 MB limit.")
            ref_arr = np.frombuffer(ref_bytes, np.uint8)
            ref_specimen = cv2.imdecode(ref_arr, cv2.IMREAD_COLOR)
    elif sample_id and sample_variant and not account_id:
        ref_specimen = _extract_reference_signature_from_clean_sample(sample_id, layout_key)

    # Ensure uniqueness if reusing sample_id repeatedly
    result = run_cheque_audit(
        image_bgr=original_bgr,
        raw_bytes=raw_bytes,
        cheque_id=None,  # UUID primary key guaranteed unique per audit submission
        account_id=account_id.strip() if account_id else None,
        expected_payee=expected_payee.strip() if expected_payee else None,
        expected_amount=expected_amount,
        layout_key=layout_key,
        reference_crop=ref_specimen,
        submitted_by=user.get("sub", "auditor"),
        db_path=DEFAULT_DB_PATH,
    )

    if result["status"] == "REJECTED_INPUT":
        return JSONResponse(status_code=422, content=result)

    update_audit_report_path(result["record_id"], result["pdf_filename"], db_path=DEFAULT_DB_PATH)

    ocr_results = result["ocr_results"]
    fields = ocr_results["fields"]
    sig_crop = ocr_results.get("signature_crop")

    crops_base64 = {}
    for f_name, f_data in fields.items():
        if "crop" in f_data and f_data["crop"] is not None:
            crops_base64[f_name] = ndarray_to_base64_jpeg(f_data["crop"], quality=85)
    if sig_crop is not None:
        crops_base64["signature"] = ndarray_to_base64_jpeg(sig_crop, quality=85)

    risk_summary = result["risk_summary"]
    forensic_result = result["forensic_result"]

    return {
        "status": "SUCCESS",
        "check_id": result["check_id"],
        "audit_id": result["audit_id"],
        "record_id": result["record_id"],
        "cheque_id": active_id or result["check_id"],
        "image_hash": result["image_hash"],
        "latency_seconds": result["latency_seconds"],
        "layout_used": layout_key,
        "detector_source": result["detector_source"],
        "risk": risk_summary["risk_level"],
        "risk_score": risk_summary["risk_score"],
        "reasons": risk_summary["reasons"],
        "heatmap_url": result["heatmap_url"],
        "preprocessing": {
            "validation": result["preproc_meta"]["validation"],
            "skew_angle": result["preproc_meta"].get("skew_angle", 0.0),
            "applied_steps": result["preproc_meta"].get("applied_steps", []),
        },
        "fields": {
            fname: {
                "text": fields.get(fname, {}).get("text", ""),
                "confidence": fields.get(fname, {}).get("confidence", 0.0),
            }
            for fname in ["payee", "amount_numbers", "amount_words", "date", "micr_band", "stamp"]
        },
        "triad_checks": {
            "amount_check": result["amount_result"],
            "payee_check": result["payee_result"],
            "signature_check": result["sig_result"],
            "forensics_check": {
                "anomaly_score": forensic_result["anomaly_score"],
                "summary": forensic_result["summary"],
                "metrics": forensic_result["metrics"],
                "flagged_regions": forensic_result["flagged_regions"],
            },
        },
        "risk_assessment": risk_summary,
        "visual_assets": {
            "original_cheque": ndarray_to_base64_jpeg(result["cleaned_bgr"], quality=85),
            "heatmap_overlay": ndarray_to_base64_jpeg(forensic_result["heatmap_overlay"], quality=85),
            "gradcam_overlay": ndarray_to_base64_jpeg(forensic_result["gradcam_overlay"], quality=85),
            "crops": crops_base64,
        },
        "pdf_download_url": result["pdf_download_url"],
    }


@app.get("/api/checks/{check_id}")
async def get_check_audit(
    check_id: str,
    user: Dict[str, Any] = Depends(require_role("auditor", "admin")),
):
    """Returns stored normalized Check + ExtractedFields + AuditResult report."""
    record = get_check_record(check_id, db_path=DEFAULT_DB_PATH)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Check '{check_id}' not found.")
    return record


@app.post("/api/checks/{check_id}/review")
async def review_check_decision(
    check_id: str,
    body: ReviewRequest,
    user: Dict[str, Any] = Depends(require_role("auditor", "admin")),
):
    """Records human auditor approve/reject/hold decision on a check."""
    try:
        updated = update_reviewer_decision(
            check_id=check_id,
            decision=body.decision,
            reviewed_by=user.get("sub", "auditor"),
            reviewer_notes=body.notes,
            db_path=DEFAULT_DB_PATH,
        )
        return {"status": "REVIEW_RECORDED", **updated}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except PermissionError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/api/log")
async def get_paginated_audit_log(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    risk_level: Optional[str] = Query(None),
    decision: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    user: Dict[str, Any] = Depends(require_role("auditor", "admin")),
):
    """Returns paginated, filterable audit trail from normalized SQLite tables."""
    return fetch_paginated_log(
        page=page,
        page_size=page_size,
        risk_level=risk_level,
        decision=decision,
        query=q,
        db_path=DEFAULT_DB_PATH,
    )


@app.get("/api/heatmaps/{filename}")
async def get_heatmap_image(filename: str):
    safe_name = Path(filename).name
    path = HEATMAPS_DIR / safe_name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Heatmap image not found.")
    return FileResponse(str(path), media_type="image/jpeg")


@app.get("/api/download-report/{filename}")
async def download_report(filename: str):
    safe_name = Path(filename).name
    pdf_path = PROJECT_ROOT / "reports" / safe_name
    if not pdf_path.exists() or pdf_path.suffix.lower() != ".pdf":
        raise HTTPException(status_code=404, detail="Requested PDF report does not exist.")
    return FileResponse(str(pdf_path), media_type="application/pdf", filename=safe_name)


class OfficerDecisionPayload(BaseModel):
    decision: str
    officer_name: str = "Off. R. Sen"


@app.get("/api/ledger")
async def get_audit_ledger(limit: int = 50):
    """Returns recent audit records mapped for React LedgerPage compatibility."""
    norm = fetch_paginated_log(page=1, page_size=min(100, max(1, limit)), db_path=DEFAULT_DB_PATH)
    if norm["items"]:
        mapped = []
        for idx, item in enumerate(norm["items"], start=1):
            r_lvl = str(item.get("risk_level", ""))
            dec = item.get("reviewer_decision")
            if dec == "approve" or (dec is None and "LOW" in r_lvl):
                ui_status = "CLEARED"
            elif dec == "reject" or (dec is None and "HIGH" in r_lvl):
                ui_status = "REJECTED"
            else:
                ui_status = "UNDER_REVIEW"
            mapped.append(
                {
                    "id": idx,
                    "check_id": item["check_id"],
                    "cheque_id": item["check_id"],
                    "timestamp": item["created_at"],
                    "bank": item.get("layout_used", "CTS-2010"),
                    "payee": item.get("payee_extracted") or item.get("expected_payee") or "Unknown",
                    "amount": item.get("amount_extracted") or item.get("expected_amount") or 0,
                    "status": ui_status,
                    "reviewer_decision": dec,
                    "risk_score": item.get("risk_score", 0),
                    "risk_level": r_lvl,
                    "report_path": item.get("report_path"),
                }
            )
        return {"records": mapped}

    legacy = fetch_audit_records(limit=limit, db_path=DEFAULT_DB_PATH)
    return {"records": legacy}


@app.get("/api/thresholds")
async def get_thresholds(user: Dict[str, Any] = Depends(require_role("auditor", "admin"))):
    return {"thresholds": load_risk_config()["thresholds"]}


@app.put("/api/thresholds")
async def set_thresholds(
    body: ThresholdUpdateRequest,
    user: Dict[str, Any] = Depends(require_role("admin")),
):
    try:
        updated = update_risk_thresholds(body.low_risk_max, body.medium_risk_max)
        return {"status": "UPDATED", "thresholds": updated}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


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
    uvicorn.run("backend.api:app", host="127.0.0.1", port=8000, reload=False)
