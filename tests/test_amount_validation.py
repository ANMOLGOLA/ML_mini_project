"""Comprehensive Unit Test Suite for Amount Validation (35+ test cases).

Verifies Indian numbering parsing (lakh, crore, paise), noisy OCR symbol stripping,
deliberate fraud mismatch detection, low confidence abstention, and contract integrity.
"""

import pytest
from backend.amount_validation import (
    normalize_numeric_amount,
    parse_indian_words_to_number,
    validate_amounts,
)


# --- 1. Numeric Amount Normalization Tests (10 tests) ---

@pytest.mark.parametrize("raw_input,expected", [
    ("50000", 50000.0),
    ("50,000/-", 50000.0),
    ("Rs. 1,25,000/-", 125000.0),
    ("₹ 25,00,000.00", 2500000.0),
    ("INR 75000", 75000.0),
    ("**10,000/-**", 10000.0),
    ("5O000/-", 50000.0),       # OCR 'O' instead of '0'
    ("1,500.50", 1500.50),
    ("  ₹ 99,999 /-  ", 99999.0),
    ("₹ 1,00,00,000/-", 10000000.0),  # 1 Crore
])
def test_normalize_numeric_amount_valid(raw_input, expected):
    assert normalize_numeric_amount(raw_input) == expected


@pytest.mark.parametrize("invalid_input", [
    "",
    "   ",
    None,
    "No amount found",
    "----//----",
    "Rupees only",
])
def test_normalize_numeric_amount_invalid(invalid_input):
    assert normalize_numeric_amount(invalid_input) is None


# --- 2. Indian Legal Words Parsing Tests (14 tests) ---

@pytest.mark.parametrize("words_input,expected", [
    ("Fifty Thousand Only", 50000.0),
    ("One Lakh Only", 100000.0),
    ("one lakh twenty five thousand only", 125000.0),
    ("Twelve Lakh Fifty Thousand Only", 1250000.0),
    ("Five Lac Twenty Thousand Only", 520000.0),    # Alternate spelling 'lac'
    ("One Crore Only", 10000000.0),
    ("One Crore Fifty Lakh Only", 15000000.0),
    ("Two Hundred Fifty Only", 250.0),
    ("Seven Thousand Five Hundred Only", 7500.0),
    ("Rupees Fifty Thousand Only", 50000.0),
    ("Sum of Rupees Ten Thousand and Fifty Paise Only", 10000.50),
    ("Fifty Thousand and Seventy Five Paise", 50000.75),
    ("Twenty Five Lakhs Only", 2500000.0),
    ("Ninety Nine Lakh Ninety Nine Thousand Nine Hundred Ninety Nine Only", 9999999.0),
])
def test_parse_indian_words_valid(words_input, expected):
    assert parse_indian_words_to_number(words_input) == expected


@pytest.mark.parametrize("invalid_words", [
    "",
    "   ",
    None,
    "Rupees Only",
    "Hello World This Is Not An Amount",
    "Payment for invoice",
])
def test_parse_indian_words_invalid(invalid_words):
    assert parse_indian_words_to_number(invalid_words) is None


# --- 3. Amount Validation Contract & Decision Tests (12 tests) ---

def test_validate_amounts_exact_match():
    res = validate_amounts("₹ 50,000/-", "Fifty Thousand Only")
    assert res["status"] == "MATCH"
    assert res["numeric_normalized"] == 50000.0
    assert res["words_normalized"] == 50000.0
    assert res["difference"] == 0.0


def test_validate_amounts_lakh_match():
    res = validate_amounts("1,25,000/-", "One Lakh Twenty Five Thousand Only")
    assert res["status"] == "MATCH"
    assert res["numeric_normalized"] == 125000.0
    assert res["difference"] == 0.0


def test_validate_amounts_crore_match():
    res = validate_amounts("1,00,00,000/-", "One Crore Only")
    assert res["status"] == "MATCH"
    assert res["numeric_normalized"] == 10000000.0


