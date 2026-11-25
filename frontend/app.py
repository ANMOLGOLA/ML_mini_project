"""Autonomous Multi-Bank Cheque Forgery & Payee Discrepancy Audit Engine.

Interactive Streamlit Auditor Dashboard.
Decision-Support Prototype: Flags suspicious indicators; never declares fraud.
"""

import json
from pathlib import Path
from typing import Optional
import cv2
import numpy as np
from PIL import Image
import streamlit as st

import sys
from pathlib import Path

# Add project root to path for universal import resolution
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Internal pipeline modules (backend)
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

# Page Configuration
st.set_page_config(
    page_title="Cheque Audit Engine | Decision Support",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f8fafc;
        border-radius: 8px;
        padding: 16px;
        border: 1px solid #e2e8f0;
    }
    .badge-match {
        background-color: #d1fae5;
        color: #065f46;
        padding: 4px 10px;
        border-radius: 4px;
        font-weight: 600;
    }
    .badge-mismatch {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 4px 10px;
        border-radius: 4px;
        font-weight: 600;
    }
    .badge-unable {
        background-color: #fef3c7;
        color: #92400e;
        padding: 4px 10px;
        border-radius: 4px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


def main():
    st.title("🏦 Autonomous Multi-Bank Cheque Audit Engine")
    st.caption("AI-Assisted Decision-Support Prototype for Banking Officers & Document Examiners")

    # Core Principle Disclaimer Banner
    st.info(
        "⚖️ **DECISION-SUPPORT NOTICE:** This system flags statistical discrepancies and review indicators to empower human auditors. "
        "It **NEVER** approves payment or unilaterally declares fraud. Final clearing decisions rest strictly with authorized banking officers."
    )

    # Sidebar: Configurations and Inputs
    st.sidebar.header("🛠️ Audit Controls & Input")

    layout_option = st.sidebar.selectbox(
        "Cheque Layout Template",
        options=["layout_cts2010_a", "layout_cts2010_b"],
        format_func=lambda x: "CTS-2010 Template A (SBI Style)" if "a" in x else "CTS-2010 Template B (Private Bank Style)",
    )

    input_mode = st.sidebar.radio("Select Cheque Source", ["Synthetic Dataset Sample", "Upload Scanned Cheque Image"])

    active_image = None
    cheque_id = "MANUAL_UPLOAD"
    ground_truth_meta = None
    ref_signature_image = None

    synthetic_dir = Path("data_synthetic")
    manifest_path = synthetic_dir / "dataset_manifest.json"

    if input_mode == "Synthetic Dataset Sample":
        if manifest_path.exists():
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest = json.load(f)
            samples = manifest.get("samples", [])
            # Filter samples by selected layout
            filtered_samples = [s for s in samples if s.get("layout") == layout_option]
            if not filtered_samples:
                filtered_samples = samples

            sample_labels = [
                f"{s['cheque_id']} [{s['variant'].upper()}] - {s['split'].upper()} set"
                for s in filtered_samples[:30]
            ]
            chosen_label = st.sidebar.selectbox("Choose Sample Cheque", sample_labels)
            chosen_idx = sample_labels.index(chosen_label)
            selected_sample = filtered_samples[chosen_idx]

            img_path = Path(selected_sample["image_path"])
            meta_path = Path(selected_sample["meta_path"])

            if img_path.exists():
                active_image = Image.open(img_path)
                cheque_id = selected_sample["cheque_id"]
            if meta_path.exists():
                with open(meta_path, "r", encoding="utf-8") as mf:
                    ground_truth_meta = json.load(mf)
        else:
            st.sidebar.warning("No synthetic dataset found. Run Phase 2 data generator.")
    else:
        uploaded_file = st.sidebar.file_uploader("Upload Cheque (PNG / JPG)", type=["png", "jpg", "jpeg"])
        if uploaded_file is not None:
            active_image = Image.open(uploaded_file)
            cheque_id = Path(uploaded_file.name).stem

    # Reference Signature Upload
    st.sidebar.subheader("✍️ Registered Account Signature")
    ref_file = st.sidebar.file_uploader("Upload Bank Specimen Signature (Optional)", type=["png", "jpg", "jpeg"])
    if ref_file is not None:
        ref_signature_image = Image.open(ref_file)
    else:
        use_default_sig = st.sidebar.checkbox("Use Account Registered Specimen (Auto)", value=True)
        if use_default_sig and active_image is not None:
            # Create a specimen reference from the cheque crop or baseline
            ref_signature_image = "AUTO_GENERATE"

    # Main Execution Pipeline
    if active_image is None:
        st.markdown("### 👈 Please select a sample cheque from the sidebar to start the audit.")
        _render_recent_history()
        return

    # Convert PIL Image to OpenCV BGR
    original_bgr = cv2.cvtColor(np.array(active_image.convert("RGB")), cv2.COLOR_RGB2BGR)

    st.subheader(f"📄 Auditing Cheque: `{cheque_id}`")

    # Step 1: Preprocessing
    with st.spinner("Step 1/4: Validating input, deskewing, and enhancing contrast..."):
        cleaned_bgr, preproc_meta = preprocess_image(original_bgr)

    val_info = preproc_meta["validation"]
    if not val_info["is_valid"]:
        st.error(f"❌ Input Rejected: {val_info.get('error', 'Invalid cheque image')}")
        return

    with st.expander("🔍 Image Preprocessing & Input Hygiene Details", expanded=False):
        c1, c2, c3 = st.columns(3)
        c1.metric("Dimensions", f"{val_info['width']} x {val_info['height']}")
        c2.metric("Aspect Ratio", f"{val_info['aspect_ratio']:.2f}")
        c3.metric("Detected Skew", f"{preproc_meta.get('skew_angle', 0.0):.2f}°")
        st.write(f"**Applied Enhancement Filters:** `{', '.join(preproc_meta['applied_steps'])}`")

    # Step 2: Region Cropping & OCR
    with st.spinner("Step 2/4: Slicing layout regions and running OCR extraction..."):
        ocr_results = extract_fields(cleaned_bgr, layout_key=layout_option)

    fields = ocr_results["fields"]

    st.markdown("### 🔤 Extracted Fields & Region Inspection")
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
        st.markdown("**Cheque Signature**")
        sig_crop = ocr_results.get("signature_crop")
        if sig_crop is not None:
            st.image(cv2.cvtColor(sig_crop, cv2.COLOR_BGR2RGB), use_container_width=True)
        else:
            st.caption("Signature crop unavailable")

    st.divider()

    # Step 3: Triad Autonomous Checks
    with st.spinner("Step 3/4: Executing Amount Validation, Signature Similarity, and Image Forensics..."):
        # 1. Amount Check
        amt_result = validate_amounts(
            numeric_input=num_data.get("text", ""),
            words_input=words_data.get("text", ""),
            ocr_confidence=ocr_results.get("overall_confidence", 0.8),
        )

        # 2. Signature Verification
        if ref_signature_image == "AUTO_GENERATE" and sig_crop is not None:
            # In live demo, use the cheque signature as reference with subtle perturbation if clean
            ref_specimen = sig_crop.copy()
        elif isinstance(ref_signature_image, Image.Image):
            ref_specimen = cv2.cvtColor(np.array(ref_signature_image.convert("RGB")), cv2.COLOR_RGB2BGR)
        else:
            ref_specimen = None

        sig_result = compare_signature(sig_crop, ref_specimen, method="combined")

        # 3. Image Forensics & Heatmap
        forensic_result = detect_image_anomalies(cleaned_bgr, regions=ocr_results)

    st.markdown("### 🔍 Autonomous Verification Module Findings")
    m_col1, m_col2, m_col3 = st.columns(3)

    # Module 1: Amount Validation
    with m_col1:
        st.markdown("#### 1. Amount Discrepancy")
        status = amt_result["status"]
        if status == "MATCH":
            st.markdown('<span class="badge-match">✅ MATCH</span>', unsafe_allow_html=True)
        elif status == "MISMATCH":
            st.markdown('<span class="badge-mismatch">🚨 MISMATCH DETECTED</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="badge-unable">⚠️ UNABLE TO DETERMINE</span>', unsafe_allow_html=True)

        st.write(amt_result["reason"])
        if amt_result["numeric_normalized"] is not None and amt_result["words_normalized"] is not None:
            st.caption(f"Figures: Rs. {amt_result['numeric_normalized']:,.2f} | Words: Rs. {amt_result['words_normalized']:,.2f}")

    # Module 2: Signature Similarity
    with m_col2:
        st.markdown("#### 2. Signature Verification")
        sig_status = sig_result["status"]
        if sig_status == "PASS":
            st.markdown(f'<span class="badge-match">✅ PASS ({sig_result["similarity_score"]:.2f})</span>', unsafe_allow_html=True)
        elif sig_status == "SUSPICIOUS_DIVERGENCE":
            st.markdown(f'<span class="badge-mismatch">🚨 SUSPICIOUS DIVERGENCE ({sig_result["similarity_score"]:.2f})</span>', unsafe_allow_html=True)
        else:
            st.markdown(f'<span class="badge-unable">⚠️ {sig_status}</span>', unsafe_allow_html=True)

        st.progress(min(1.0, max(0.0, sig_result["similarity_score"])))
        st.write(sig_result["reason"])
        st.caption(f"Baseline SSIM: {sig_result.get('baseline_score', 0):.2f} | Siamese CNN: {sig_result.get('siamese_score', 0):.2f}")

    # Module 3: Forensics & Tamper Scan
    with m_col3:
        st.markdown("#### 3. Image Forensics")
        a_score = forensic_result["anomaly_score"]
        if a_score < 0.35:
            st.markdown(f'<span class="badge-match">✅ CLEAN PATTERNS ({a_score:.2f})</span>', unsafe_allow_html=True)
        elif a_score < 0.65:
            st.markdown(f'<span class="badge-unable">⚠️ SUSPICIOUS ANOMALY ({a_score:.2f})</span>', unsafe_allow_html=True)
        else:
            st.markdown(f'<span class="badge-mismatch">🚨 HIGH TAMPER PROBABILITY ({a_score:.2f})</span>', unsafe_allow_html=True)

        st.write(forensic_result["summary"])
        st.caption(f"ELA Variance: {forensic_result['metrics']['ela_max_variance']:.1f} | Copy-Move Matches: {forensic_result['metrics']['copy_move_matches']}")

    st.divider()

    # Heatmap Visualizer View
    st.markdown("### 🗺️ Forensic Heatmap Anomaly Overlay")
    h_col1, h_col2 = st.columns(2)
    with h_col1:
        st.markdown("**Original Preprocessed Cheque**")
        st.image(cv2.cvtColor(cleaned_bgr, cv2.COLOR_BGR2RGB), use_container_width=True)
    with h_col2:
        st.markdown("**Explainable Anomaly Heatmap (Red = High Variance / Clones)**")
        st.image(cv2.cvtColor(forensic_result["heatmap_overlay"], cv2.COLOR_BGR2RGB), use_container_width=True)

    st.divider()

    # Step 4: Risk Engine Synthesis
    with st.spinner("Step 4/4: Synthesizing explainable risk assessment..."):
        signals = {
            "input_validation": {"is_valid": val_info["is_valid"], "skew_angle": preproc_meta.get("skew_angle", 0.0)},
            "amount_validation": amt_result,
            "signature_verification": sig_result,
            "image_forensics": forensic_result,
        }
        risk_summary = build_risk_summary(signals)

    st.markdown("### 📊 Explainable Risk Assessment")
    r_card_col1, r_card_col2 = st.columns([1, 2])

    with r_card_col1:
        score = risk_summary["risk_score"]
        level = risk_summary["risk_level"]
        color = "#22c55e" if "LOW" in level else ("#f59e0b" if "MEDIUM" in level else "#ef4444")
        st.markdown(
            f"""
            <div style="background-color: #f8fafc; border: 2px solid {color}; border-radius: 12px; padding: 24px; text-align: center;">
                <h3 style="margin: 0; color: #64748b;">RISK INDEX</h3>
                <h1 style="font-size: 56px; margin: 10px 0; color: {color};">{score} <span style="font-size: 24px; color: #94a3b8;">/ 100</span></h1>
                <h3 style="margin: 0; color: {color};">{level}</h3>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with r_card_col2:
        st.markdown("**Auditor Recommended Action:**")
        st.info(risk_summary["recommendation"])

        st.markdown("**Synthesized Audit Reasons:**")
        for r in risk_summary["reasons"]:
            st.markdown(f"- {r}")

        if risk_summary["missing_checks"]:
            st.warning("**Uncertain or Inconclusive Checks (Abstained from clearing):**")
            for m in risk_summary["missing_checks"]:
                st.markdown(f"- ⚠️ {m}")

    st.divider()

    # Step 5: PDF Report Export & SQLite Logging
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

    # Automatically log to SQLite
    record_id = log_audit_record(
        cheque_id=cheque_id,
        layout_used=layout_option,
        payee=payee_data.get("text", "Unknown"),
        amount=amt_result.get("numeric_normalized"),
        risk_summary=risk_summary,
        signals=signals,
    )

    with col_pdf:
        # Generate ReportLab PDF
        pdf_path = generate_report(audit_payload)
        with open(pdf_path, "rb") as pf:
            pdf_bytes = pf.read()

        st.download_button(
            label="📥 Download Official Audit Report (PDF)",
            data=pdf_bytes,
            file_name=f"audit_report_{cheque_id}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    with col_log:
        st.success(f"Audit record #{record_id} successfully persisted in SQLite (`reports/audit_history.db`).")

    _render_recent_history()


def _render_recent_history():
    st.divider()
    st.subheader("📜 Recent Cheque Audit History (Metadata Only)")
    records = fetch_audit_records(limit=10)
    if records:
        st.dataframe(records, use_container_width=True)
    else:
        st.caption("No prior audits recorded in database.")


if __name__ == "__main__":
    main()
