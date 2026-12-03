"""Autonomous Multi-Bank Cheque Forgery & Payee Discrepancy Audit Engine.
National Cheque Clearing House (NCCH) | Cheque Truncation System (CTS-2010) Portal.
Supports full Auditor Flow and Admin Flow (RBAC, encrypted signature enrollment,
7-field inspection, Grad-CAM/ELA heatmaps, human review decisions, and threshold tuning).
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import cv2
import numpy as np
from PIL import Image
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.data_generator import build_full_dataset
from backend.database import (
    DEFAULT_DB_PATH,
    enroll_signature_reference,
    fetch_paginated_log,
    get_check_record,
    init_database,
    list_enrolled_accounts,
    update_reviewer_decision,
)
from backend.pipeline import run_cheque_audit, warmup_models
from backend.risk_engine import load_risk_config, update_risk_thresholds
from backend.signature_similarity import extract_signature_embedding

st.set_page_config(
    page_title="National Cheque Truncation & Forensic Audit Portal | Govt of India",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.html("""
<style>
    .stApp, .main { background-color: #F8FAFC !important; color: #0F172A !important; }
    .tricolor-strip {
        height: 6px; width: 100%;
        background: linear-gradient(90deg, #FF9933 0%, #FF9933 33.3%, #FFFFFF 33.3%, #FFFFFF 66.6%, #138808 66.6%, #138808 100%);
        border-radius: 4px 4px 0 0; margin-bottom: 2px;
    }
    .gov-header {
        background: #FFFFFF !important; border: 1px solid #E2E8F0; border-radius: 8px;
        padding: 16px 24px; display: flex; align-items: center; justify-content: space-between;
        box-shadow: 0 2px 4px rgba(0,0,0,0.04); margin-bottom: 20px;
    }
    .gov-brand { display: flex; align-items: center; gap: 18px; }
    .emblem-svg { height: 64px; width: 64px; flex-shrink: 0; }
    .gov-text-hi { font-size: 14px; font-weight: 700; color: #1E293B !important; margin: 0; }
    .gov-text-en { font-size: 20px; font-weight: 800; color: #0F172A !important; margin: 2px 0; }
    .gov-text-sub { font-size: 11px; font-weight: 700; color: #475569 !important; text-transform: uppercase; letter-spacing: 0.6px; }
    .gov-badges { display: flex; gap: 10px; align-items: center; }
    .badge-gov { background-color: #EFF6FF !important; color: #1D4ED8 !important; border: 1px solid #BFDBFE; padding: 6px 12px; border-radius: 6px; font-size: 11px; font-weight: 700; }
    .badge-cts { background-color: #ECFDF5 !important; color: #047857 !important; border: 1px solid #A7F3D0; padding: 6px 12px; border-radius: 6px; font-size: 11px; font-weight: 700; }
    .notice-box {
        background-color: #F8FAFC !important; border-left: 4px solid #0284C7; padding: 12px 18px;
        border-radius: 0 8px 8px 0; border-top: 1px solid #E2E8F0; border-right: 1px solid #E2E8F0;
        border-bottom: 1px solid #E2E8F0; margin-bottom: 18px; font-size: 13px; color: #334155 !important;
    }
    .hero-card {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%) !important; color: #FFFFFF !important;
        padding: 32px 36px; border-radius: 12px; box-shadow: 0 10px 25px -5px rgba(15,23,42,0.15); margin-bottom: 24px;
    }
    .hero-title { font-size: 26px; font-weight: 800; margin-bottom: 8px; color: #FFFFFF !important; }
    .hero-hi { color: #FDBA74 !important; font-size: 15px; font-weight: 700; margin-bottom: 10px; }
    .hero-desc { font-size: 14px; color: #CBD5E1 !important; line-height: 1.6; margin-bottom: 20px; }
    .hero-stats { display: flex; gap: 14px; flex-wrap: wrap; }
    .stat-pill { background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.20); padding: 8px 16px; border-radius: 8px; }
    .stat-pill-num { font-size: 16px; font-weight: 800; color: #38BDF8 !important; }
    .stat-pill-lbl { font-size: 11px; color: #94A3B8 !important; text-transform: uppercase; letter-spacing: 0.5px; }
    .feature-card { background: #FFFFFF !important; border: 1px solid #E2E8F0; border-radius: 10px; padding: 20px; height: 100%; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
    .feature-icon { font-size: 26px; margin-bottom: 8px; }
    .feature-title { font-size: 15px; font-weight: 700; color: #0F172A !important; margin-bottom: 6px; }
    .feature-desc { font-size: 12.5px; color: #64748B !important; line-height: 1.5; }
    .badge-match { background-color: #ECFDF5 !important; color: #065F46 !important; border: 1px solid #A7F3D0; padding: 4px 10px; border-radius: 6px; font-weight: 700; font-size: 12px; display: inline-block; }
    .badge-mismatch { background-color: #FEF2F2 !important; color: #991B1B !important; border: 1px solid #FECACA; padding: 4px 10px; border-radius: 6px; font-weight: 700; font-size: 12px; display: inline-block; }
    .badge-unable { background-color: #FFFBEB !important; color: #92400E !important; border: 1px solid #FDE68A; padding: 4px 10px; border-radius: 6px; font-weight: 700; font-size: 12px; display: inline-block; }
</style>
""")

EMBLEM_SVG = """<svg class="emblem-svg" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
<circle cx="50" cy="50" r="48" fill="#FFFFFF" stroke="#000080" stroke-width="2.5"/>
<circle cx="50" cy="50" r="44" fill="#F8FAFC" stroke="#FF9933" stroke-width="1.2"/>
<circle cx="50" cy="50" r="28" fill="none" stroke="#000080" stroke-width="1.8"/>
<circle cx="50" cy="50" r="4" fill="#000080"/>
<g stroke="#000080" stroke-width="1.2">
<line x1="50" y1="22" x2="50" y2="78"/><line x1="22" y1="50" x2="78" y2="50"/>
<line x1="30" y1="30" x2="70" y2="70"/><line x1="30" y1="70" x2="70" y2="30"/>
<line x1="40" y1="24" x2="60" y2="76"/><line x1="60" y1="24" x2="40" y2="76"/>
<line x1="24" y1="40" x2="76" y2="60"/><line x1="24" y1="60" x2="76" y2="40"/>
</g>
<path d="M 28 80 Q 50 72 72 80 L 68 85 Q 50 82 32 85 Z" fill="#138808"/>
<text x="50" y="93" font-size="7" font-weight="bold" fill="#000080" text-anchor="middle" font-family="sans-serif">सत्यमेव जयते</text>
</svg>"""


@st.cache_resource
def _bootstrap_engine() -> bool:
    init_database(DEFAULT_DB_PATH)
    sample_check = PROJECT_ROOT / "data_synthetic" / "CHK_0001_clean.png"
    if not sample_check.exists():
        build_full_dataset(num_clean=30, output_dir=str(PROJECT_ROOT / "data_synthetic"))
    warmup_models()
    return True


def render_official_header(active_role: str):
    role_badge = "🛡️ ADMIN SESSION" if active_role == "admin" else "👤 AUDITOR SESSION"
    header_html = f"""<div class="tricolor-strip"></div>
<div class="gov-header">
<div class="gov-brand">
{EMBLEM_SVG}
<div>
<div class="gov-text-hi">भारत सरकार &bull; Government of India</div>
<div class="gov-text-en">National Cheque Truncation & Forensic Audit Portal</div>
<div class="gov-text-sub">भारतीय रिज़र्व बैंक &bull; RESERVE BANK OF INDIA &bull; CTS-2010 CLEARING OPERATIONS</div>
</div>
</div>
<div class="gov-badges">
<span class="badge-gov">{role_badge}</span>
<span class="badge-cts">🔒 100% LOCAL CPU &bull; ZERO CLOUD</span>
</div>
</div>"""
    st.html(header_html)


def render_landing_page():
    st.html("""<div class="hero-card">
<div class="hero-hi">केंद्रीय चेक समाशोधन एवं जालसाजी निवारण पोर्टल</div>
<div class="hero-title">Autonomous Multi-Bank Cheque Forgery & Payee Discrepancy Audit Terminal</div>
<div class="hero-desc">
100% local, CPU-only clearing decision-support engine supporting multi-bank CTS-2010 templates,
7-field ONNX detection, offline EasyOCR/Tesseract, English & Hindi legal amount reconciliation,
RapidFuzz payee verification, encrypted Siamese biometric matching, and ELA + Patch CNN Grad-CAM heatmaps.
</div>
<div class="hero-stats">
<div class="stat-pill"><div class="stat-pill-num">7 Fields</div><div class="stat-pill-lbl">ONNX + CTS-2010</div></div>
<div class="stat-pill"><div class="stat-pill-num">&lt; 5.0 s</div><div class="stat-pill-lbl">CPU Inference Target</div></div>
<div class="stat-pill"><div class="stat-pill-num">EN + HI</div><div class="stat-pill-lbl">Bilingual Words Parser</div></div>
<div class="stat-pill"><div class="stat-pill-num">Fernet + SHA-256</div><div class="stat-pill-lbl">Append-Only Audit DB</div></div>
</div>
</div>""")

    st.markdown("### 🏛️ End-to-End CTS-2010 Forensic Capabilities")
    c1, c2, c3, c4 = st.columns(4)
    c1.html("""<div class="feature-card"><div class="feature-icon">🔍</div><div class="feature-title">7-Field ONNX + Deskew</div><div class="feature-desc">Perspective warp, Hough deskew, bilateral denoise, CLAHE, and 7-field extraction (payee, courtesy, legal, date, signature, MICR, stamp).</div></div>""")
    c2.html("""<div class="feature-card"><div class="feature-icon">💰</div><div class="feature-title">EN/HI Words + RapidFuzz</div><div class="feature-desc">Reconciles English & Hindi legal words against numeric figures and scores payee similarity via RapidFuzz.</div></div>""")
    c3.html("""<div class="feature-card"><div class="feature-icon">✍️</div><div class="feature-title">Encrypted Siamese Match</div><div class="feature-desc">Compares live strokes against Fernet-encrypted 128-d Siamese embeddings in SignatureRef without storing raw specimens.</div></div>""")
    c4.html("""<div class="feature-card"><div class="feature-icon">🗺️</div><div class="feature-title">ELA + Patch CNN Grad-CAM</div><div class="feature-desc">Combines JPEG Error Level Analysis, ORB copy-move clustering, blur tiles, and TamperPatchCNN Grad-CAM overlays.</div></div>""")


def render_audit_terminal(active_user: str):
    st.html("""<div class="notice-box">
⚖️ <strong>AUDITOR DECISION-SUPPORT NOTICE:</strong> Automated checks surface statistical anomalies and plain-English reasons.
Medium and High risk cheques require explicit human officer <strong>Approve / Hold / Reject</strong> sign-off recorded to the immutable ledger.
</div>""")

    st.sidebar.markdown("### 🔍 Cheque Audit Inputs")
    layout_option = st.sidebar.selectbox(
        "Bank Cheque Template",
        options=["layout_cts2010_a", "layout_cts2010_b", "layout_cts2010_c"],
        format_func=lambda x: {
            "layout_cts2010_a": "Template A (SBI / Public Bank)",
            "layout_cts2010_b": "Template B (HDFC / Private Bank)",
            "layout_cts2010_c": "Template C (ICICI / Axis Corporate)",
        }[x],
    )

    input_mode = st.sidebar.radio(
        "Cheque Source",
        ["Golden Demo Kit (4 Showcase Checks)", "Synthetic CTS-2010 Dataset", "Upload Scanned Cheque Image"],
    )

    active_image: Optional[Image.Image] = None
    raw_bytes: Optional[bytes] = None
    cheque_label = "MANUAL_SCAN"

    demo_dir = PROJECT_ROOT / "data_synthetic" / "demo_samples"
    manifest_path = PROJECT_ROOT / "data_synthetic" / "dataset_manifest.json"

    if input_mode == "Golden Demo Kit (4 Showcase Checks)":
        demo_files = sorted(demo_dir.glob("*.png")) if demo_dir.exists() else []
        if demo_files:
            demo_names = [f.name for f in demo_files]
            chosen_demo = st.sidebar.selectbox("Select Showcase Cheque", demo_names)
            img_path = demo_dir / chosen_demo
            raw_bytes = img_path.read_bytes()
            active_image = Image.open(img_path)
            cheque_label = img_path.stem
        else:
            st.sidebar.warning("Run scripts/create_golden_demo.py to generate demo_samples/.")
    elif input_mode == "Synthetic CTS-2010 Dataset":
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            samples = manifest.get("samples", [])
            filtered = [s for s in samples if s.get("layout") == layout_option] or samples
            labels = [f"{s['cheque_id']} • [{s['variant'].upper()}] • {s['split'].upper()}" for s in filtered[:45]]
            chosen = st.sidebar.selectbox("Select Synthetic Cheque", labels)
            sel = filtered[labels.index(chosen)]
            img_path = Path(sel["image_path"])
            if img_path.exists():
                raw_bytes = img_path.read_bytes()
                active_image = Image.open(img_path)
                cheque_label = f"{sel['cheque_id']}_{sel['variant']}"
        else:
            st.sidebar.warning("Synthetic manifest missing.")
    else:
        up_file = st.sidebar.file_uploader("Upload Scanned Cheque (PNG / JPG)", type=["png", "jpg", "jpeg"])
        if up_file is not None:
            raw_bytes = up_file.getvalue()
            active_image = Image.open(up_file)
            cheque_label = Path(up_file.name).stem

    st.sidebar.markdown("---")
    st.sidebar.markdown("#### 🧾 Expected Cross-Check (Optional)")
    expected_payee = st.sidebar.text_input("Expected Payee Name", value="", placeholder="e.g., Aarav Sharma")
    expected_amt_str = st.sidebar.text_input("Expected Amount (₹)", value="", placeholder="e.g., 50000")
    expected_amount: Optional[float] = None
    if expected_amt_str.strip():
        try:
            expected_amount = float(expected_amt_str.replace(",", "").strip())
        except ValueError:
            st.sidebar.warning("Invalid expected amount; ignoring numeric cross-check.")

    st.sidebar.markdown("---")
    st.sidebar.markdown("#### ✍️ Account Signature Lookup")
    accounts = list_enrolled_accounts(DEFAULT_DB_PATH)
    acc_options = ["(None — No Reference)"] + [f"{a['account_id']} ({a['holder_name']})" for a in accounts if a.get("ref_count", 0) > 0]
    chosen_acc = st.sidebar.selectbox("Enrolled Account Reference", acc_options)
    selected_account_id = None if chosen_acc.startswith("(None") else chosen_acc.split(" (")[0]

    ref_file = st.sidebar.file_uploader("Or Upload One-Time Specimen (Optional)", type=["png", "jpg", "jpeg"])
    ref_crop_bgr: Optional[np.ndarray] = None
    if ref_file is not None:
        ref_pil = Image.open(ref_file).convert("RGB")
        ref_crop_bgr = cv2.cvtColor(np.array(ref_pil), cv2.COLOR_RGB2BGR)

    if active_image is None:
        st.info("👈 Select a synthetic cheque or upload an image from the sidebar to run an audit.")
        return

    col_preview, col_btn = st.columns([3, 1])
    with col_preview:
        st.markdown(f"### 📄 Selected Presentment: `{cheque_label}`")
    with col_btn:
        run_clicked = st.button("🚀 Execute Forensic Audit", type="primary", use_container_width=True)

    if run_clicked:
        orig_bgr = cv2.cvtColor(np.array(active_image.convert("RGB")), cv2.COLOR_RGB2BGR)
        with st.spinner("Running local CPU pipeline (F1–F8, Grad-CAM, Encrypted DB, PDF)..."):
            audit_res = run_cheque_audit(
                image_bgr=orig_bgr,
                raw_bytes=raw_bytes,
                cheque_id=None,
                account_id=selected_account_id,
                expected_payee=expected_payee.strip() or None,
                expected_amount=expected_amount,
                layout_key=layout_option,
                reference_crop=ref_crop_bgr,
                submitted_by=active_user,
                db_path=DEFAULT_DB_PATH,
            )
        st.session_state["last_audit_result"] = audit_res
        st.session_state["last_review_msg"] = None

    res: Optional[Dict[str, Any]] = st.session_state.get("last_audit_result")
    if not res:
        st.image(active_image, caption="Cheque Preview — Click 'Execute Forensic Audit' to analyze.", use_container_width=True)
        return

    if res.get("status") == "REJECTED_INPUT":
        st.error(f"❌ Input Rejected: {res.get('message')}")
        return

    val_info = res["preproc_meta"]["validation"]
    with st.expander(f"🛠️ Preprocessing & Audit Metadata (Latency: {res['latency_seconds']}s | Detector: {res['detector_source']})", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Dimensions", f"{val_info['width']}x{val_info['height']}")
        c2.metric("Skew Corrected", f"{res['preproc_meta'].get('skew_angle', 0.0):.2f}°")
        c3.metric("Perspective", "Yes" if res["preproc_meta"].get("perspective_corrected") else "No")
        c4.metric("Check UUID", res["check_id"][:12] + "...")
        st.caption(f"SHA-256 Image Hash: `{res['image_hash']}` | Steps: `{', '.join(res['preproc_meta']['applied_steps'])}`")

    # 7 Extracted Fields
    st.markdown("#### 🔤 Extracted CTS-2010 Fields (7 Regions)")
    fields = res["ocr_results"]["fields"]
    row1 = st.columns(4)
    for idx, fname in enumerate(["payee", "amount_numbers", "amount_words", "date"]):
        fdata = fields.get(fname, {})
        with row1[idx]:
            st.markdown(f"**{fname.replace('_', ' ').title()}**")
            if fdata.get("crop") is not None and fdata["crop"].size > 0:
                st.image(cv2.cvtColor(fdata["crop"], cv2.COLOR_BGR2RGB), use_container_width=True)
            st.code(fdata.get("text", "") or "[empty]")
            st.caption(f"Conf: {fdata.get('confidence', 0.0):.2f}")

    row2 = st.columns(3)
    for idx, fname in enumerate(["micr_band", "signature", "stamp"]):
        fdata = fields.get(fname, {})
        with row2[idx]:
            st.markdown(f"**{fname.replace('_', ' ').title()}**")
            if fdata.get("crop") is not None and fdata["crop"].size > 0:
                st.image(cv2.cvtColor(fdata["crop"], cv2.COLOR_BGR2RGB), use_container_width=True)
            if fname != "signature":
                st.code(fdata.get("text", "") or "[none]")

    st.markdown("---")
    st.markdown("#### ⚖️ Branch Verification Findings")
    b1, b2, b3, b4 = st.columns(4)

    amt_res = res["amount_result"]
    with b1:
        st.markdown("**1. Amount (EN/HI)**")
        badge_cls = "badge-match" if amt_res["status"] == "MATCH" else ("badge-mismatch" if amt_res["status"] == "MISMATCH" else "badge-unable")
        st.html(f'<span class="{badge_cls}">{amt_res["status"]}</span>')
        st.write(amt_res["reason"])

    pay_res = res["payee_result"]
    with b2:
        st.markdown("**2. Payee (RapidFuzz)**")
        badge_cls = "badge-match" if pay_res["status"] in ("MATCH", "NO_EXPECTED_PAYEE") else ("badge-mismatch" if pay_res["status"] == "MISMATCH" else "badge-unable")
        st.html(f'<span class="{badge_cls}">{pay_res["status"]}</span>')
        st.write(pay_res["reason"])

    sig_res = res["sig_result"]
    with b3:
        st.markdown("**3. Signature (Siamese)**")
        badge_cls = "badge-match" if sig_res["status"] == "PASS" else ("badge-mismatch" if sig_res["status"] == "SUSPICIOUS_DIVERGENCE" else "badge-unable")
        st.html(f'<span class="{badge_cls}">{sig_res["status"]} ({sig_res["similarity_score"]:.2f})</span>')
        st.write(sig_res["reason"])

    for_res = res["forensic_result"]
    with b4:
        st.markdown("**4. Forensics + Patch CNN**")
        a_sc = for_res["anomaly_score"]
        badge_cls = "badge-match" if a_sc < 0.30 else ("badge-unable" if a_sc < 0.60 else "badge-mismatch")
        st.html(f'<span class="{badge_cls}">INDEX: {a_sc:.2f}</span>')
        st.write(for_res["summary"])

    st.markdown("#### 🗺️ Forensic Tamper & Grad-CAM Visual Overlays")
    v1, v2, v3 = st.columns(3)
    v1.markdown("**Preprocessed Cheque**")
    v1.image(cv2.cvtColor(res["cleaned_bgr"], cv2.COLOR_BGR2RGB), use_container_width=True)
    v2.markdown("**Combined ELA + Copy-Move + Grad-CAM**")
    v2.image(cv2.cvtColor(for_res["heatmap_overlay"], cv2.COLOR_BGR2RGB), use_container_width=True)
    v3.markdown("**Patch CNN Grad-CAM Attribution**")
    v3.image(cv2.cvtColor(for_res["gradcam_overlay"], cv2.COLOR_BGR2RGB), use_container_width=True)

    st.markdown("---")
    risk = res["risk_summary"]
    r_col1, r_col2 = st.columns([1, 2])
    with r_col1:
        sc = risk["risk_score"]
        lvl = risk["risk_level"]
        if "LOW" in lvl:
            color = "#16A34A"
            acc_tag = "[LOW RISK — AUTO-CLEAR]"
        elif "MEDIUM" in lvl:
            color = "#D97706"
            acc_tag = "[MEDIUM RISK — HUMAN REVIEW]"
        else:
            color = "#DC2626"
            acc_tag = "[HIGH RISK — AUTO-REJECT]"
        st.html(f"""<div style="background:#FFF;border:2px solid {color};border-radius:12px;padding:24px;text-align:center;">
<div style="font-size:12px;font-weight:700;color:#64748B;">RISK INDEX</div>
<div style="font-size:48px;font-weight:800;color:{color};">{sc}<span style="font-size:18px;color:#94A3B8;"> / 100</span></div>
<span style="background:{color}20;color:{color};padding:4px 12px;border-radius:6px;font-weight:800;">{acc_tag}</span>
</div>""")
    with r_col2:
        st.info(risk["recommendation"])
        st.markdown("**Audit Reasons:**")
        for r in risk["reasons"]:
            st.markdown(f"- {r}")
        if risk["missing_checks"]:
            st.warning("**Abstained / Missing Checks:** " + "; ".join(risk["missing_checks"]))

    # Human-in-the-loop Decision Panel
    st.markdown("#### 🏛️ Officer Review & Clearing Decision")
    stored_chk = get_check_record(res["check_id"], db_path=DEFAULT_DB_PATH)
    existing_dec = stored_chk["audit"]["reviewer_decision"] if stored_chk and stored_chk.get("audit") else None

    if existing_dec:
        st.success(f"Decision finalized: **{existing_dec.upper()}** (by `{stored_chk['audit']['reviewed_by']}`)")
    else:
        review_notes = st.text_input("Auditor Review Notes (Optional)", key=f"notes_{res['check_id']}", placeholder="Reason for approve/hold/reject...")
        d1, d2, d3, d4 = st.columns([1, 1, 1, 2])
        for col, dec_val, label in [(d1, "approve", "✅ Approve"), (d2, "hold", "⏸️ Hold"), (d3, "reject", "🚫 Reject")]:
            if col.button(label, key=f"dec_{dec_val}_{res['check_id']}", use_container_width=True):
                try:
                    upd = update_reviewer_decision(
                        res["check_id"],
                        dec_val,
                        active_user,
                        reviewer_notes=review_notes.strip() or None,
                        db_path=DEFAULT_DB_PATH,
                    )
                    st.session_state["last_review_msg"] = f"Recorded decision: {upd['reviewer_decision'].upper()}"
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
        with d4:
            pdf_bytes = Path(res["pdf_path"]).read_bytes()
            st.download_button(
                "📥 Download PDF Audit Report",
                data=pdf_bytes,
                file_name=res["pdf_filename"],
                mime="application/pdf",
                use_container_width=True,
            )


def render_triage_queue(active_user: str):
    """Dedicated Medium-Risk Human Review Triage Queue with heatmap preview & audit notes."""
    st.markdown("### 📋 Medium-Risk Human Review Triage Queue")
    st.caption("Pending MEDIUM RISK (and HOLD) cheques awaiting human auditor Approve / Reject sign-off.")

    pending_med = fetch_paginated_log(page=1, page_size=50, risk_level="MEDIUM", decision="pending", db_path=DEFAULT_DB_PATH)
    on_hold = fetch_paginated_log(page=1, page_size=50, decision="hold", db_path=DEFAULT_DB_PATH)
    queue_items = pending_med["items"] + [x for x in on_hold["items"] if x["check_id"] not in {m["check_id"] for m in pending_med["items"]}]

    if not queue_items:
        st.success("✅ Triage Queue is clear! No pending Medium-Risk cheques awaiting review.")
        return

    labels = [
        f"{item['check_id'][:12]}... | Score: {item['risk_score']}/100 | Payee: {item.get('payee_extracted') or item.get('expected_payee') or 'Unknown'}"
        for item in queue_items
    ]
    chosen = st.selectbox("Select Queued Cheque to Inspect", labels)
    item = queue_items[labels.index(chosen)]

    c1, c2 = st.columns([1.3, 1])
    with c1:
        hm_path = Path(item["heatmap_path"]) if item.get("heatmap_path") else None
        if hm_path and hm_path.exists():
            st.image(str(hm_path), caption="Stored Forensic ELA + Grad-CAM Overlay", use_container_width=True)
        else:
            st.info("Heatmap artifact unavailable on disk.")
    with c2:
        st.markdown(f"**Check ID:** `{item['check_id']}`")
        st.markdown(f"**Account ID:** `{item.get('account_id') or 'N/A'}`")
        st.markdown(f"**Risk:** `[MEDIUM RISK — HUMAN REVIEW]` (**{item['risk_score']} / 100**)")
        st.markdown("**Flagged Reasons:**")
        for r in item.get("reasons", []):
            st.markdown(f"- {r}")

        triage_notes = st.text_area("Auditor Sign-Off Notes", key=f"triage_notes_{item['check_id']}", placeholder="Enter verification notes before approving or rejecting...")
        b_app, b_rej = st.columns(2)
        if b_app.button("✅ Approve Cheque", key=f"triage_app_{item['check_id']}", use_container_width=True):
            update_reviewer_decision(
                item["check_id"],
                "approve",
                active_user,
                reviewer_notes=triage_notes.strip() or "Approved in Triage Queue",
                db_path=DEFAULT_DB_PATH,
            )
            st.success("Cheque approved and recorded in immutable AuditResult.")
            st.rerun()
        if b_rej.button("🚫 Reject Cheque", key=f"triage_rej_{item['check_id']}", use_container_width=True):
            update_reviewer_decision(
                item["check_id"],
                "reject",
                active_user,
                reviewer_notes=triage_notes.strip() or "Rejected in Triage Queue",
                db_path=DEFAULT_DB_PATH,
            )
            st.error("Cheque rejected and recorded in immutable AuditResult.")
            st.rerun()


def render_admin_and_ledger(active_role: str, active_user: str):
    st.markdown("### 🛡️ Admin Operations & Immutable Audit Ledger")

    if active_role == "admin":
        with st.expander("✍️ Enroll Account Holder Reference Signature (Encrypted at Rest)", expanded=True):
            with st.form("enroll_sig_form"):
                c1, c2, c3 = st.columns(3)
                acc_id = c1.text_input("Account ID", value="ACC_1001")
                holder = c2.text_input("Account Holder Name", value="Aarav Sharma")
                bank_code = c3.text_input("Bank / Branch Code", value="APEX0001024")
                sig_upload = st.file_uploader("Upload Genuine Specimen Signature (PNG/JPG)", type=["png", "jpg", "jpeg"])
                sub_enroll = st.form_submit_button("🔒 Extract Siamese Embedding & Encrypt")

                if sub_enroll:
                    if not sig_upload or not acc_id.strip():
                        st.error("Provide both Account ID and Specimen Signature image.")
                    else:
                        pil_s = Image.open(sig_upload).convert("RGB")
                        bgr_s = cv2.cvtColor(np.array(pil_s), cv2.COLOR_RGB2BGR)
                        emb = extract_signature_embedding(bgr_s)
                        if emb is None:
                            st.error("Insufficient ink strokes detected in specimen signature.")
                        else:
                            rec = enroll_signature_reference(
                                account_id=acc_id.strip(),
                                holder_name=holder.strip(),
                                embedding=emb,
                                enrolled_by=active_user,
                                bank_code=bank_code.strip(),
                                db_path=DEFAULT_DB_PATH,
                            )
                            st.success(f"Enrolled encrypted `SignatureRef` `{rec['ref_id']}` for `{rec['account_id']}` (SHA-256: `{rec['embedding_sha256'][:16]}...`).")

        with st.expander("⚙️ Risk Scoring Threshold Configuration", expanded=False):
            curr_thresh = load_risk_config()["thresholds"]
            with st.form("threshold_form"):
                t1, t2 = st.columns(2)
                low_max = t1.slider("Low Risk Max Score", 5, 50, int(curr_thresh["low_risk_max"]))
                med_max = t2.slider("Medium Risk Max Score", 20, 90, int(curr_thresh["medium_risk_max"]))
                if st.form_submit_button("💾 Save Thresholds"):
                    try:
                        saved = update_risk_thresholds(low_max, med_max)
                        st.success(f"Updated thresholds: {saved}")
                    except ValueError as exc:
                        st.error(str(exc))
    else:
        st.info("🔒 Switch sidebar Role to **Admin** to enroll encrypted signatures or modify risk thresholds.")

    st.markdown("---")
    st.markdown("#### 📜 Filterable Append-Only Audit Log")
    f1, f2, f3, f4 = st.columns([1, 1, 2, 1])
    risk_filter = f1.selectbox("Risk Level", ["ALL", "LOW", "MEDIUM", "HIGH"])
    dec_filter = f2.selectbox("Reviewer Decision", ["ALL", "pending", "approve", "hold", "reject"])
    q_filter = f3.text_input("Search Check ID / Account / Payee", "")
    page_num = f4.number_input("Page", min_value=1, value=1, step=1)

    log_data = fetch_paginated_log(
        page=int(page_num),
        page_size=20,
        risk_level=risk_filter,
        decision=dec_filter,
        query=q_filter.strip() or None,
        db_path=DEFAULT_DB_PATH,
    )

    st.caption(f"Showing page {log_data['page']} of {log_data['total_pages']} ({log_data['total']} total records)")
    if not log_data["items"]:
        st.info("No normalized audit records match your filters.")
    else:
        table_rows = [
            {
                "Check ID": item["check_id"][:12] + "...",
                "Timestamp": item["created_at"][:19],
                "Account": item["account_id"] or "-",
                "Payee": item["payee_extracted"] or item["expected_payee"] or "-",
                "Amount": item["amount_extracted"] or "-",
                "Risk Score": item["risk_score"],
                "Risk Level": item["risk_level"],
                "Decision": (item["reviewer_decision"] or "PENDING").upper(),
                "Reviewed By": item["reviewed_by"] or "-",
            }
            for item in log_data["items"]
        ]
        st.dataframe(table_rows, use_container_width=True)


def render_regulatory_guidelines():
    st.markdown("### 📜 RBI CTS-2010 Cheque Standard & Security Architecture")
    st.markdown("""
    - **100% Local & CPU-Only**: Zero outbound network calls; runs ONNX field detector, offline EasyOCR/Tesseract, Siamese CNN, and Patch CNN Grad-CAM locally.
    - **Privacy & Encryption at Rest**: Only Fernet-encrypted 128-d Siamese signature embeddings (`embedding_enc`) and SHA-256 `image_hash` digests are stored.
    - **Append-Only Auditability**: SQLite triggers block `DELETE` and unauthorized `UPDATE` operations across `Check`, `ExtractedField`, and `AuditResult`.
    """)


def main():
    _bootstrap_engine()

    st.sidebar.markdown("### 🔐 Access Control (RBAC)")
    active_role = st.sidebar.selectbox("Active Operator Role", ["auditor", "admin"], format_func=lambda r: "Auditor (Clearing Officer)" if r == "auditor" else "Admin (Supervisor)")
    active_user = f"{active_role}_operator"
    st.sidebar.markdown("---")

    render_official_header(active_role)

    tabs = st.tabs([
        "🏛️ Portal Home",
        "🔍 Live Cheque Audit Terminal",
        "📋 Triage Queue (Medium-Risk)",
        "🛡️ Admin & Audit Ledger",
        "📜 CTS-2010 & Security",
    ])
    with tabs[0]:
        render_landing_page()
    with tabs[1]:
        render_audit_terminal(active_user)
    with tabs[2]:
        render_triage_queue(active_user)
    with tabs[3]:
        render_admin_and_ledger(active_role, active_user)
    with tabs[4]:
        render_regulatory_guidelines()


if __name__ == "__main__":
    main()
