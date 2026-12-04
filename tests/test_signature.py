"""Unit Test Suite for Signature Similarity Verification (Baseline SSIM & Siamese CNN)."""

import numpy as np
import pytest
import cv2
import torch

from backend.signature_similarity import (
    preprocess_signature_crop,
    compute_ssim_similarity,
    compute_orb_feature_similarity,
    SiameseSignatureNet,
    compute_siamese_similarity,
    compare_signature,
    SIGNATURE_CANVAS_SIZE,
)


def create_synthetic_signature_image(variant: int = 1) -> np.ndarray:
    """Helper to draw a simulated pen signature on white background."""
    img = np.full((120, 240, 3), 255, dtype=np.uint8)
    if variant == 1:
        pts = np.array([[30, 60], [60, 40], [90, 80], [130, 30], [170, 70], [210, 50]], np.int32)
        cv2.polylines(img, [pts], isClosed=False, color=(20, 20, 80), thickness=2)
        cv2.line(img, (20, 85), (200, 85), color=(20, 20, 80), thickness=2)
    elif variant == 2:
        # Subtle variation of same signature (genuine variation)
        pts = np.array([[32, 62], [61, 41], [88, 78], [132, 32], [168, 68], [212, 52]], np.int32)
        cv2.polylines(img, [pts], isClosed=False, color=(20, 20, 80), thickness=2)
        cv2.line(img, (22, 86), (198, 86), color=(20, 20, 80), thickness=2)
    else:
        # Completely different signature (forgery attempt)
        pts = np.array([[30, 30], [50, 90], [100, 20], [140, 90], [190, 40]], np.int32)
        cv2.polylines(img, [pts], isClosed=False, color=(20, 20, 80), thickness=2)
        cv2.circle(img, (150, 40), 15, color=(20, 20, 80), thickness=2)
    return img


def test_preprocess_signature_crop():
    """Verify that preprocessing standardizes any crop to fixed canvas dimensions."""
    raw = create_synthetic_signature_image(variant=1)
    norm = preprocess_signature_crop(raw)
    assert norm.shape == SIGNATURE_CANVAS_SIZE
    assert norm.dtype == np.uint8


def test_ssim_identical_signatures():
    """Identical signature images must have SSIM near 1.0."""
    sig1 = create_synthetic_signature_image(variant=1)
    norm1 = preprocess_signature_crop(sig1)
    norm2 = norm1.copy()

    score = compute_ssim_similarity(norm1, norm2)
    assert score >= 0.98


def test_compare_signature_genuine_match():
    """Genuine signature with natural minor variation passes threshold."""
    sig1 = create_synthetic_signature_image(variant=1)
    sig2 = create_synthetic_signature_image(variant=2)

    res = compare_signature(sig1, sig2, method="baseline_ssim", baseline_threshold=0.60)
    assert res["status"] == "PASS"
    assert res["similarity_score"] >= 0.60


def test_compare_signature_forged_divergence():
    """Distinctly different signature triggers SUSPICIOUS_DIVERGENCE."""
    sig_genuine = create_synthetic_signature_image(variant=1)
    sig_forgery = create_synthetic_signature_image(variant=3)

    res = compare_signature(sig_forgery, sig_genuine, method="baseline_ssim", baseline_threshold=0.75)
    assert res["status"] == "SUSPICIOUS_DIVERGENCE"
    assert res["similarity_score"] < 0.75
    assert "Signature divergence detected" in res["reason"]


def test_compare_signature_missing_reference():
    """Absence of reference signature must output NO_REFERENCE_PROVIDED."""
    sig = create_synthetic_signature_image(variant=1)
    res = compare_signature(sample_crop=sig, reference_crop=None)
    assert res["status"] == "NO_REFERENCE_PROVIDED"
    assert res["similarity_score"] == 0.0


def test_compare_signature_blank_sample():
    """Blank or empty signature area must trigger UNABLE_TO_DETERMINE."""
    blank = np.full((100, 200, 3), 255, dtype=np.uint8)
    sig_ref = create_synthetic_signature_image(variant=1)

    res = compare_signature(sample_crop=blank, reference_crop=sig_ref)
    assert res["status"] == "UNABLE_TO_DETERMINE"
    assert "Insufficient ink" in res["reason"]


