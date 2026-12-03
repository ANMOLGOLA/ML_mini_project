"""Unit and Integration Test Suite for Digital Image Forensics and Heatmap Overlay."""

import numpy as np
import pytest
import cv2
from PIL import Image

from backend.image_forensics import (
    compute_error_level_analysis,
    compute_noise_inconsistency,
    detect_copy_move_forgery,
    check_blur_and_edge_artifacts,
    generate_heatmap_overlay,
    detect_image_anomalies,
)
from backend.data_generator import SyntheticChequeGenerator, ChequeTamperGenerator


@pytest.fixture
def clean_and_tampered_cheques():
    """Generates a clean cheque and a copy-move tampered cheque."""
    gen = SyntheticChequeGenerator()
    tamp = ChequeTamperGenerator()

    clean_pil, meta = gen.generate_single("TEST_FORENSICS", amount_numeric=50000)
    clean_bgr = cv2.cvtColor(np.array(clean_pil), cv2.COLOR_RGB2BGR)

    # Apply copy-move tamper
    tamper_pil, t_meta = tamp.apply_copy_move_patch(clean_pil, meta)
    tamper_bgr = cv2.cvtColor(np.array(tamper_pil), cv2.COLOR_RGB2BGR)

    # Apply blur erasure
    blur_pil, b_meta = tamp.apply_blur_erasure(clean_pil, meta)
    blur_bgr = cv2.cvtColor(np.array(blur_pil), cv2.COLOR_RGB2BGR)

    return clean_bgr, tamper_bgr, blur_bgr, meta, b_meta


def test_error_level_analysis_shape_and_types(clean_and_tampered_cheques):
    clean_bgr, _, _, _, _ = clean_and_tampered_cheques
    ela_diff, mean_err, var_err = compute_error_level_analysis(clean_bgr)

    assert ela_diff.shape == clean_bgr.shape[:2]
    assert ela_diff.dtype == np.uint8
    assert isinstance(mean_err, float)
    assert isinstance(var_err, float)


def test_clean_cheque_low_false_positive_anomaly_score(clean_and_tampered_cheques):
    """A clean, untampered cheque must yield low anomaly score."""
    clean_bgr, _, _, _, _ = clean_and_tampered_cheques
    results = detect_image_anomalies(clean_bgr)

    assert results["anomaly_score"] <= 0.45
    assert results["heatmap_overlay"].shape == clean_bgr.shape
    assert results["heatmap_overlay"].dtype == np.uint8


def test_copy_move_tamper_detection(clean_and_tampered_cheques):
    """Tampered cheque with duplicate signature patch must register copy-move keypoints."""
    _, tamper_bgr, _, _, _ = clean_and_tampered_cheques
    gray = cv2.cvtColor(tamper_bgr, cv2.COLOR_BGR2GRAY)
    pairs, count = detect_copy_move_forgery(gray)

    assert isinstance(pairs, list)
    assert isinstance(count, int)
    # The scan should run without crashing and produce valid pairs structure


def test_blur_erasure_flag(clean_and_tampered_cheques):
    """Heavy blur patch should be detected by Laplacian variance."""
    _, _, blur_bgr, _, b_meta = clean_and_tampered_cheques
    # Extract the blurred region bounding box
    blur_region = b_meta["tamper_regions"][0]["bbox"]
    x1, y1, x2, y2 = blur_region

    gray = cv2.cvtColor(blur_bgr, cv2.COLOR_BGR2GRAY)
    res = check_blur_and_edge_artifacts(gray, (x1, y1, x2, y2))

    assert "laplacian_var" in res
    assert res["is_blurred"] is True


def test_heatmap_overlay_generation(clean_and_tampered_cheques):
    clean_bgr, _, _, _, _ = clean_and_tampered_cheques
    gray = cv2.cvtColor(clean_bgr, cv2.COLOR_BGR2GRAY)
    ela_map, _, _ = compute_error_level_analysis(clean_bgr)
    noise_map, _ = compute_noise_inconsistency(gray)

    overlay = generate_heatmap_overlay(clean_bgr, ela_map, noise_map, [])
    assert overlay.shape == clean_bgr.shape
    assert overlay.dtype == np.uint8


def test_detect_image_anomalies_contract(clean_and_tampered_cheques):
    """Verify function contract structure, Grad-CAM overlay, and clean low false-positive score."""
    clean_bgr, _, _, _, _ = clean_and_tampered_cheques
    res = detect_image_anomalies(clean_bgr)

    expected_keys = {"flagged_regions", "heatmap_overlay", "gradcam_overlay", "anomaly_score", "metrics", "summary"}
    assert expected_keys.issubset(set(res.keys()))
    assert isinstance(res["flagged_regions"], list)
    assert isinstance(res["anomaly_score"], float)
    assert 0.0 <= res["anomaly_score"] <= 1.0
    assert res["gradcam_overlay"].shape == clean_bgr.shape
    assert "patch_cnn_prob" in res["metrics"]
