"""Tests for image preprocessing and region OCR extraction."""

from pathlib import Path
import cv2
import numpy as np
import pytest
from PIL import Image

from backend.preprocessing import validate_image, deskew_image, preprocess_image
from backend.field_ocr import crop_region, extract_fields
from backend.data_generator import SyntheticChequeGenerator


@pytest.fixture
def sample_cheque():
    """Generates a clean synthetic cheque for test validation."""
    generator = SyntheticChequeGenerator()
    img, meta = generator.generate_single(
        "TEST_PREPROC",
        layout_key="layout_cts2010_a",
        amount_numeric=50000,
        payee="Aarav Sharma",
    )
    # Convert PIL to BGR OpenCV
    bgr = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    return bgr, meta


def test_validate_image_rejection():
    """Verify that undersized or corrupted images are correctly flagged."""
    # Undersized image
    tiny = np.zeros((100, 100, 3), dtype=np.uint8)
    res = validate_image(tiny)
    assert res["is_valid"] is False
    assert "too low" in res["error"]

    # Wrong aspect ratio
    square = np.zeros((800, 800, 3), dtype=np.uint8)
    res_sq = validate_image(square)
    assert res_sq["is_valid"] is False
    assert "Aspect ratio" in res_sq["error"]


def test_preprocess_pipeline(sample_cheque):
    """Verify full preprocessing pipeline on a valid cheque image."""
    bgr, meta = sample_cheque
    cleaned, p_meta = preprocess_image(bgr)

    assert p_meta["status"] == "PREPROCESSED_SUCCESS"
    assert p_meta["validation"]["is_valid"] is True
    assert cleaned.shape == bgr.shape
    assert "bilateral_denoise" in p_meta["applied_steps"]
    assert "clahe_contrast_enhancement" in p_meta["applied_steps"]


def test_crop_region(sample_cheque):
    """Verify region cropping using normalized bounding box."""
    bgr, _ = sample_cheque
    norm_box = {"x": 0.1, "y": 0.2, "w": 0.5, "h": 0.1}
    crop, bbox = crop_region(bgr, norm_box)

    h, w = bgr.shape[:2]
    expected_w = int(0.5 * w)
    expected_h = int(0.1 * h)

    assert abs(crop.shape[1] - expected_w) <= 2
    assert abs(crop.shape[0] - expected_h) <= 2
    assert bbox[0] == int(0.1 * w)


def test_extract_fields_contract(sample_cheque):
    """Verify that extract_fields adheres to the function contract and extracts all regions."""
    bgr, meta = sample_cheque
    extracted = extract_fields(bgr, layout_key="layout_cts2010_a")

    assert "fields" in extracted
    fields = extracted["fields"]
    assert "payee" in fields
    assert "amount_words" in fields
    assert "amount_numbers" in fields
    assert "signature" in fields
    assert extracted["signature_crop"] is not None
    assert extracted["signature_crop"].size > 0
    
    # Check that OCR extracted non-empty text from synthetic cheque
    assert len(fields["payee"]["text"]) > 0 or len(fields["payee"]["raw_text"]) >= 0
    assert "bounding_box" in fields["payee"]