def test_siamese_network_dimensions_and_embedding():
    """Verify PyTorch Siamese CNN model architecture and L2 normalization."""
    net = SiameseSignatureNet(embedding_dim=128)
    x = torch.randn(2, 1, 128, 256)
    emb = net.forward_single(x)

    assert emb.shape == (2, 128)
    # Check L2 normalization (norm should equal 1.0)
    norms = torch.norm(emb, p=2, dim=1)
    assert torch.allclose(norms, torch.ones_like(norms), atol=1e-4)


def test_compare_signature_contract_keys():
    """Verify function contract response keys."""
    sig1 = create_synthetic_signature_image(variant=1)
    res = compare_signature(sig1, sig1)
    expected_keys = {
        "status", "similarity_score", "method_used",
        "baseline_score", "siamese_score", "threshold", "reason"
    }
    assert expected_keys.issubset(set(res.keys()))


def test_siamese_embedding_genuine_vs_forged():
    """Verify trained Siamese embedding distinguishes genuine vs forged signatures."""
    from backend.signature_similarity import extract_signature_embedding, compare_signature_embedding

    sig_gen_1 = create_synthetic_signature_image(variant=1)
    sig_gen_2 = create_synthetic_signature_image(variant=2)
    sig_forg = create_synthetic_signature_image(variant=3)

    emb_ref = extract_signature_embedding(sig_gen_1)
    assert emb_ref is not None and emb_ref.shape == (128,)

    res_gen = compare_signature_embedding(sig_gen_2, emb_ref)
    res_forg = compare_signature_embedding(sig_forg, emb_ref)
    assert res_gen["similarity_score"] > res_forg["similarity_score"]


def test_trained_siamese_weights_exist_and_separate_identities():
    """Verify trained models/siamese_signature.pt exists and separates identical vs distinct strokes."""
    from pathlib import Path
    weights_file = Path(__file__).resolve().parent.parent / "models" / "siamese_signature.pt"
    assert weights_file.exists(), "Trained models/siamese_signature.pt weights missing."

    sig1 = create_synthetic_signature_image(variant=1)
    sig2 = create_synthetic_signature_image(variant=2)
    same = compare_signature(sig1, sig1, method="siamese_cnn")
    diff = compare_signature(sig1, sig2, method="siamese_cnn")
    assert same["siamese_score"] > diff["siamese_score"]


def test_handwritten_cursive_signature_on_shaded_paper():
    """Verify real-style cursive signatures on shaded cream paper isolate ink cleanly and match."""
    # Simulate shaded cream cheque paper (background 175-205 with shadow gradient)
    bg_a = np.tile(np.linspace(175, 205, 320, dtype=np.uint8), (120, 1))
    bg_b = np.tile(np.linspace(195, 165, 320, dtype=np.uint8), (120, 1))
    sig_gen_1 = cv2.cvtColor(bg_a, cv2.COLOR_GRAY2BGR)
    sig_gen_2 = cv2.cvtColor(bg_b, cv2.COLOR_GRAY2BGR)
    sig_other = cv2.cvtColor(bg_b, cv2.COLOR_GRAY2BGR)

    cv2.putText(sig_gen_1, "R. K. Sharma", (25, 72), cv2.FONT_HERSHEY_SCRIPT_COMPLEX, 1.3, (25, 35, 95), 2, cv2.LINE_AA)
    cv2.putText(sig_gen_2, "R. K. Sharma", (28, 74), cv2.FONT_HERSHEY_SCRIPT_COMPLEX, 1.3, (35, 45, 110), 2, cv2.LINE_AA)
    cv2.putText(sig_other, "P. Malhotra", (25, 72), cv2.FONT_HERSHEY_SCRIPT_COMPLEX, 1.3, (25, 35, 95), 2, cv2.LINE_AA)

    norm_1 = preprocess_signature_crop(sig_gen_1)
    # Shaded paper corners should be cleaned to pure white (255), NOT treated as ink
    assert norm_1[0, 0] == 255
    assert norm_1[-1, -1] == 255

    res_gen = compare_signature(sig_gen_2, sig_gen_1, method="combined")
    res_forg = compare_signature(sig_other, sig_gen_1, method="combined")
    assert res_gen["status"] == "PASS"
    assert res_gen["similarity_score"] > res_forg["similarity_score"]