def test_validate_amounts_with_paise_match():
    res = validate_amounts("50,000.50", "Fifty Thousand and Fifty Paise Only")
    assert res["status"] == "MATCH"
    assert res["numeric_normalized"] == 50000.50
    assert res["words_normalized"] == 50000.50


def test_validate_amounts_deliberate_tamper_extra_zero():
    # Fraud scenario: extra zero added in digits: 50,000 changed to 5,00,000
    res = validate_amounts("5,00,000/-", "Fifty Thousand Only")
    assert res["status"] == "MISMATCH"
    assert res["numeric_normalized"] == 500000.0
    assert res["words_normalized"] == 50000.0
    assert res["difference"] == 450000.0
    assert "Amount discrepancy detected" in res["reason"]


def test_validate_amounts_deliberate_words_mismatch():
    res = validate_amounts("10,000/-", "Twenty Thousand Only")
    assert res["status"] == "MISMATCH"
    assert res["difference"] == 10000.0


def test_validate_amounts_low_ocr_confidence_abstains():
    # Low confidence must trigger UNABLE_TO_DETERMINE (never clear silently)
    res = validate_amounts("50,000/-", "Fifty Thousand Only", min_ocr_confidence=0.50, ocr_confidence=0.32)
    assert res["status"] == "UNABLE_TO_DETERMINE"
    assert "below minimum threshold" in res["reason"]


def test_validate_amounts_unparseable_digits():
    res = validate_amounts("??xx/-", "Fifty Thousand Only")
    assert res["status"] == "UNABLE_TO_DETERMINE"
    assert res["numeric_normalized"] is None
    assert "unparseable numeric amount" in res["reason"]


def test_validate_amounts_unparseable_words():
    res = validate_amounts("50,000/-", "scribble text not readable")
    assert res["status"] == "UNABLE_TO_DETERMINE"
    assert res["words_normalized"] is None
    assert "unparseable words amount" in res["reason"]


def test_validate_amounts_none_inputs():
    res = validate_amounts(None, None)
    assert res["status"] == "UNABLE_TO_DETERMINE"


def test_validate_amounts_ocr_noise_resilience():
    # OCR noise with 'O' and formatting symbols
    res = validate_amounts("₹ 1,5O,000/-", "One Lakh Fifty Thousand Only")
    assert res["status"] == "MATCH"
    assert res["numeric_normalized"] == 150000.0


def test_validate_amounts_contract_keys():
    res = validate_amounts("1000", "One Thousand Only")
    expected_keys = {
        "status", "numeric_normalized", "words_normalized",
        "numeric_raw", "words_raw", "difference", "reason"
    }
    assert expected_keys.issubset(set(res.keys()))


@pytest.mark.parametrize("hindi_words,expected", [
    ("बारह हजार पांच सौ रुपये मात्र", 12500.0),
    ("एक लाख पच्चीस हजार रुपये मात्र", 125000.0),
    ("पचास हजार और पचास पैसे मात्र", 50000.50),
    ("barah hazaar paanch sau only", 12500.0),
])
def test_parse_hindi_words_valid(hindi_words, expected):
    assert parse_indian_words_to_number(hindi_words) == expected


def test_validate_amounts_hindi_mismatch():
    res = validate_amounts("₹ 72,500/-", "बारह हजार पांच सौ रुपये मात्र")
    assert res["status"] == "MISMATCH"
    assert res["numeric_normalized"] == 72500.0
    assert res["words_normalized"] == 12500.0
    assert res["difference"] == 60000.0


def test_payee_validation_rapidfuzz():
    from backend.payee_validation import validate_payee

    m = validate_payee("Aarav Sharrna", "Aarav Sharma")
    assert m["status"] == "MATCH"
    assert m["similarity_score"] >= 0.85

    mm = validate_payee("Kishore Fraudulent Corp", "Aarav Sharma")
    assert mm["status"] == "MISMATCH"
    assert mm["similarity_score"] < 0.65

    none_res = validate_payee("Aarav Sharma", None)
    assert none_res["status"] == "NO_EXPECTED_PAYEE"
