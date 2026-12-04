"""Signature Similarity Verification Engine (Classical Baseline & PyTorch Siamese CNN).

Contract:
    compare_signature(sample, reference) -> similarity score + status
    extract_signature_embedding(sample) -> 128-d L2-normalized float32 vector
    compare_signature_embedding(sample, ref_embedding) -> similarity score + status

Implements:
1. Classical Baseline: Ink-centered normalization + SSIM + ORB feature matching.
2. Siamese CNN: Twin convolutional feature extractor trained with contrastive metric learning.
3. Decision Status: PASS, SUSPICIOUS_DIVERGENCE, UNABLE_TO_DETERMINE, or NO_REFERENCE_PROVIDED.
"""

from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union

import cv2
import numpy as np
from PIL import Image
import torch
import torch.nn as nn
import torch.nn.functional as F

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SIAMESE_WEIGHTS = PROJECT_ROOT / "models" / "siamese_signature.pt"

# Fixed canvas size for normalized signature inputs (height, width)
SIGNATURE_CANVAS_SIZE = (128, 256)


def preprocess_signature_crop(img_input: Union[np.ndarray, Image.Image]) -> np.ndarray:
    """Isolates real handwritten ink strokes (even on shaded/cream paper) onto a 128x256 white canvas."""
    if isinstance(img_input, Image.Image):
        img = np.array(img_input.convert("L"))
    elif isinstance(img_input, np.ndarray):
        img = cv2.cvtColor(img_input, cv2.COLOR_BGR2GRAY) if len(img_input.shape) == 3 else img_input.copy()
    else:
        raise ValueError("Invalid image input type.")

    if img is None or img.size == 0:
        return np.full(SIGNATURE_CANVAS_SIZE, 255, dtype=np.uint8)

    # Ignore nearly uniform/blank crops (std dev < 4 means no real ink strokes)
    if float(np.std(img)) < 4.0 and float(np.min(img)) > 210.0:
        return np.full(SIGNATURE_CANVAS_SIZE, 255, dtype=np.uint8)

    # 1. Illumination & cream-paper normalization: divide by smooth local background
    kh = min(31, max(7, (img.shape[0] // 2) | 1))
    kw = min(31, max(7, (img.shape[1] // 2) | 1))
    bg = cv2.GaussianBlur(img, (kw, kh), 0)
    norm = np.clip((img.astype(np.float32) / np.maximum(bg.astype(np.float32), 1.0)) * 255.0, 0, 255).astype(np.uint8)

    # 2. Adaptive Otsu threshold capped at 215 (handles faint blue/black pen & shaded paper)
    otsu_val, _ = cv2.threshold(norm, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    ink_thresh = min(float(otsu_val), 215.0)
    # Also require pixel to be noticeably darker than local paper background (delta >= 18)
    bg_diff = bg.astype(np.int16) - img.astype(np.int16)
    ink_mask = ((norm < ink_thresh) & (bg_diff >= 18)) | (img < 140)
    thresh = (ink_mask.astype(np.uint8) * 255)

    pts = np.column_stack(np.where(thresh > 0))
    if len(pts) < 15:
        return np.full(SIGNATURE_CANVAS_SIZE, 255, dtype=np.uint8)

    y_min, x_min = pts.min(axis=0)
    y_max, x_max = pts.max(axis=0)

    # Preserve soft antialiased pen edges while zeroing shaded paper background to pure white (255)
    soft_mask = cv2.dilate(thresh, np.ones((3, 3), np.uint8), iterations=1)
    cleaned = np.where(soft_mask > 0, norm, 255).astype(np.uint8)

    cropped = cleaned[max(0, y_min - 4):min(cleaned.shape[0], y_max + 4),
                      max(0, x_min - 4):min(cleaned.shape[1], x_max + 4)]

    ch, cw = cropped.shape[:2]
    target_h, target_w = SIGNATURE_CANVAS_SIZE
    scale = min(target_h / max(ch, 1), target_w / max(cw, 1)) * 0.85
    nw, nh = max(1, int(cw * scale)), max(1, int(ch * scale))

    resized = cv2.resize(cropped, (nw, nh), interpolation=cv2.INTER_AREA)

    canvas = np.full(SIGNATURE_CANVAS_SIZE, 255, dtype=np.uint8)
    y_start = (target_h - nh) // 2
    x_start = (target_w - nw) // 2
    canvas[y_start:y_start + nh, x_start:x_start + nw] = resized

    return canvas


def compute_ssim_similarity(img1: np.ndarray, img2: np.ndarray) -> float:
    """Computes Structural Similarity Index (SSIM) between two normalized signature crops."""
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
    return max(0.0, min(1.0, (score + 1.0) / 2.0))


def compute_orb_feature_similarity(img1: np.ndarray, img2: np.ndarray) -> float:
    """Computes keypoint feature match score using ORB."""
    orb = cv2.ORB_create(nfeatures=250)
    kp1, des1 = orb.detectAndCompute(img1, None)
    kp2, des2 = orb.detectAndCompute(img2, None)

    if des1 is None or des2 is None or len(des1) < 4 or len(des2) < 4:
        return 0.5

    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    matches = bf.match(des1, des2)

    if not matches:
        return 0.0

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
            nn.MaxPool2d(2, 2),

            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),

            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),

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
        return F.normalize(embedding, p=2, dim=1)

    def forward(self, x1: torch.Tensor, x2: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        return self.forward_single(x1), self.forward_single(x2)


_SIAMESE_NET: Optional[SiameseSignatureNet] = None
_SIAMESE_WEIGHTS_LOADED: bool = False


def reset_siamese_cache() -> None:
    """Clears cached Siamese model (used after training or reloading weights)."""
    global _SIAMESE_NET, _SIAMESE_WEIGHTS_LOADED
    _SIAMESE_NET = None
    _SIAMESE_WEIGHTS_LOADED = False


def get_siamese_network(weights_path: Union[str, Path, None] = DEFAULT_SIAMESE_WEIGHTS) -> SiameseSignatureNet:
    """Loads or initializes the Siamese Verification Network."""
    global _SIAMESE_NET, _SIAMESE_WEIGHTS_LOADED
    if _SIAMESE_NET is None:
        net = SiameseSignatureNet()
        default_path = Path(__file__).resolve().parent.parent / "models" / "siamese_signature.pt"
        p = Path(weights_path) if weights_path else default_path
        if p.exists():
            try:
                state = torch.load(p, map_location="cpu", weights_only=True)
                net.load_state_dict(state)
                _SIAMESE_WEIGHTS_LOADED = True
            except Exception:
                try:
                    state = torch.load(p, map_location="cpu")
                    net.load_state_dict(state)
                    _SIAMESE_WEIGHTS_LOADED = True
                except Exception:
                    _SIAMESE_WEIGHTS_LOADED = False
        net.eval()
        _SIAMESE_NET = net
    return _SIAMESE_NET


def _to_ink_tensor(norm_img: np.ndarray) -> torch.Tensor:
    """Converts normalized white-bg [0, 255] image into inverted ink-intensity tensor [0, 1]."""
    # Ink intensity (1.0 = dark stroke, 0.0 = white paper) prevents white background dominance
    ink = (255.0 - norm_img.astype(np.float32)) / 255.0
    return torch.from_numpy(ink).unsqueeze(0).unsqueeze(0)


def extract_signature_embedding(sample_crop: Union[np.ndarray, Image.Image]) -> Optional[np.ndarray]:
    """Extracts a 128-d L2-normalized float32 Siamese embedding from a signature crop."""
    if sample_crop is None:
        return None
    norm = preprocess_signature_crop(sample_crop)
    if int(np.sum(norm < 240)) < 40:
        return None
    net = get_siamese_network()
    t = _to_ink_tensor(norm)
    with torch.no_grad():
        emb = net.forward_single(t).squeeze(0).cpu().numpy().astype(np.float32)
    return emb


def compute_siamese_similarity(norm_img1: np.ndarray, norm_img2: np.ndarray) -> float:
    """Computes cosine similarity of Siamese deep feature representations."""
    net = get_siamese_network()
    t1 = _to_ink_tensor(norm_img1)
    t2 = _to_ink_tensor(norm_img2)

    with torch.no_grad():
        emb1, emb2 = net(t1, t2)
        cos_sim = float(F.cosine_similarity(emb1, emb2).item())

    return max(0.0, min(1.0, (cos_sim + 1.0) / 2.0))


def compare_signature_embedding(
    sample_crop: Optional[Union[np.ndarray, Image.Image]],
    reference_embedding: Optional[np.ndarray],
    siamese_threshold: float = 0.78,
) -> Dict[str, Any]:
    """Compares a cheque signature crop against an enrolled decrypted 128-d embedding."""
    if reference_embedding is None:
        return {
            "status": "NO_REFERENCE_PROVIDED",
            "similarity_score": 0.0,
            "method_used": "siamese_embedding",
            "baseline_score": 0.0,
            "siamese_score": None,
            "threshold": siamese_threshold,
            "reason": "No registered reference signature provided for account.",
        }

    if sample_crop is None:
        return {
            "status": "UNABLE_TO_DETERMINE",
            "similarity_score": 0.0,
            "method_used": "siamese_embedding",
            "baseline_score": 0.0,
            "siamese_score": None,
            "threshold": siamese_threshold,
            "reason": "Cheque signature sample is missing or unreadable.",
        }

    emb_sample = extract_signature_embedding(sample_crop)
    if emb_sample is None:
        return {
            "status": "UNABLE_TO_DETERMINE",
            "similarity_score": 0.0,
            "method_used": "siamese_embedding",
            "baseline_score": 0.0,
            "siamese_score": None,
            "threshold": siamese_threshold,
            "reason": "Insufficient ink strokes detected in signature region.",
        }

    ref_vec = np.asarray(reference_embedding, dtype=np.float32).ravel()
    denom = float(np.linalg.norm(emb_sample) * np.linalg.norm(ref_vec))
    cos_sim = float(np.dot(emb_sample, ref_vec) / denom) if denom > 1e-8 else 0.0
    score = round(max(0.0, min(1.0, (cos_sim + 1.0) / 2.0)), 3)

    if score >= siamese_threshold:
        status = "PASS"
        reason = f"Signature matches enrolled biometric embedding (score: {score:.3f} >= {siamese_threshold:.2f})."
    else:
        status = "SUSPICIOUS_DIVERGENCE"
        reason = f"Signature divergence vs enrolled embedding (score: {score:.3f} < {siamese_threshold:.2f})."

    return {
        "status": status,
        "similarity_score": score,
        "method_used": "siamese_embedding",
        "baseline_score": score,
        "siamese_score": score,
        "threshold": siamese_threshold,
        "reason": reason,
    }


def compare_signature(
    sample_crop: Optional[Union[np.ndarray, Image.Image]],
    reference_crop: Optional[Union[np.ndarray, Image.Image]],
    method: str = "combined",
    baseline_threshold: float = 0.65,
    siamese_threshold: float = 0.78,
) -> Dict[str, Any]:
    """Compares a cheque signature image crop against a reference signature image crop."""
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

    norm_sample = preprocess_signature_crop(sample_crop)
    norm_ref = preprocess_signature_crop(reference_crop)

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
    else:
        # Weight trained Siamese higher when checkpoint is loaded
        w_siam = 0.65 if _SIAMESE_WEIGHTS_LOADED else 0.50
        w_base = 1.0 - w_siam
        final_score = round(w_base * baseline_combined + w_siam * siamese_score, 3)
        threshold = round(w_base * baseline_threshold + w_siam * siamese_threshold, 3)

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
