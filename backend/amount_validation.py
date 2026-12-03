"""Indian Legal Amount in Words (English & Hindi) and Numeric Amount Validation Engine.

Contract:
    validate_amounts(numeric, words) -> normalized values + status

Supports:
- English Indian legal wording (Crores, Lakhs/Lacs, Thousands, Hundreds, Paise)
- Hindi Devanagari wording (करोड़, लाख, हज़ार/हजार, सौ, पैसे, एक-निन्यानवे) & Devanagari digits (०-९)
- Transliterated Hindi wording (ek, do, barah, paanch, sau, hazaar, lakh, crore)
Produces strictly one of: MATCH, MISMATCH, or UNABLE_TO_DETERMINE.
"""

import re
from typing import Any, Dict, List, Optional

# English word-to-number mappings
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

# Hindi Devanagari + Transliterated mappings
HINDI_NUM_MAP: Dict[str, int] = {
    # Devanagari 0-99
    "शून्य": 0, "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5,
    "छह": 6, "छः": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10,
    "ग्यारह": 11, "बारह": 12, "तेरह": 13, "चौदह": 14, "पंद्रह": 15, "पन्द्रह": 15,
    "सोलह": 16, "सत्रह": 17, "अठारह": 18, "उन्नीस": 19, "बीस": 20,
    "इक्कीस": 21, "बाईस": 22, "तेईस": 23, "चौबीस": 24, "पच्चीस": 25,
    "छब्बीस": 26, "सत्ताईस": 27, "अट्ठाईस": 28, "उनतीस": 29, "तीस": 30,
    "इकतीस": 31, "बत्तीस": 32, "तैंतीस": 33, "चौंतीस": 34, "पैंतीस": 35,
    "छत्तीस": 36, "सैंतीस": 37, "अड़तीस": 38, "उनतालीस": 39, "चालीस": 40,
    "इकतालीस": 41, "बयालीस": 42, "तैंतालीस": 43, "चवालीस": 44, "पैंतालीस": 45,
    "छियालीस": 46, "सैंतालीस": 47, "अड़तालीस": 48, "उनचास": 49, "पचास": 50,
    "इक्यावन": 51, "बावन": 52, "तिरपन": 53, "चौवन": 54, "पचपन": 55,
    "छप्पन": 56, "सत्तावन": 57, "अट्ठावन": 58, "उनसठ": 59, "साठ": 60,
    "इकसठ": 61, "बासठ": 62, "तिरसठ": 63, "चौंसठ": 64, "पैंसठ": 65,
    "छियासठ": 66, "सड़सठ": 67, "अड़सठ": 68, "उनहत्तर": 69, "सत्तर": 70,
    "इकहत्तर": 71, "बहत्तर": 72, "तिहत्तर": 73, "चौहत्तर": 74, "पचहत्तर": 75,
    "छिहत्तर": 76, "सतहत्तर": 77, "अठहत्तर": 78, "उनासी": 79, "अस्सी": 80,
    "इक्यासी": 81, "बयासी": 82, "तिरासी": 83, "चौरासी": 84, "पचासी": 85,
    "छियासी": 86, "सत्तासी": 87, "अट्ठासी": 88, "नवासी": 89, "नब्बे": 90,
    "इक्यानवे": 91, "बानवे": 92, "तिरानवे": 93, "चौरानवे": 94, "पचानवे": 95,
    "छियानवे": 96, "सत्तानवे": 97, "अट्ठानवे": 98, "निन्यानवे": 99,
    # Common Transliterated Hindi numbers
    "shunya": 0, "ek": 1, "do": 2, "teen": 3, "char": 4, "chaar": 4,
    "paanch": 5, "panch": 5, "chhah": 6, "chhe": 6, "saat": 7, "sat": 7,
    "aath": 8, "ath": 8, "nau": 9, "das": 10, "gyarah": 11, "barah": 12,
    "terah": 13, "chaudah": 14, "pandrah": 15, "solah": 16, "satrah": 17,
    "atharah": 18, "unnis": 19, "bees": 20, "pachis": 25, "pachchees": 25,
    "tees": 30, "chalis": 40, "pachas": 50, "pachaas": 50, "saath": 60,
    "sattar": 70, "assi": 80, "nabbe": 90, "pachattar": 75,
}

HINDI_SCALE_MAP: Dict[str, int] = {
    "करोड़": 10000000, "करोड": 10000000, "crore": 10000000, "karod": 10000000,
    "लाख": 100000, "lakh": 100000,
    "हज़ार": 1000, "हजार": 1000, "hazaar": 1000, "hazar": 1000,
    "सौ": 100, "sau": 100,
}

DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def normalize_numeric_amount(raw_text: Optional[str]) -> Optional[float]:
    """Extracts and normalizes a float amount from noisy OCR text (supports ASCII & Devanagari digits)."""
    if not raw_text or not isinstance(raw_text, str):
        return None

    cleaned = raw_text.strip().replace("\n", " ").translate(DEVANAGARI_DIGITS)

    # Strip currency symbols and common cheque padding characters
    cleaned = re.sub(r"[₹$€£]", "", cleaned)
    cleaned = re.sub(r"(?i)\b(rs\.?|inr|rupees)\b", "", cleaned)
    cleaned = re.sub(r"[\/\-\*\#]", "", cleaned).strip()

    letters_only = re.sub(r"[^a-zA-Z]", "", cleaned)
    if len(letters_only) > 3 and not re.search(r"\d", cleaned):
        return None

    # Replace OCR 'O' or 'o' with '0' only if adjacent to digits or in a digit cluster
    cleaned = re.sub(r"(?<=\d)[oO]", "0", cleaned)
    cleaned = re.sub(r"[oO](?=\d)", "0", cleaned)
    cleaned = re.sub(r"^([oO]+)(?=\d)", "0", cleaned)
    cleaned = re.sub(r"(?<=\d)([oO]+)$", "0", cleaned)

    cleaned = cleaned.replace(" ", "").replace(",", "")

    match = re.search(r"(\d+(\.\d+)?)", cleaned)
    if not match:
        return None

    try:
        val = float(match.group(1))
        return val if val >= 0 else None
    except ValueError:
        return None


def _parse_sub_hundred(tokens: List[str]) -> int:
    """Helper to parse compound numbers less than 100."""
    total = 0
    for tok in tokens:
        if tok in TENS_MAP:
            total += TENS_MAP[tok]
        elif tok in UNIT_MAP:
            total += UNIT_MAP[tok]
        elif tok in HINDI_NUM_MAP:
            total += HINDI_NUM_MAP[tok]
    return total


def parse_indian_words_to_number(raw_words: Optional[str]) -> Optional[float]:
    """Parses English or Hindi (Devanagari & transliterated) Indian legal currency wording."""
    if not raw_words or not isinstance(raw_words, str):
        return None

    text = raw_words.lower()
    # Keep ASCII letters and Unicode Devanagari block (\u0900-\u097F)
    text = re.sub(r"[^a-z\u0900-\u097f\s]", " ", text)
    tokens = text.split()

    ignore_words = {
        "rupees", "rupee", "only", "the", "sum", "of",
        "रुपये", "रुपए", "मात्र", "केवल", "रुपया", "rupaiye", "rupaye", "matra", "keval",
    }
    tokens = [t for t in tokens if t not in ignore_words]

    if not tokens:
        return None

    main_tokens: List[str] = []
    paise_tokens: List[str] = []

    paise_markers = ("paise", "paisa", "पैसे", "पैसा")
    found_p_idx = next((i for i, t in enumerate(tokens) if t in paise_markers), None)

    if found_p_idx is not None:
        stop_markers = set(SCALE_MAP.keys()) | set(HINDI_SCALE_MAP.keys()) | {"and", "और", "aur"}
        start_idx = found_p_idx - 1
        while start_idx >= 0 and tokens[start_idx] not in stop_markers:
            start_idx -= 1
        paise_tokens = [t for t in tokens[start_idx + 1:found_p_idx] if t not in ("and", "और", "aur")]
        main_tokens = [t for t in tokens[:start_idx + 1] if t not in ("and", "और", "aur")]
    else:
        main_tokens = [t for t in tokens if t not in ("and", "और", "aur")]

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
        elif tok in HINDI_SCALE_MAP:
            scale = HINDI_SCALE_MAP[tok]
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
        elif tok in HINDI_NUM_MAP:
            current_chunk += HINDI_NUM_MAP[tok]
            valid_word_found = True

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
    expected_amount: Optional[float] = None,
) -> Dict[str, Any]:
    """Validates numeric figures against legal words (and optional expected amount)."""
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

    num_str = str(numeric_input) if numeric_input is not None else ""
    words_str = str(words_input) if words_input is not None else ""

    norm_num = normalize_numeric_amount(num_str)
    norm_words = parse_indian_words_to_number(words_str)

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

    diff = round(abs(norm_num - norm_words), 2)
    if diff != 0.0:
        return {
            "status": "MISMATCH",
            "numeric_normalized": norm_num,
            "words_normalized": norm_words,
            "numeric_raw": numeric_input,
            "words_raw": words_input,
            "difference": diff,
            "reason": f"Amount discrepancy detected! Figures state {norm_num:,.2f} while words state {norm_words:,.2f} (diff: {diff:,.2f}).",
        }

    # Optional cross-check against expected amount
    if expected_amount is not None and round(abs(norm_num - float(expected_amount)), 2) > 0.0:
        exp_diff = round(abs(norm_num - float(expected_amount)), 2)
        return {
            "status": "MISMATCH",
            "numeric_normalized": norm_num,
            "words_normalized": norm_words,
            "numeric_raw": numeric_input,
            "words_raw": words_input,
            "difference": exp_diff,
            "reason": f"Amount discrepancy vs expected! Cheque states {norm_num:,.2f} while expected is {float(expected_amount):,.2f} (diff: {exp_diff:,.2f}).",
        }

    return {
        "status": "MATCH",
        "numeric_normalized": norm_num,
        "words_normalized": norm_words,
        "numeric_raw": numeric_input,
        "words_raw": words_input,
        "difference": 0.0,
        "reason": f"Amounts strictly match: Rs. {norm_num:,.2f}.",
    }
