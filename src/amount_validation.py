"""Indian Legal Amount in Words and Numeric Amount Validation Engine.

Contract:
    validate_amounts(numeric, words) -> normalized values + status

Accurately normalizes Indian currency figures (e.g. '₹ 50,000/-', 'Rs. 1,25,000.00')
and parses Indian legal words including Crores, Lakhs, Thousands, Hundreds, and Paise.
Produces strictly one of: MATCH, MISMATCH, or UNABLE_TO_DETERMINE.
Abstains gracefully when OCR confidence is low or text is ambiguous.
"""

import re
from typing import Dict, Any, Optional, List

# Word-to-number mappings
UNIT_MAP = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
}

TENS_MAP = {
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}

SCALE_MAP = {
    "crore": 10000000,
    "crores": 10000000,
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "thousand": 1000,
    "thousands": 1000,
    "hundred": 100,
    "hundreds": 100,
}


def normalize_numeric_amount(raw_text: Optional[str]) -> Optional[float]:
    """Extracts and normalizes a float amount from noisy OCR text.

    Examples:
        'Rs. 50,000/-' -> 50000.0
        '₹ 1,25,000.50' -> 125000.5
        '**75000/-' -> 75000.0
    """
    if not raw_text or not isinstance(raw_text, str):
        return None

    cleaned = raw_text.strip().replace("\n", " ")

    # Strip currency symbols and common cheque padding characters
    cleaned = re.sub(r"[₹$€£]", "", cleaned)
    cleaned = re.sub(r"(?i)\b(rs\.?|inr|rupees)\b", "", cleaned)
    cleaned = re.sub(r"[\/\-\*\#]", "", cleaned).strip()

    # If the text has significant alphabetic words remaining, it's not a numeric field
    letters_only = re.sub(r"[^a-zA-Z]", "", cleaned)
    if len(letters_only) > 3 and not re.search(r"\d", cleaned):
        return None

    # Replace OCR 'O' or 'o' with '0' only if adjacent to digits or in a digit cluster
    cleaned = re.sub(r"(?<=\d)[oO]", "0", cleaned)
    cleaned = re.sub(r"[oO](?=\d)", "0", cleaned)
    cleaned = re.sub(r"^([oO]+)(?=\d)", "0", cleaned)
    cleaned = re.sub(r"(?<=\d)([oO]+)$", "0", cleaned)

    # Clean whitespace and commas
    cleaned = cleaned.replace(" ", "").replace(",", "")

    # Match positive decimal or integer number
    match = re.search(r"(\d+(\.\d+)?)", cleaned)
    if not match:
        return None

    try:
        val = float(match.group(1))
        return val if val >= 0 else None
    except ValueError:
        return None


def _parse_sub_hundred(tokens: List[str]) -> int:
    """Helper to parse compound numbers less than 100 (e.g. ['fifty', 'four'])."""
    total = 0
    for tok in tokens:
        if tok in TENS_MAP:
            total += TENS_MAP[tok]
        elif tok in UNIT_MAP:
            total += UNIT_MAP[tok]
    return total


