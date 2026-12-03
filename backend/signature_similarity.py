"""Signature Similarity Verification Engine (Classical Baseline & PyTorch Siamese CNN).

Contract:
    compare_signature(sample, reference) -> similarity score + status

Implements:
1. Classical Baseline: Ink-centered normalization + Structural Similarity Index (SSIM) + ORB feature matching.
2. Advanced Siamese CNN: Twin convolutional feature extractor with contrastive representation in PyTorch.
3. Decision Status: PASS, SUSPICIOUS_DIVERGENCE, UNABLE_TO_DETERMINE, or NO_REFERENCE_PROVIDED.
"""

from pathlib import Path
from typing import Dict, Any, Optional, Union, Tuple
import cv2
import numpy as np
from PIL import Image
import torch
import torch.nn as nn
import torch.nn.functional as F

# Fixed canvas size for normalized signature inputs (height, width)
SIGNATURE_CANVAS_SIZE = (128, 256)


def preprocess_signature_crop(img_input: Union[np.ndarray, Image.Image]) -> np.ndarray:
    """Isolates ink strokes, removes whitespace borders, and normalizes to fixed canvas size."""
    if isinstance(img_input, Image.Image):
        img = np.array(img_input.convert("L"))
    elif isinstance(img_input, np.ndarray):
        img = cv2.cvtColor(img_input, cv2.COLOR_BGR2GRAY) if len(img_input.shape) == 3 else img_input.copy()
    else:
        raise ValueError("Invalid image input type.")

    if img is None or img.size == 0:
        return np.full(SIGNATURE_CANVAS_SIZE, 255, dtype=np.uint8)

    # Invert so ink is white (>0) on dark background for bounding box detection
    _, thresh = cv2.threshold(img, 220, 255, cv2.THRESH_BINARY_INV)
    pts = np.column_stack(np.where(thresh > 0))

    if len(pts) < 15:
        # Virtually blank crop (no ink detected)
        return np.full(SIGNATURE_CANVAS_SIZE, 255, dtype=np.uint8)

    y_min, x_min = pts.min(axis=0)
    y_max, x_max = pts.max(axis=0)

    # Crop tight ink region with small padding
    cropped = img[max(0, y_min - 4): min(img.shape[0], y_max + 4),
                  max(0, x_min - 4): min(img.shape[1], x_max + 4)]

    # Resize to standard canvas preserving aspect ratio
    ch, cw = cropped.shape[:2]
    target_h, target_w = SIGNATURE_CANVAS_SIZE
    scale = min(target_h / max(ch, 1), target_w / max(cw, 1)) * 0.85
    nw, nh = max(1, int(cw * scale)), max(1, int(ch * scale))

    resized = cv2.resize(cropped, (nw, nh), interpolation=cv2.INTER_AREA)

    # Center on white background canvas (255)
    canvas = np.full(SIGNATURE_CANVAS_SIZE, 255, dtype=np.uint8)
    y_start = (target_h - nh) // 2
    x_start = (target_w - nw) // 2
    canvas[y_start:y_start + nh, x_start:x_start + nw] = resized

    return canvas


