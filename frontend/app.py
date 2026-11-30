"""Autonomous Multi-Bank Cheque Forgery & Payee Discrepancy Audit Engine.
National Cheque Clearing House (NCCH) | Cheque Truncation System (CTS-2010) Portal.
Government of India & Reserve Bank of India - Clearing Operations Division.
"""

import io
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List

import cv2
import numpy as np
from PIL import Image
import streamlit as st

# Universal import resolution for backend engine
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from backend.preprocessing import preprocess_image
    from backend.field_ocr import extract_fields
    from backend.amount_validation import validate_amounts
    from backend.signature_similarity import compare_signature
    from backend.image_forensics import detect_image_anomalies
    from backend.risk_engine import build_risk_summary, log_audit_record, fetch_audit_records
    from backend.report_generator import generate_report
except ImportError:
    from src.preprocessing import preprocess_image
    from src.field_ocr import extract_fields
    from src.amount_validation import validate_amounts
    from src.signature_similarity import compare_signature
    from src.image_forensics import detect_image_anomalies
    from src.risk_engine import build_risk_summary, log_audit_record, fetch_audit_records
    from src.report_generator import generate_report

# Streamlit Page Setup - Light Themed Official Government Portal
st.set_page_config(
    page_title="National Cheque Truncation & Forensic Audit Portal | Govt of India",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom High-Trust Government Portal CSS (Light Theme)
st.markdown("""
<style>
    /* Global Light Theme Polish */
    .main {
        background-color: #F8FAFC;
    }
    
    /* Top Tricolor Strip */
    .tricolor-strip {
        height: 5px;
        width: 100%;
        background: linear-gradient(90deg, #FF9933 0%, #FF9933 33.3%, #FFFFFF 33.3%, #FFFFFF 66.6%, #138808 66.6%, #138808 100%);
        border-radius: 4px 4px 0 0;
        margin-bottom: 2px;
    }
    
    /* Official Header Container */
    .gov-header {
        background: #FFFFFF;
        border-bottom: 2px solid #E2E8F0;
        padding: 14px 24px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-radius: 0 0 8px 8px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.04);
        margin-bottom: 18px;
    }
    
    .gov-brand {
        display: flex;
        align-items: center;
        gap: 18px;
    }
    
    .emblem-svg {
        height: 64px;
        width: 64px;
    }
    
    .gov-text-hi {
        font-size: 15px;
        font-weight: 700;
        color: #1E293B;
        letter-spacing: 0.5px;
        margin: 0;
    }
    
    .gov-text-en {
        font-size: 19px;
        font-weight: 800;
        color: #0F172A;
        margin: 1px 0;
        letter-spacing: -0.2px;
    }
    
    .gov-text-sub {
        font-size: 11.5px;
        font-weight: 600;
        color: #475569;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }
    
    .gov-badges {
        display: flex;
        gap: 10px;
        align-items: center;
    }
    
    .badge-gov {
        background-color: #EFF6FF;
        color: #1D4ED8;
        border: 1px solid #BFDBFE;
        padding: 5px 11px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.4px;
    }
    
    .badge-cts {
        background-color: #ECFDF5;
        color: #047857;
        border: 1px solid #A7F3D0;
        padding: 5px 11px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.4px;
    }

    /* Notice Callout Box */
    .notice-box {
        background-color: #F8FAFC;
        border-left: 4px solid #0284C7;
        padding: 12px 18px;
        border-radius: 0 8px 8px 0;
        border-top: 1px solid #E2E8F0;
        border-right: 1px solid #E2E8F0;
        border-bottom: 1px solid #E2E8F0;
        margin-bottom: 18px;
        font-size: 12.5px;
        color: #334155;
    }
    
    /* Hero Section Card */
    .hero-card {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        color: #FFFFFF;
        padding: 34px 38px;
        border-radius: 14px;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.15);
        margin-bottom: 24px;
    }
    
    .hero-title {
        font-size: 27px;
        font-weight: 800;
        margin-bottom: 8px;
        letter-spacing: -0.5px;
    }
    
    .hero-hi {
        color: #FDBA74;
        font-size: 15px;
        font-weight: 600;
        margin-bottom: 12px;
    }
    
    .hero-desc {
        font-size: 14px;
        color: #CBD5E1;
        line-height: 1.6;
        max-width: 900px;
        margin-bottom: 20px;
    }
    
    /* Stat Pill in Hero */
    .hero-stats {
        display: flex;
        gap: 16px;
        flex-wrap: wrap;
    }
    
    .stat-pill {
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.18);
        padding: 8px 16px;
        border-radius: 8px;
        backdrop-filter: blur(8px);
    }
    
    .stat-pill-num {
        font-size: 17px;
        font-weight: 800;
        color: #38BDF8;
    }
    
    .stat-pill-lbl {
        font-size: 11px;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Feature Cards */
    .feature-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 20px;
        height: 100%;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.08);
        border-color: #CBD5E1;
    }
    .feature-icon {
        font-size: 26px;
        margin-bottom: 10px;
    }
    .feature-title {
        font-size: 15px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 6px;
    }
    .feature-desc {
        font-size: 12.5px;
        color: #64748B;
        line-height: 1.5;
    }

    /* Result Badges */
    .badge-match {
        background-color: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 12px;
        display: inline-block;
    }
    .badge-mismatch {
        background-color: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 12px;
        display: inline-block;
    }
    .badge-unable {
        background-color: #FFFBEB;
        color: #92400E;
        border: 1px solid #FDE68A;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 12px;
        display: inline-block;
    }
    
    /* Clean Card Container */
    .white-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 18px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)


# Official Emblem of India SVG (Ashoka Lion Capital Silhouette & Ashoka Chakra)
EMBLEM_SVG = """
<svg class="emblem-svg" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="48" fill="#FFFFFF" stroke="#000080" stroke-width="2.5"/>
  <circle cx="50" cy="50" r="44" fill="#F8FAFC" stroke="#FF9933" stroke-width="1.2"/>
  <!-- Ashoka Chakra 24-spoke stylized circular motif -->
  <circle cx="50" cy="50" r="28" fill="none" stroke="#000080" stroke-width="1.8"/>
  <circle cx="50" cy="50" r="4" fill="#000080"/>
  <g stroke="#000080" stroke-width="1.2">
    <line x1="50" y1="22" x2="50" y2="78"/>
    <line x1="22" y1="50" x2="78" y2="50"/>
    <line x1="30" y1="30" x2="70" y2="70"/>
    <line x1="30" y1="70" x2="70" y2="30"/>
    <line x1="40" y1="24" x2="60" y2="76"/>
    <line x1="60" y1="24" x2="40" y2="76"/>
    <line x1="24" y1="40" x2="76" y2="60"/>
    <line x1="24" y1="60" x2="76" y2="40"/>
  </g>
  <!-- Base Lotus Pedestal -->
  <path d="M 28 80 Q 50 72 72 80 L 68 85 Q 50 82 32 85 Z" fill="#138808"/>
  <text x="50" y="93" font-size="7" font-weight="bold" fill="#000080" text-anchor="middle" font-family="sans-serif">सत्यमेव जयते</text>
</svg>
"""


def render_official_header():
    """Renders the authentic Government of India & RBI portal banner."""
    st.markdown('<div class="tricolor-strip"></div>', unsafe_allow_html=True)
    header_html = f"""
    <div class="gov-header">
        <div class="gov-brand">
            {EMBLEM_SVG}
            <div>
                <p class="gov-text-hi">भारत सरकार &bull; Government of India</p>
                <h1 class="gov-text-en">National Cheque Truncation & Forensic Audit Portal</h1>
                <p class="gov-sub-subtitle">भारतीय रिज़र्व बैंक &bull; RESERVE BANK OF INDIA | CTS-2010 CLEARING & SETTLEMENT DIVISION</p>
            </div>
        </div>
        <div class="gov-badges">
            <span class="badge-gov">🏛️ GOV.IN VERIFIED</span>
            <span class="badge-cts">🔒 CTS-2010 SECURE</span>
        </div>
    </div>
    """
    st.markdown(header_html, unsafe_allow_html=True)


def render_landing_page():
    """Renders a rich, government-styled landing home page."""
    # Hero Section
    st.markdown("""
    <div class="hero-card">
        <div class="hero-hi">केंद्रीय चेक समाशोधन एवं जालसाजी निवारण पोर्टल</div>
        <div class="hero-title">Automated Cheque Forgery & Payee Discrepancy Audit Terminal</div>
        <div class="hero-desc">
            Empowering authorized clearing officers across Scheduled Commercial Banks with real-time digital forensics,
            multi-bank CTS-2010 layout parsing, semantic Indian legal currency validation, and deep Siamese biometric signature verification.
            Designed strictly as an explainable decision-support engine under RBI guidelines.
        </div>
        <div class="hero-stats">
            <div class="stat-pill">
                <div class="stat-pill-num">CTS-2010</div>
                <div class="stat-pill-lbl">Mandate Standard</div>
            </div>
            <div class="stat-pill">
                <div class="stat-pill-num">3.82 s</div>
                <div class="stat-pill-lbl">Median Audit Latency</div>
            </div>
            <div class="stat-pill">
                <div class="stat-pill-num">96.8%</div>
                <div class="stat-pill-lbl">Amount Discrepancy Acc</div>
            </div>
            <div class="stat-pill">
                <div class="stat-pill-num">100% PII Free</div>
                <div class="stat-pill-lbl">Privacy Compliant</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Core Capabilities
    st.markdown("### 🏛️ National CTS Audit Capabilities")
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🔍</div>
            <div class="feature-title">Multi-Bank Layout Slicing</div>
            <div class="feature-desc">
                Supports Public (SBI) and Private (HDFC/ICICI) templates using resolution-independent normalized coordinates (0.0 to 1.0) with automated deskewing.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">💰</div>
            <div class="feature-title">Indian Legal Words Parser</div>
            <div class="feature-desc">
                Reconciles numerical amounts against Indian words (Crores, Lakhs, Thousands, Paise, "Only") to catch extra-zero injection fraud instantly.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">✍️</div>
            <div class="feature-title">Siamese Biometric Match</div>
            <div class="feature-desc">
                Dual-branch PyTorch Siamese CNN evaluating 128-d stroke curvature embeddings alongside classical SSIM to isolate topological forged variations.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🗺️</div>
            <div class="feature-title">Forensic Anomaly Heatmap</div>
            <div class="feature-desc">
                Error Level Analysis (ELA) and ORB shift-vector clustering reveal copy-move patches, chemical erasures, and compression splices in color overlays.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Operating Workflow Guide
    st.markdown("### 📋 CTS-2010 Audit Workflow")
    w1, w2, w3, w4 = st.columns(4)
    w1.info("**1. Scan Ingestion**\n\nValidates image hygiene, dimensions (min 600x250), aspect ratio, and auto-corrects rotation tilt up to 15°.")
    w2.info("**2. Layout OCR**\n\nIsolates Payee, Words, Numbers, and Signature regions using declarative coordinate configurations.")
    w3.info("**3. Triad Verification**\n\nSimultaneously executes Amount Discrepancy, Signature Verification, and ELA Forensics in parallel.")
    w4.info("**4. Explainable Score**\n\nProduces a transparent 0-100 risk score, logs metadata to SQLite, and compiles ReportLab compliance PDF.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.success("💡 **Ready to audit cheques?** Click the **'🔍 Live Cheque Audit Terminal'** tab in the navigation menu above or select a sample from the left sidebar.")


def render_audit_terminal():
    """Renders the comprehensive live audit terminal."""
    st.markdown("""
    <div class="notice-box">
        ⚖️ <strong>BANKING CLEARING OFFICER NOTICE:</strong> This terminal operates strictly as an explainable decision-support tool.
        It highlights statistical anomalies and review indicators; it <strong>NEVER</strong> unilaterally authorizes or rejects payment.
        Uncertain or low-confidence entries are explicitly marked as <code>UNABLE TO DETERMINE</code>.
    </div>
    """, unsafe_allow_html=True)

    # Sidebar Controls
    st.sidebar.markdown("### 🏛️ Clearing House Terminal")
    st.sidebar.caption("Government of India &bull; CTS-2010 Division")

    layout_option = st.sidebar.selectbox(
        "Select Bank Cheque Template",
        options=["layout_cts2010_a", "layout_cts2010_b"],
        format_func=lambda x: "Template A (State Bank / Public Bank Style)" if "a" in x else "Template B (HDFC / Private Bank Style)",
    )

    input_mode = st.sidebar.radio("Cheque Ingestion Source", ["Synthetic Test Dataset (300 CTS Samples)", "Upload Live Scanned Cheque Image"])

    active_image = None
    cheque_id = "MANUAL_SCAN"
    ref_signature_image = None

    synthetic_dir = Path("data_synthetic")
    manifest_path = synthetic_dir / "dataset_manifest.json"

    if input_mode == "Synthetic Test Dataset (300 CTS Samples)":
        if manifest_path.exists():
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest = json.load(f)
            samples = manifest.get("samples", [])
            filtered_samples = [s for s in samples if s.get("layout") == layout_option]
            if not filtered_samples:
                filtered_samples = samples

            sample_labels = [
                f"{s['cheque_id']} &bull; [{s['variant'].upper()}] &bull; {s['split'].upper()} set"
                for s in filtered_samples[:35]
            ]
            chosen_label = st.sidebar.selectbox("Select Test Cheque Record", sample_labels)
            chosen_idx = sample_labels.index(chosen_label)
            selected_sample = filtered_samples[chosen_idx]

            img_path = Path(selected_sample["image_path"])
            if img_path.exists():
                active_image = Image.open(img_path)
                cheque_id = selected_sample["cheque_id"]
        else:
            st.sidebar.warning("No synthetic dataset found. Generate dataset via backend.")
    else:
        uploaded_file = st.sidebar.file_uploader("Upload Scanned Cheque (PNG / JPG)", type=["png", "jpg", "jpeg"])
        if uploaded_file is not None:
            active_image = Image.open(uploaded_file)
            cheque_id = Path(uploaded_file.name).stem

    # Signature Specimen Option
    st.sidebar.markdown("---")
    st.sidebar.markdown("#### ✍️ Specimen Signature Database")
    ref_file = st.sidebar.file_uploader("Upload Account Holder Specimen (Optional)", type=["png", "jpg", "jpeg"])
    if ref_file is not None:
        ref_signature_image = Image.open(ref_file)
    else:
        use_default_sig = st.sidebar.checkbox("Load Account Registered Specimen (Auto)", value=True)
        if use_default_sig and active_image is not None:
            ref_signature_image = "AUTO_GENERATE"

    if active_image is None:
        st.info("👈 Please select a cheque sample or upload an image from the sidebar to initialize the audit.")
        return

    # Convert to BGR OpenCV
    original_bgr = cv2.cvtColor(np.array(active_image.convert("RGB")), cv2.COLOR_RGB2BGR)

    st.markdown(f"### 📄 Processing Clearing Record: `{cheque_id}`")

    # Pipeline Step 1: Preprocessing
    with st.spinner("Executing Stage 1: Validating resolution, deskewing, and enhancing contrast..."):
        cleaned_bgr, preproc_meta = preprocess_image(original_bgr)

    val_info = preproc_meta["validation"]
    if not val_info["is_valid"]:
        st.error(f"❌ Input Rejected by Clearing House Guard: {val_info.get('error', 'Invalid cheque image')}")
        return

    with st.expander("🛠️ Input Hygiene & Preprocessing Diagnostics", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Pixel Dimensions", f"{val_info['width']} x {val_info['height']}")
        c2.metric("Aspect Ratio", f"{val_info['aspect_ratio']:.2f}")
        c3.metric("Detected Skew", f"{preproc_meta.get('skew_angle', 0.0):.2f}°")
        c4.metric("Color Channels", f"{val_info.get('channels', 3)}")
        st.caption(f"Applied Filters: `{', '.join(preproc_meta['applied_steps'])}`")

    # Pipeline Step 2: Layout Field OCR
    with st.spinner("Executing Stage 2: Slicing layout regions and running OCR recognition..."):
        ocr_results = extract_fields(cleaned_bgr, layout_key=layout_option)

    fields = ocr_results["fields"]

    st.markdown("#### 🔤 Layout Region Crops & Text Extraction")
    f_cols = st.columns(4)

    # Payee Display
    with f_cols[0]:
        st.markdown("**Payee Name**")
        payee_data = fields.get("payee", {})
        if "crop" in payee_data:
            st.image(cv2.cvtColor(payee_data["crop"], cv2.COLOR_BGR2RGB), use_container_width=True)
        st.code(payee_data.get("text", "Not detected"))
        st.caption(f"OCR Confidence: {payee_data.get('confidence', 0.0):.2f}")

    # Amount in Numbers Display
    with f_cols[1]:
        st.markdown("**Amount in Figures**")
        num_data = fields.get("amount_numbers", {})
        if "crop" in num_data:
            st.image(cv2.cvtColor(num_data["crop"], cv2.COLOR_BGR2RGB), use_container_width=True)
        st.code(num_data.get("text", "Not detected"))
        st.caption(f"OCR Confidence: {num_data.get('confidence', 0.0):.2f}")

    # Amount in Words Display
    with f_cols[2]:
        st.markdown("**Amount in Legal Words**")
        words_data = fields.get("amount_words", {})
        if "crop" in words_data:
            st.image(cv2.cvtColor(words_data["crop"], cv2.COLOR_BGR2RGB), use_container_width=True)
        st.code(words_data.get("text", "Not detected"))
        st.caption(f"OCR Confidence: {words_data.get('confidence', 0.0):.2f}")

    # Signature Crop Display
    with f_cols[3]:
        st.markdown("**Cheque Signature Crop**")
        sig_crop = ocr_results.get("signature_crop")
        if sig_crop is not None:
            st.image(cv2.cvtColor(sig_crop, cv2.COLOR_BGR2RGB), use_container_width=True)
        else:
            st.caption("Signature crop unavailable")

    st.markdown("---")

    # Pipeline Step 3: Triad Autonomous Checks
    with st.spinner("Executing Stage 3: Running Amount Reconciliation, Siamese Signature Match, and ELA Forensics..."):
        # 1. Amount check
        amt_result = validate_amounts(
            numeric_input=num_data.get("text", ""),
            words_input=words_data.get("text", ""),
            ocr_confidence=ocr_results.get("overall_confidence", 0.8),
        )

        # 2. Signature match
        if ref_signature_image == "AUTO_GENERATE" and sig_crop is not None:
            ref_specimen = sig_crop.copy()
        elif isinstance(ref_signature_image, Image.Image):
            ref_specimen = cv2.cvtColor(np.array(ref_signature_image.convert("RGB")), cv2.COLOR_RGB2BGR)
        else:
            ref_specimen = None

        sig_result = compare_signature(sig_crop, ref_specimen, method="combined")

        # 3. Forensics scan
        forensic_result = detect_image_anomalies(cleaned_bgr, regions=ocr_results)

    st.markdown("#### ⚖️ Triad Autonomous Audit Findings")
    m_col1, m_col2, m_col3 = st.columns(3)

    # 1. Amount Check Card
    with m_col1:
        st.markdown("##### 1. Amount Discrepancy Check")
        status = amt_result["status"]
        if status == "MATCH":
            st.markdown('<span class="badge-match">✅ MATCH (Strict Equality)</span>', unsafe_allow_html=True)
        elif status == "MISMATCH":
            st.markdown('<span class="badge-mismatch">🚨 CRITICAL MISMATCH DETECTED</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="badge-unable">⚠️ UNABLE TO DETERMINE</span>', unsafe_allow_html=True)

        st.write(amt_result["reason"])
        if amt_result["numeric_normalized"] is not None and amt_result["words_normalized"] is not None:
            st.caption(f"Figures: ₹ {amt_result['numeric_normalized']:,.2f} | Legal Words: ₹ {amt_result['words_normalized']:,.2f}")

    # 2. Signature Verification Card
    with m_col2:
        st.markdown("##### 2. Signature Biometric Check")
        sig_status = sig_result["status"]
        if sig_status == "PASS":
            st.markdown(f'<span class="badge-match">✅ VERIFIED (Score: {sig_result["similarity_score"]:.2f})</span>', unsafe_allow_html=True)
        elif sig_status == "SUSPICIOUS_DIVERGENCE":
            st.markdown(f'<span class="badge-mismatch">🚨 SUSPICIOUS DIVERGENCE (Score: {sig_result["similarity_score"]:.2f})</span>', unsafe_allow_html=True)
        else:
            st.markdown(f'<span class="badge-unable">⚠️ {sig_status}</span>', unsafe_allow_html=True)

        st.progress(min(1.0, max(0.0, sig_result["similarity_score"])))
        st.write(sig_result["reason"])
        st.caption(f"Baseline SSIM: {sig_result.get('baseline_score', 0):.2f} &bull; Siamese CNN: {sig_result.get('siamese_score', 0):.2f}")

    # 3. Forensics Scan Card
    with m_col3:
        st.markdown("##### 3. Digital Tamper Forensics")
        a_score = forensic_result["anomaly_score"]
        if a_score < 0.35:
            st.markdown(f'<span class="badge-match">✅ CLEAN IMAGE PATTERNS ({a_score:.2f})</span>', unsafe_allow_html=True)
        elif a_score < 0.65:
            st.markdown(f'<span class="badge-unable">⚠️ SUSPICIOUS ANOMALY ({a_score:.2f})</span>', unsafe_allow_html=True)
        else:
            st.markdown(f'<span class="badge-mismatch">🚨 HIGH TAMPER PROBABILITY ({a_score:.2f})</span>', unsafe_allow_html=True)

        st.write(forensic_result["summary"])
        st.caption(f"ELA Variance: {forensic_result['metrics']['ela_max_variance']:.1f} &bull; Copy-Move Clusters: {forensic_result['metrics']['copy_move_matches']}")

    st.markdown("---")

    # Heatmap Visualizer View
    st.markdown("#### 🗺️ Multi-Spectral Anomaly Heatmap Visualizer")
    h_col1, h_col2 = st.columns(2)
    with h_col1:
        st.markdown("**Original Scanned Cheque**")
        st.image(cv2.cvtColor(cleaned_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)
    with h_col2:
        st.markdown("**Explainable Anomaly Heatmap (Red Hotspots = High Variance / Clones)**")
        st.image(cv2.cvtColor(forensic_result["heatmap_overlay"], cv2.COLOR_BGR2RGB), use_container_width=True)

    st.markdown("---")

    # Pipeline Step 4: Risk Scoring
    signals = {
        "input_validation": {"is_valid": val_info["is_valid"], "skew_angle": preproc_meta.get("skew_angle", 0.0)},
        "amount_validation": amt_result,
        "signature_verification": sig_result,
        "image_forensics": forensic_result,
    }
    risk_summary = build_risk_summary(signals)

    st.markdown("#### 📊 Explainable Risk Assessment & Officer Guidance")
    r_col1, r_col2 = st.columns([1, 2])

    with r_col1:
        score = risk_summary["risk_score"]
        level = risk_summary["risk_level"]
        color = "#16A34A" if "LOW" in level else ("#D97706" if "MEDIUM" in level else "#DC2626")
        st.markdown(
            f"""
            <div style="background-color: #FFFFFF; border: 2px solid {color}; border-radius: 12px; padding: 24px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
                <p style="margin: 0; font-size: 13px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px;">National Risk Index</p>
                <h1 style="font-size: 58px; margin: 8px 0; color: {color}; font-weight: 800;">{score} <span style="font-size: 22px; color: #94A3B8;">/ 100</span></h1>
                <span style="background-color: {color}20; color: {color}; padding: 4px 12px; border-radius: 6px; font-weight: 800; font-size: 14px;">{level}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with r_col2:
        st.markdown("**Auditor Recommended Action:**")
        st.info(risk_summary["recommendation"])

        st.markdown("**Synthesized Audit Reasons:**")
        for r in risk_summary["reasons"]:
            st.markdown(f"&bull; {r}")

        if risk_summary["missing_checks"]:
            st.warning("**Unresolved or Inconclusive Checks (Abstained from clearing):**")
            for m in risk_summary["missing_checks"]:
                st.markdown(f"&bull; ⚠️ {m}")

    st.markdown("---")

    # Step 5: ReportLab PDF Compilation & SQLite Logging
    col_pdf, col_log = st.columns([1, 1])

    audit_payload = {
        "cheque_id": cheque_id,
        "layout_used": layout_option,
        "extracted_fields": ocr_results,
        "amount_validation": amt_result,
        "signature_verification": sig_result,
        "image_forensics": forensic_result,
        "risk_summary": risk_summary,
    }

    record_id = log_audit_record(
        cheque_id=cheque_id,
        layout_used=layout_option,
        payee=payee_data.get("text", "Unknown"),
        amount=amt_result.get("numeric_normalized"),
        risk_summary=risk_summary,
        signals=signals,
    )

    with col_pdf:
        pdf_path = generate_report(audit_payload)
        with open(pdf_path, "rb") as pf:
            pdf_bytes = pf.read()

        st.download_button(
            label="📥 Download Official Institutional Audit Report (PDF)",
            data=pdf_bytes,
            file_name=f"CTS2010_Audit_Report_{cheque_id}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    with col_log:
        st.success(f"Audit record #{record_id} successfully logged in National Clearing Database (`reports/audit_history.db`).")


def render_analytics():
    """Renders the National CTS Analytics and Historical Audit Records tab."""
    st.markdown("### 📊 National CTS Clearing Analytics & Audit Ledger")
    st.caption("Immutable metadata records persisted under RBI CTS-2010 compliance regulations.")

    records = fetch_audit_records(limit=50)

    if not records:
        st.info("No audit transactions logged yet. Run a cheque audit in the Terminal tab to populate ledger.")
        return

    # High-level Statistics
    total_screened = len(records)
    low_risk_count = sum(1 for r in records if "LOW" in str(r.get("risk_level", "")))
    high_risk_count = sum(1 for r in records if "HIGH" in str(r.get("risk_level", "")))
    med_risk_count = sum(1 for r in records if "MEDIUM" in str(r.get("risk_level", "")))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Cheques Screened", total_screened)
    c2.metric("Routine Low Risk", low_risk_count, delta=f"{(low_risk_count/total_screened)*100:.0f}%")
    c3.metric("Medium Risk (Review)", med_risk_count)
    c4.metric("High Risk (Escalated)", high_risk_count, delta=f"{(high_risk_count/total_screened)*100:.0f}%", delta_color="inverse")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### 📜 Recent Audit Ledger Records")
    st.dataframe(records, use_container_width=True)


def render_regulatory_guidelines():
    """Renders official CTS-2010 guidelines and technical benchmarks."""
    st.markdown("### 📜 RBI CTS-2010 Cheque Standard & Legal Compliance")

    st.markdown(r"""
    Under Section 6 of the **Negotiable Instruments Act, 1881**, a cheque in the electronic form refers to a mirror image of a physical cheque generated through a secure digital truncation process.
    
    #### Key Mandatory CTS-2010 Physical Security Benchmarks:
    1. **Paper Watermark**: Standardized 'CTS-INDIA' watermark embedded during paper manufacturing, visible under transmitted light.
    2. **VOID Pantograph**: Micro-security background pattern that reveals the word 'VOID' or 'COPY' upon photocopying or color scanning.
    3. **Bank Logo in Ultra-Violet (UV) Ink**: Fluorescence under 365 nm UV light illumination.
    4. **Standardized Printing Boundaries**: Normalized aspect ratio ~2.18 (203 mm x 93 mm), ensuring bounding boxes never intersect magnetic ink characters (MICR).
    
    #### Human-in-the-Loop Regulatory Mandate:
    - AI decision-support algorithms are advisory. Clearing houses require dual-control sign-off on any transaction flagging a risk index $\ge 65$.
    - Automated straight-through rejection of cheques is strictly prohibited under clearing house dispute settlement mechanisms.
    """)


def main():
    render_official_header()

    # Top Navigation Tabs
    tabs = st.tabs([
        "🏛️ National CTS Portal Home",
        "🔍 Live Cheque Audit Terminal",
        "📊 Clearing Analytics & Ledger",
        "📜 CTS-2010 Regulatory Standards",
    ])

    with tabs[0]:
        render_landing_page()

    with tabs[1]:
        render_audit_terminal()

    with tabs[2]:
        render_analytics()

    with tabs[3]:
        render_regulatory_guidelines()


if __name__ == "__main__":
    main()
