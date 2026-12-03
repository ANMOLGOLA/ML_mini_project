"""PDF Audit Report Generator using ReportLab.

Contract:
    generate_report(audit_result) -> PDF_file_path

Generates an institutional, explainable audit report detailing:
- Cheque metadata and extracted values
- Results of Amount, Signature, and Forensic verification
- Risk score, level, transparent reasoning, and missing checks
- Clear decision-support disclaimer (never approves/rejects unilaterally)
"""

from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)


def generate_report(
    audit_result: Dict[str, Any],
    output_path: Optional[str] = None,
) -> str:
    """Function Contract:
        generate_report(audit_result) -> PDF path

    Generates a professional decision-support PDF report.
    """
    if output_path is None:
        out_dir = Path("reports")
        out_dir.mkdir(parents=True, exist_ok=True)
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        cid = audit_result.get("cheque_id", "UNKNOWN")
        output_path = str(out_dir / f"audit_report_{cid}_{timestamp_str}.pdf")

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1A365D"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#4A5568"),
    )
    disclaimer_style = ParagraphStyle(
        "Disclaimer",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#C53030"),
        backColor=colors.HexColor("#FFF5F5"),
        borderPadding=6,
        spaceAfter=12,
    )
    h2_style = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#2B6CB0"),
        spaceBefore=10,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#2D3748"),
    )

    story = []

    # 1. Header
    story.append(Paragraph("AUTONOMOUS MULTI-BANK CHEQUE AUDIT ENGINE", title_style))
    story.append(Paragraph(f"Forensic Decision-Support Audit Report &bull; Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", subtitle_style))
    story.append(Spacer(1, 8))

    # 2. Mandatory Core Principle Disclaimer
    disclaimer_text = (
        "<b>DECISION-SUPPORT NOTICE:</b> This document provides AI-assisted anomaly indicators for human banking officer review. "
        "This engine NEVER unilaterally approves, rejects, or declares fraud. The risk score reflects indicator severity, not fraud probability."
    )
    story.append(Paragraph(disclaimer_text, disclaimer_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E0"), spaceAfter=10))

    # 3. Cheque & Metadata Summary Table
    story.append(Paragraph("1. Cheque Details & Extracted OCR Metadata", h2_style))
    fields = audit_result.get("extracted_fields", {}).get("fields", {})

    meta_data = [
        ["Cheque ID:", audit_result.get("cheque_id", "N/A"), "Layout Template:", audit_result.get("layout_used", "N/A")],
        ["Extracted Payee:", fields.get("payee", {}).get("text", "N/A"), "Date:", fields.get("date", {}).get("text", "N/A")],
        ["Amount (Figures):", fields.get("amount_numbers", {}).get("text", "N/A"), "Amount (Words):", fields.get("amount_words", {}).get("text", "N/A")],
        ["MICR Band:", fields.get("micr_band", {}).get("text", "N/A"), "Bank Stamp:", fields.get("stamp", {}).get("text", "N/A")],
    ]
    t_meta = Table(meta_data, colWidths=[110, 160, 110, 160])
    t_meta.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#4A5568")),
        ("TEXTCOLOR", (2, 0), (2, -1), colors.HexColor("#4A5568")),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F7FAFC")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 10))

    # 4. Audit Findings Table (Triad Checks)
    story.append(Paragraph("2. Autonomous Verification Module Findings", h2_style))

    amt_val = audit_result.get("amount_validation", {})
    payee_val = audit_result.get("payee_validation", {})
    sig_val = audit_result.get("signature_verification", {})
    forensics = audit_result.get("image_forensics", {})

    # Status Colors
    def get_color(status: str):
        if status in ("MATCH", "PASS"):
            return colors.HexColor("#22543D")  # Green
        elif status in ("MISMATCH", "SUSPICIOUS_DIVERGENCE"):
            return colors.HexColor("#742A2A")  # Red
        else:
            return colors.HexColor("#7B341E")  # Orange/Yellow

    findings_data = [
        ["Module Check", "Status / Metric", "Key Findings & Details"],
        [
            "Amount Discrepancy Check",
            amt_val.get("status", "UNABLE_TO_DETERMINE"),
            Paragraph(amt_val.get("reason", "N/A"), body_style),
        ],
        [
            "Payee Fuzzy Verification",
            payee_val.get("status", "NO_EXPECTED_PAYEE"),
            Paragraph(payee_val.get("reason", "No expected payee supplied."), body_style),
        ],
        [
            "Signature Verification",
            f"{sig_val.get('status', 'UNABLE_TO_DETERMINE')} ({sig_val.get('similarity_score', 0):.2f})",
            Paragraph(sig_val.get("reason", "N/A"), body_style),
        ],
        [
            "Image Forensics & Tamper",
            f"Anomaly Index: {forensics.get('anomaly_score', 0):.2f}",
            Paragraph(f"{forensics.get('summary', 'N/A')}. Flagged: {len(forensics.get('flagged_regions', []))} indicator(s).", body_style),
        ],
    ]

    t_findings = Table(findings_data, colWidths=[140, 130, 270])
    t_findings.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EDF2F7")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1A202C")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_findings)
    story.append(Spacer(1, 10))

    # 5. Risk Assessment & Score Summary Card
    story.append(Paragraph("3. Explainable Risk Assessment", h2_style))
    risk = audit_result.get("risk_summary", {})
    score = risk.get("risk_score", 0)
    level = risk.get("risk_level", "UNKNOWN")

    level_color = "#38A169" if "LOW" in level else ("#DD6B20" if "MEDIUM" in level else "#E53E3E")

    score_card_data = [
        [
            Paragraph(f"<font size=16 color='{level_color}'><b>{score} / 100</b></font><br/><b>{level}</b>", body_style),
            Paragraph(f"<b>Officer Recommendation:</b><br/>{risk.get('recommendation', 'N/A')}", body_style)
        ]
    ]
    t_score = Table(score_card_data, colWidths=[140, 400])
    t_score.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F7FAFC")),
        ("BOX", (0, 0), (-1, -1), 1.5, colors.HexColor(level_color)),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t_score)
    story.append(Spacer(1, 10))

    # 6. Detailed Reasoning Points
    story.append(Paragraph("<b>Synthesized Audit Factors:</b>", body_style))
    for reason in risk.get("reasons", []):
        story.append(Paragraph(f"&bull; {reason}", body_style))

    # 7. Explicit Missing Checks (Audit Integrity)
    missing = risk.get("missing_checks", [])
    if missing:
        story.append(Spacer(1, 6))
        story.append(Paragraph("<b>Uncertain or Missing Checks (Abstained from clearing):</b>", body_style))
        for m in missing:
            story.append(Paragraph(f"<font color='#C53030'>&bull; [UNRESOLVED] {m}</font>", body_style))

    # Build PDF
    doc.build(story)
    return str(Path(output_path).resolve())