def compute_ssim_similarity(img1: np.ndarray, img2: np.ndarray) -> float:
    """Computes Structural Similarity Index (SSIM) between two normalized signature crops."""
    # Constants to stabilize division with weak denominator
    C1 = (0.01 * 255) ** 2
    C2 = (0.03 * 255) ** 2

    img1 = img1.astype(np.float64)
    img2 = img2.astype(np.float64)

    kernel = cv2.getGaussianKernel(11, 1.5)
    window = np.outer(kernel, kernel.transpose())

    mu1 = cv2.filter2D(img1, -1, window)[5:-5, 5:-5]
    mu2 = cv2.filter2D(img2, -1, window)[5:-5, 5:-5]

    mu1_sq = mu1 ** 2
    mu2_sq = mu2 ** 2
    mu1_mu2 = mu1 * mu2

    sigma1_sq = cv2.filter2D(img1 ** 2, -1, window)[5:-5, 5:-5] - mu1_sq
    sigma2_sq = cv2.filter2D(img2 ** 2, -1, window)[5:-5, 5:-5] - mu2_sq
    sigma12 = cv2.filter2D(img1 * img2, -1, window)[5:-5, 5:-5] - mu1_mu2

    ssim_map = ((2 * mu1_mu2 + C1) * (2 * sigma12 + C2)) / (
        (mu1_sq + mu2_sq + C1) * (sigma1_sq + sigma2_sq + C2)
    )
    score = float(ssim_map.mean())
    # Normalize SSIM from [-1, 1] to [0, 1]
    return max(0.0, min(1.0, (score + 1.0) / 2.0))


def compute_orb_feature_similarity(img1: np.ndarray, img2: np.ndarray) -> float:
    """Computes keypoint feature match score using ORB."""
    orb = cv2.ORB_create(nfeatures=250)
    kp1, des1 = orb.detectAndCompute(img1, None)
    kp2, des2 = orb.detectAndCompute(img2, None)

    if des1 is None or des2 is None or len(des1) < 4 or len(des2) < 4:
        return 0.5  # Neutral fallback when insufficient keypoints exist

    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    matches = bf.match(des1, des2)

    if not matches:
        return 0.0

    # Sort matches by distance
    good_matches = [m for m in matches if m.distance < 55]
    ratio = len(good_matches) / max(len(kp1), len(kp2), 1)
    return min(1.0, ratio * 2.5)