def parse_indian_words_to_number(raw_words: Optional[str]) -> Optional[float]:
    """Parses Indian legal currency wording into numerical value.

    Supports:
        - Crores, Lakhs/Lacs, Thousands, Hundreds
        - 'Only', 'and', 'paise'
        - e.g., 'One Lakh Twenty Five Thousand Only' -> 125000.0
        - e.g., 'Fifty Thousand and Fifty Paise Only' -> 50000.50
    """
    if not raw_words or not isinstance(raw_words, str):
        return None

    text = raw_words.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    tokens = text.split()

    # Filter out stopwords
    ignore_words = {"rupees", "rupee", "only", "the", "sum", "of"}
    tokens = [t for t in tokens if t not in ignore_words]

    if not tokens:
        return None

    # Identify paise component: in standard English, "and X paise only" or "X paise"
    main_tokens = []
    paise_tokens = []
    
    if "paise" in tokens or "paisa" in tokens:
        p_idx = tokens.index("paise") if "paise" in tokens else tokens.index("paisa")
        # Tokens before 'paise' after the last 'and' (or immediately preceding)
        start_idx = p_idx - 1
        while start_idx >= 0 and tokens[start_idx] not in ("and", "crore", "crores", "lakh", "lakhs", "lac", "lacs", "thousand", "thousands", "hundred", "hundreds"):
            start_idx -= 1
        # Everything from start_idx + 1 to p_idx is paise tokens
        paise_tokens = [t for t in tokens[start_idx + 1:p_idx] if t != "and"]
        # main tokens are everything before start_idx + 1
        main_tokens = [t for t in tokens[:start_idx + 1] if t != "and"]
    else:
        main_tokens = [t for t in tokens if t != "and"]

    total_rupees = 0
    current_chunk = 0
    valid_word_found = False

    for tok in main_tokens:
        if tok in SCALE_MAP:
            scale = SCALE_MAP[tok]
            if current_chunk == 0:
                current_chunk = 1
            total_rupees += current_chunk * scale
            current_chunk = 0
            valid_word_found = True
        elif tok in TENS_MAP:
            current_chunk += TENS_MAP[tok]
            valid_word_found = True
        elif tok in UNIT_MAP:
            current_chunk += UNIT_MAP[tok]
            valid_word_found = True
        else:
            continue

    total_rupees += current_chunk

    total_paise = 0.0
    if paise_tokens:
        p_val = _parse_sub_hundred(paise_tokens)
        if p_val > 0:
            total_paise = p_val / 100.0
            valid_word_found = True

    if not valid_word_found:
        return None

    return round(float(total_rupees) + total_paise, 2)


def validate_amounts(
    numeric_input: Any,
    words_input: Any,
    min_ocr_confidence: float = 0.40,
    ocr_confidence: Optional[float] = None,
) -> Dict[str, Any]:
    """Function Contract:
        validate_amounts(numeric, words) -> normalized values + status

    Returns:
        {
            "status": "MATCH" | "MISMATCH" | "UNABLE_TO_DETERMINE",
            "numeric_normalized": Optional[float],
            "words_normalized": Optional[float],
            "numeric_raw": Any,
            "words_raw": Any,
            "difference": Optional[float],
            "reason": str,
        }
    """
    # 1. OCR Confidence Guard: Abstain if OCR confidence is too low
    if ocr_confidence is not None and ocr_confidence < min_ocr_confidence:
        return {
            "status": "UNABLE_TO_DETERMINE",
            "numeric_normalized": None,
            "words_normalized": None,
            "numeric_raw": numeric_input,
            "words_raw": words_input,
            "difference": None,
            "reason": f"OCR confidence ({ocr_confidence:.2f}) below minimum threshold ({min_ocr_confidence:.2f}).",
        }

    # 2. Extract and parse both representations
    num_str = str(numeric_input) if numeric_input is not None else ""
    words_str = str(words_input) if words_input is not None else ""

    norm_num = normalize_numeric_amount(num_str)
    norm_words = parse_indian_words_to_number(words_str)

    # 3. Handle inability to parse
    if norm_num is None or norm_words is None:
        reasons = []
        if norm_num is None:
            reasons.append(f"unparseable numeric amount ('{num_str}')")
        if norm_words is None:
            reasons.append(f"unparseable words amount ('{words_str}')")

        return {
            "status": "UNABLE_TO_DETERMINE",
            "numeric_normalized": norm_num,
            "words_normalized": norm_words,
            "numeric_raw": numeric_input,
            "words_raw": words_input,
            "difference": None,
            "reason": "Unable to determine: " + ", ".join(reasons) + ".",
        }

    # 4. Compare parsed values
    diff = round(abs(norm_num - norm_words), 2)
    if diff == 0.0:
        return {
            "status": "MATCH",
            "numeric_normalized": norm_num,
            "words_normalized": norm_words,
            "numeric_raw": numeric_input,
            "words_raw": words_input,
            "difference": 0.0,
            "reason": f"Amounts strictly match: Rs. {norm_num:,.2f}.",
        }
    else:
        return {
            "status": "MISMATCH",
            "numeric_normalized": norm_num,
            "words_normalized": norm_words,
            "numeric_raw": numeric_input,
            "words_raw": words_input,
            "difference": diff,
            "reason": f"Amount discrepancy detected! Figures state {norm_num:,.2f} while words state {norm_words:,.2f} (diff: {diff:,.2f}).",
        }
