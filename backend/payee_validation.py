"""Payee Fuzzy Matching Engine (F11) using RapidFuzz.

Compares OCR-extracted payee text against an optional expected payee name
to flag payee alteration attacks while tolerating minor OCR character noise.
"""

import re
from typing import Any, Dict, Optional

from rapidfuzz import fuzz


def _clean_payee_text(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\s]", " ", text or "")
    return re.sub(r"\s+", " ", cleaned).strip().lower()


def validate_payee(
    extracted_payee: Optional[str],
    expected_payee: Optional[str] = None,
    match_threshold: float = 0.85,
    suspicious_threshold: float = 0.65,
) -> Dict[str, Any]:
    """Compares OCR-extracted payee against optional expected payee using RapidFuzz."""
    if not expected_payee or not expected_payee.strip():
        return {
            "status": "NO_EXPECTED_PAYEE",
            "similarity_score": None,
            "extracted_payee": extracted_payee or "",
            "expected_payee": None,
            "reason": "No expected payee supplied for cross-verification.",
        }

    clean_ext = _clean_payee_text(extracted_payee or "")
    clean_exp = _clean_payee_text(expected_payee)

    if not clean_ext:
        return {
            "status": "UNABLE_TO_DETERMINE",
            "similarity_score": 0.0,
            "extracted_payee": extracted_payee or "",
            "expected_payee": expected_payee,
            "reason": "Extracted payee text is empty or unreadable.",
        }

    score_token = fuzz.token_sort_ratio(clean_ext, clean_exp) / 100.0
    score_wratio = fuzz.WRatio(clean_ext, clean_exp) / 100.0
    sim = round(max(score_token, score_wratio * 0.95), 3)

    if sim >= match_threshold:
        status = "MATCH"
        reason = f"Payee '{extracted_payee}' matches expected '{expected_payee}' (similarity: {sim:.2f})."
    elif sim >= suspicious_threshold:
        status = "PARTIAL_SUSPICIOUS"
        reason = f"Payee partial divergence: extracted '{extracted_payee}' vs expected '{expected_payee}' (similarity: {sim:.2f})."
    else:
        status = "MISMATCH"
        reason = f"Payee discrepancy detected! Extracted '{extracted_payee}' vs expected '{expected_payee}' (similarity: {sim:.2f})."

    return {
        "status": status,
        "similarity_score": sim,
        "extracted_payee": extracted_payee or "",
        "expected_payee": expected_payee,
        "reason": reason,
    }