class SiameseSignatureNet(nn.Module):
    """Deep Twin Convolutional Network for Signature Embedding Extraction."""

    def __init__(self, embedding_dim: int = 128):
        super(SiameseSignatureNet, self).__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),  # 64 x 128

            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),  # 32 x 64

            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),  # 16 x 32

            nn.AdaptiveAvgPool2d((4, 8)),
        )
        self.fc = nn.Sequential(
            nn.Linear(128 * 4 * 8, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.2),
            nn.Linear(256, embedding_dim),
        )

    def forward_single(self, x: torch.Tensor) -> torch.Tensor:
        features = self.conv(x)
        flattened = features.view(features.size(0), -1)
        embedding = self.fc(flattened)
        # L2 Normalize embeddings so Euclidean distance relates directly to Cosine similarity
        return F.normalize(embedding, p=2, dim=1)

    def forward(self, x1: torch.Tensor, x2: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        return self.forward_single(x1), self.forward_single(x2)


# Cached singleton network
_SIAMESE_NET = None


def get_siamese_network(weights_path: Optional[str] = None) -> SiameseSignatureNet:
    """Loads or initializes the Siamese Verification Network."""
    global _SIAMESE_NET
    if _SIAMESE_NET is None:
        net = SiameseSignatureNet()
        default_path = Path(__file__).resolve().parent.parent / "models" / "siamese_signature.pt"
        p = Path(weights_path) if weights_path else default_path
        if p.exists():
            try:
                state = torch.load(p, map_location="cpu", weights_only=True)
                net.load_state_dict(state)
            except Exception:
                state = torch.load(p, map_location="cpu")
                net.load_state_dict(state)
        net.eval()
        _SIAMESE_NET = net
    return _SIAMESE_NET


def compute_siamese_similarity(norm_img1: np.ndarray, norm_img2: np.ndarray) -> float:
    """Computes cosine similarity of Siamese deep feature representations."""
    net = get_siamese_network()

    # Convert normalized [0, 255] uint8 image to normalized float tensor
    t1 = torch.from_numpy(norm_img1).float().unsqueeze(0).unsqueeze(0) / 255.0
    t2 = torch.from_numpy(norm_img2).float().unsqueeze(0).unsqueeze(0) / 255.0

    with torch.no_grad():
        emb1, emb2 = net(t1, t2)
        # Cosine similarity between L2-normalized embeddings
        cos_sim = F.cosine_similarity(emb1, emb2).item()

    # Map cosine similarity [-1.0, 1.0] to [0.0, 1.0]
    return max(0.0, min(1.0, (cos_sim + 1.0) / 2.0))


def compare_signature(
    sample_crop: Optional[Union[np.ndarray, Image.Image]],
    reference_crop: Optional[Union[np.ndarray, Image.Image]],
    method: str = "combined",
    baseline_threshold: float = 0.65,
    siamese_threshold: float = 0.70,
) -> Dict[str, Any]:
    """Function Contract:
        compare_signature(sample, reference) -> similarity score + status

    Decision Statuses:
        - PASS: High similarity score matching known reference signature.
        - SUSPICIOUS_DIVERGENCE: Similarity score below threshold.
        - UNABLE_TO_DETERMINE: Blank, blurred, or corrupted signature sample.
        - NO_REFERENCE_PROVIDED: Reference signature is missing/absent.
    """
    # 1. Check missing reference
    if reference_crop is None:
        return {
            "status": "NO_REFERENCE_PROVIDED",
            "similarity_score": 0.0,
            "method_used": method,
            "baseline_score": 0.0,
            "siamese_score": None,
            "threshold": baseline_threshold,
            "reason": "No registered reference signature provided for account.",
        }

    # 2. Check missing sample
    if sample_crop is None:
        return {
            "status": "UNABLE_TO_DETERMINE",
            "similarity_score": 0.0,
            "method_used": method,
            "baseline_score": 0.0,
            "siamese_score": None,
            "threshold": baseline_threshold,
            "reason": "Cheque signature sample is missing or unreadable.",
        }

    # 3. Preprocess both signature images
    norm_sample = preprocess_signature_crop(sample_crop)
    norm_ref = preprocess_signature_crop(reference_crop)

    # Check for blank / empty ink strokes
    sample_ink = np.sum(norm_sample < 240)
    ref_ink = np.sum(norm_ref < 240)
    if sample_ink < 40 or ref_ink < 40:
        return {
            "status": "UNABLE_TO_DETERMINE",
            "similarity_score": 0.0,
            "method_used": method,
            "baseline_score": 0.0,
            "siamese_score": None,
            "threshold": baseline_threshold,
            "reason": "Insufficient ink strokes detected in signature region.",
        }

    # 4. Compute metrics
    ssim_score = compute_ssim_similarity(norm_sample, norm_ref)
    orb_score = compute_orb_feature_similarity(norm_sample, norm_ref)
    baseline_combined = round(0.7 * ssim_score + 0.3 * orb_score, 3)

    siamese_score = round(compute_siamese_similarity(norm_sample, norm_ref), 3)

    if method == "baseline_ssim":
        final_score = baseline_combined
        threshold = baseline_threshold
    elif method == "siamese_cnn":
        final_score = siamese_score
        threshold = siamese_threshold
    else:  # combined
        final_score = round(0.5 * baseline_combined + 0.5 * siamese_score, 3)
        threshold = round(0.5 * baseline_threshold + 0.5 * siamese_threshold, 3)

    # 5. Determine decision
    if final_score >= threshold:
        status = "PASS"
        reason = f"Signature verified successfully (score: {final_score:.3f} >= threshold: {threshold:.2f})."
    else:
        status = "SUSPICIOUS_DIVERGENCE"
        reason = f"Signature divergence detected (score: {final_score:.3f} < threshold: {threshold:.2f})."

    return {
        "status": status,
        "similarity_score": final_score,
        "method_used": method,
        "baseline_score": baseline_combined,
        "siamese_score": siamese_score,
        "threshold": threshold,
        "reason": reason,
        "components": {
            "ssim": round(ssim_score, 3),
            "orb": round(orb_score, 3),
        },
    }
