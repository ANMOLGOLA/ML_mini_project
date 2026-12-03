"""Digital Image Forensics, Patch CNN Tamper Classifier & Grad-CAM Heatmap Engine.

Contract:
    detect_image_anomalies(image, regions) -> flagged_regions + heatmap + gradcam

Implements:
1. Error Level Analysis (ELA): Detects JPEG compression level discrepancies.
2. Edge-Masked Noise Inconsistency: Measures background sensor noise excluding guilloche/text edges.
3. Copy-Move Forgery Detection: ORB shift-vector clustering with pixel-correlation validation.
4. Localized Sub-Window Blur Detection: Sliding tile Laplacian variance to catch partial erasures.
5. TamperPatchCNN + Grad-CAM: PyTorch CNN classifier over cheque regions with Grad-CAM attribution map.
6. Explainable Dual-Evidence Heatmap Overlay.
"""

import io
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import cv2
import numpy as np
from PIL import Image
import torch
import torch.nn as nn
import torch.nn.functional as F

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PATCH_CNN_WEIGHTS = PROJECT_ROOT / "models" / "tamper_patch_cnn.pt"


class TamperPatchCNN(nn.Module):
    """Lightweight Patch CNN for Cheque Tampering Classification & Grad-CAM Attribution."""

    def __init__(self):
        super(TamperPatchCNN, self).__init__()
        self.block1 = nn.Sequential(
            nn.Conv2d(3, 16, kernel_size=3, padding=1),
            nn.BatchNorm2d(16),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
        )
        self.block2 = nn.Sequential(
            nn.Conv2d(16, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
        )
        self.block3 = nn.Sequential(
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
        )
        self.pool = nn.AdaptiveAvgPool2d((1, 1))
        self.classifier = nn.Linear(64, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.block1(x)
        x = self.block2(x)
        x = self.block3(x)
        pooled = self.pool(x).flatten(1)
        return self.classifier(pooled).squeeze(-1)


_PATCH_CNN: Optional[TamperPatchCNN] = None
_PATCH_CNN_LOADED: bool = False


def reset_patch_cnn_cache() -> None:
    global _PATCH_CNN, _PATCH_CNN_LOADED
    _PATCH_CNN = None
    _PATCH_CNN_LOADED = False


def get_patch_cnn(weights_path: Union[str, Path] = DEFAULT_PATCH_CNN_WEIGHTS) -> Tuple[TamperPatchCNN, bool]:
    """Loads or initializes TamperPatchCNN."""
    global _PATCH_CNN, _PATCH_CNN_LOADED
    if _PATCH_CNN is None:
        model = TamperPatchCNN()
        p = Path(weights_path)
        if p.exists():
            try:
                state = torch.load(p, map_location="cpu", weights_only=True)
                model.load_state_dict(state)
                _PATCH_CNN_LOADED = True
            except Exception:
                _PATCH_CNN_LOADED = False
        model.eval()
        _PATCH_CNN = model
    return _PATCH_CNN, _PATCH_CNN_LOADED


def compute_patch_cnn_gradcam(bgr_image: np.ndarray) -> Tuple[np.ndarray, float, bool]:
    """Runs TamperPatchCNN + Grad-CAM over full cheque image, returning (cam_map_uint8, tamper_prob, is_trained)."""
    h, w = bgr_image.shape[:2]
    model, is_trained = get_patch_cnn()

    resized = cv2.resize(bgr_image, (256, 128), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    tensor_in = torch.from_numpy(np.transpose(rgb, (2, 0, 1))).unsqueeze(0).requires_grad_(True)

    activations: List[torch.Tensor] = []
    gradients: List[torch.Tensor] = []

    def fwd_hook(_mod, _inp, out):
        activations.append(out)

    def bwd_hook(_mod, _gin, gout):
        gradients.append(gout[0])

    h_fwd = model.block3.register_forward_hook(fwd_hook)
    h_bwd = model.block3.register_full_backward_hook(bwd_hook)
    try:
        model.zero_grad(set_to_none=True)
        logit = model(tensor_in)
        prob = float(torch.sigmoid(logit).item())
        logit.backward()

        act = activations[0].detach()[0]  # (64, H', W')
        grad = gradients[0].detach()[0]   # (64, H', W')
        weights = grad.mean(dim=(1, 2), keepdim=True)
        cam = F.relu((weights * act).sum(dim=0)).cpu().numpy()
        if cam.max() > 1e-6:
            cam = cam / cam.max()
        cam_resized = cv2.resize(cam, (w, h), interpolation=cv2.INTER_CUBIC)
        cam_u8 = np.clip(cam_resized * 255.0, 0, 255).astype(np.uint8)
    finally:
        h_fwd.remove()
        h_bwd.remove()

    return cam_u8, round(prob, 3), is_trained


def compute_error_level_analysis(
    bgr_image: np.ndarray,
    quality: int = 90,
    scale_multiplier: float = 15.0,
) -> Tuple[np.ndarray, float, float]:
    """Computes Error Level Analysis (ELA) returning (ela_diff_gray, mean_error, max_variance)."""
    rgb = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)
    pil_orig = Image.fromarray(rgb)

    buffer = io.BytesIO()
    pil_orig.save(buffer, "JPEG", quality=quality)
    buffer.seek(0)
    pil_recompressed = Image.open(buffer)

    recompressed_rgb = np.array(pil_recompressed.convert("RGB"))
    diff = np.abs(rgb.astype(np.float32) - recompressed_rgb.astype(np.float32))

    scaled_diff = np.clip(diff * scale_multiplier, 0, 255).astype(np.uint8)
    diff_gray = cv2.cvtColor(scaled_diff, cv2.COLOR_RGB2GRAY)

    mean_err = float(np.mean(diff_gray))
    max_var = float(np.var(diff_gray))

    return diff_gray, round(mean_err, 2), round(max_var, 2)


def compute_noise_inconsistency(gray_image: np.ndarray) -> Tuple[np.ndarray, float]:
    """Measures sensor noise inconsistency in flat background regions, masking out dilated text/guilloche edges."""
    grad_x = cv2.Sobel(gray_image, cv2.CV_32F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray_image, cv2.CV_32F, 0, 1, ksize=3)
    grad_mag = cv2.magnitude(grad_x, grad_y)

    # Dilate edge mask so anti-aliased text borders and guilloche lines are cleanly excluded
    edge_mask = (grad_mag >= 12.0).astype(np.uint8)
    edge_mask = cv2.dilate(edge_mask, np.ones((5, 5), np.uint8), iterations=1)
    non_edge_mask = (edge_mask == 0).astype(np.uint8)

    blurred = cv2.medianBlur(gray_image, 3)
    noise_residual = cv2.absdiff(gray_image, blurred)

    h, w = gray_image.shape
    patch_size = 48
    variances = []

    for y in range(0, h - patch_size, patch_size):
        for x in range(0, w - patch_size, patch_size):
            mask_patch = non_edge_mask[y:y + patch_size, x:x + patch_size]
            if np.sum(mask_patch) > (patch_size * patch_size * 0.50):
                residual_patch = noise_residual[y:y + patch_size, x:x + patch_size]
                flat_pixels = residual_patch[mask_patch > 0]
                if len(flat_pixels) > 50:
                    variances.append(float(np.var(flat_pixels)))

    if len(variances) < 5:
        return noise_residual, 0.0

    # Robust spread (IQR/std) on flat background patches
    inconsistency = float(np.std(variances))
    return noise_residual, round(inconsistency, 2)


def detect_copy_move_forgery(
    gray_image: np.ndarray,
    min_spatial_distance: float = 50.0,
    match_threshold: float = 30.0,
    min_cluster_size: int = 5,
) -> Tuple[List[Tuple[Tuple[int, int], Tuple[int, int]]], int]:
    """Detects cloned image patches via fast half-scale ORB + BFMatcher displacement clustering."""
    h_orig, w_orig = gray_image.shape[:2]
    scale = 0.5 if w_orig >= 900 else 1.0
    small_gray = cv2.resize(gray_image, (int(w_orig * scale), int(h_orig * scale)), interpolation=cv2.INTER_AREA) if scale < 1.0 else gray_image

    orb = cv2.ORB_create(nfeatures=300, nlevels=3, fastThreshold=12)
    keypoints, descriptors = orb.detectAndCompute(small_gray, None)

    if descriptors is None or len(descriptors) < 12:
        return [], 0

    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
    knn_matches = bf.knnMatch(descriptors, descriptors, k=5)

    candidate_matches = []
    h, w = small_gray.shape[:2]
    r = 6
    min_dist_scaled = min_spatial_distance * scale

    for match_list in knn_matches:
        for m in match_list:
            if m.queryIdx >= m.trainIdx or m.distance >= match_threshold:
                continue
            pt1 = keypoints[m.queryIdx].pt
            pt2 = keypoints[m.trainIdx].pt
            dx = pt1[0] - pt2[0]
            dy = pt1[1] - pt2[1]
            if (dx * dx + dy * dy) < (min_dist_scaled * min_dist_scaled):
                continue

            x1, y1 = int(pt1[0]), int(pt1[1])
            x2, y2 = int(pt2[0]), int(pt2[1])
            if (
                r <= x1 < w - r and r <= y1 < h - r
                and r <= x2 < w - r and r <= y2 < h - r
            ):
                p1 = small_gray[y1 - r:y1 + r, x1 - r:x1 + r].astype(np.float32)
                p2 = small_gray[y2 - r:y2 + r, x2 - r:x2 + r].astype(np.float32)
                if float(np.std(p1)) > 14.0 and float(np.mean(np.abs(p1 - p2))) < 10.0:
                    inv_s = 1.0 / scale
                    candidate_matches.append(((pt1[0] * inv_s, pt1[1] * inv_s), (pt2[0] * inv_s, pt2[1] * inv_s), dx * inv_s, dy * inv_s))

    if not candidate_matches:
        return [], 0

    bin_size = 25.0
    clusters = defaultdict(list)
    for pt1, pt2, dx, dy in candidate_matches:
        bin_x = int(round(dx / bin_size))
        bin_y = int(round(dy / bin_size))
        clusters[(bin_x, bin_y)].append((pt1, pt2))

    clustered_pairs = []
    for (_bx, _by), pairs in clusters.items():
        if len(pairs) >= min_cluster_size:
            for p1, p2 in pairs:
                clustered_pairs.append(((int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1]))))

    return clustered_pairs, len(clustered_pairs)


def check_blur_and_edge_artifacts(gray_image: np.ndarray, bbox: Tuple[int, int, int, int]) -> Dict[str, Any]:
    """Measures localized blur via whole-crop and sliding-window Laplacian variance."""
    x1, y1, x2, y2 = bbox
    crop = gray_image[y1:y2, x1:x2]
    if crop is None or crop.size < 50:
        return {"laplacian_var": 0.0, "min_tile_laplacian_var": 0.0, "is_blurred": False}

    whole_lap_var = float(cv2.Laplacian(crop, cv2.CV_64F).var())
    min_tile_var = whole_lap_var

    ch, cw = crop.shape[:2]
    tile_h = min(ch, 48)
    tile_w = min(cw, 96)
    if cw >= tile_w and ch >= tile_h:
        step_x = max(24, tile_w // 2)
        for tx in range(0, cw - tile_w + 1, step_x):
            tile = crop[:, tx:tx + tile_w]
            # Evaluate tiles that contain ink/content (std > 6.0) rather than pure blank margins
            if float(np.std(tile)) > 6.0:
                t_var = float(cv2.Laplacian(tile, cv2.CV_64F).var())
                if t_var < min_tile_var:
                    min_tile_var = t_var

    is_blurred = (whole_lap_var < 55.0) or (min_tile_var < 45.0)
    return {
        "laplacian_var": round(whole_lap_var, 2),
        "min_tile_laplacian_var": round(min_tile_var, 2),
        "is_blurred": is_blurred,
    }


def generate_heatmap_overlay(
    bgr_image: np.ndarray,
    ela_map: np.ndarray,
    noise_map: np.ndarray,
    copy_move_pairs: List[Tuple[Tuple[int, int], Tuple[int, int]]],
    gradcam_map: Optional[np.ndarray] = None,
) -> np.ndarray:
    """Generates an explainable dual-evidence heatmap overlay (ELA + Noise + Copy-Move + Grad-CAM)."""
    norm_ela = cv2.normalize(ela_map.astype(np.float32), None, 0.0, 1.0, cv2.NORM_MINMAX)
    norm_noise = cv2.normalize(noise_map.astype(np.float32), None, 0.0, 1.0, cv2.NORM_MINMAX)

    if gradcam_map is not None:
        norm_cam = cv2.normalize(gradcam_map.astype(np.float32), None, 0.0, 1.0, cv2.NORM_MINMAX)
        combined = 0.50 * norm_ela + 0.20 * norm_noise + 0.30 * norm_cam
    else:
        combined = 0.70 * norm_ela + 0.30 * norm_noise

    for (x1, y1), (x2, y2) in copy_move_pairs[:20]:
        cv2.circle(combined, (x1, y1), 22, 1.0, -1)
        cv2.circle(combined, (x2, y2), 22, 1.0, -1)

    smoothed = cv2.GaussianBlur(combined, (25, 25), 0)
    scaled_8u = np.clip(smoothed * 255.0, 0, 255).astype(np.uint8)

    heatmap_colored = cv2.applyColorMap(scaled_8u, cv2.COLORMAP_JET)
    return cv2.addWeighted(bgr_image, 0.65, heatmap_colored, 0.35, 0)


def detect_image_anomalies(
    image_input: Union[np.ndarray, Image.Image],
    regions: Optional[Dict[str, Any]] = None,
    ela_source: Optional[np.ndarray] = None,
) -> Dict[str, Any]:
    """Function Contract:
        detect_image_anomalies(image, regions) -> flagged regions + heatmap + gradcam
    """
    if isinstance(image_input, Image.Image):
        bgr = cv2.cvtColor(np.array(image_input.convert("RGB")), cv2.COLOR_RGB2BGR)
    elif isinstance(image_input, np.ndarray):
        bgr = image_input.copy()
    else:
        raise ValueError(f"Unsupported image input type: {type(image_input)}")

    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    # 1. Error Level Analysis (prefer un-denoised source if geometry matches)
    ela_bgr = ela_source if (ela_source is not None and ela_source.shape[:2] == bgr.shape[:2]) else bgr
    ela_map, mean_ela, max_ela_var = compute_error_level_analysis(ela_bgr)

    # 2. Noise Inconsistency (masked for text & guilloche)
    noise_map, noise_inconsistency = compute_noise_inconsistency(gray)

    # 3. Copy-Move Forgery Detection
    copy_move_pairs, copy_move_count = detect_copy_move_forgery(gray)

    # 4. Patch CNN + Grad-CAM attribution
    gradcam_map, patch_cnn_prob, cnn_trained = compute_patch_cnn_gradcam(bgr)

    # 5. Regional Blur & Localized ELA Splice checks
    flagged_regions = []
    if regions and "fields" in regions:
        fields = regions["fields"]
        for field_name in ["payee", "amount_numbers", "amount_words"]:
            if field_name in fields and "bounding_box" in fields[field_name]:
                bbox = fields[field_name]["bounding_box"]
                blur_info = check_blur_and_edge_artifacts(gray, bbox)
                if blur_info["is_blurred"]:
                    flagged_regions.append({
                        "region": field_name,
                        "anomaly_type": "edge_blur_discontinuity",
                        "severity": "MEDIUM",
                        "detail": (
                            f"Low Laplacian sharpness (whole={blur_info['laplacian_var']}, "
                            f"min_tile={blur_info['min_tile_laplacian_var']}) indicates erasure or blur."
                        ),
                    })
                x1, y1, x2, y2 = bbox
                ela_crop = ela_map[y1:y2, x1:x2]
                if ela_crop.size > 50 and mean_ela > 1.0 and max_ela_var > 10.0:
                    loc_mean = float(np.mean(ela_crop))
                    loc_var = float(np.var(ela_crop))
                    if (loc_mean / mean_ela) >= 1.35 and (loc_var / max_ela_var) >= 1.30 and loc_var > 220.0:
                        flagged_regions.append({
                            "region": field_name,
                            "anomaly_type": "ela_high_variance",
                            "severity": "HIGH",
                            "detail": (
                                f"Localized ELA splice anomaly on {field_name} "
                                f"(local_mean={loc_mean:.1f} vs global={mean_ela:.1f}, local_var={loc_var:.1f})."
                            ),
                        })

    if max_ela_var > 650.0 and not any(f["anomaly_type"] == "ela_high_variance" for f in flagged_regions):
        flagged_regions.append({
            "region": "global_compression",
            "anomaly_type": "ela_high_variance",
            "severity": "HIGH",
            "detail": f"Significant JPEG error level variance ({max_ela_var}) indicates spliced or edited segments.",
        })

    if copy_move_count >= 5:
        flagged_regions.append({
            "region": "replicated_patch",
            "anomaly_type": "copy_move_match_found",
            "severity": "HIGH",
            "detail": f"Detected {copy_move_count} duplicate feature keypoints with coherent displacement vectors.",
        })

    if noise_inconsistency > 25.0:
        flagged_regions.append({
            "region": "sensor_noise",
            "anomaly_type": "noise_variance_inconsistent",
            "severity": "MEDIUM",
            "detail": f"Sensor noise distribution across background patches is non-uniform (std: {noise_inconsistency}).",
        })

    if cnn_trained and patch_cnn_prob >= 0.65:
        flagged_regions.append({
            "region": "patch_cnn_gradcam",
            "anomaly_type": "patch_cnn_tamper_detected",
            "severity": "HIGH",
            "detail": f"Patch CNN classified structural tampering artifact (score: {patch_cnn_prob:.2f}).",
        })

    c_ela = min(1.0, max_ela_var / 750.0) * 0.35
    c_cm = min(1.0, copy_move_count / 6.0) * 0.30
    c_noise = min(1.0, max(0.0, (noise_inconsistency - 8.0)) / 30.0) * 0.15
    c_cnn = (patch_cnn_prob * 0.20) if cnn_trained else 0.0

    anomaly_score = round(min(1.0, max(0.0, float(c_ela + c_cm + c_noise + c_cnn))), 3)

    overlay = generate_heatmap_overlay(bgr, ela_map, noise_map, copy_move_pairs, gradcam_map=gradcam_map)
    gradcam_colored = cv2.applyColorMap(gradcam_map, cv2.COLORMAP_JET)
    gradcam_overlay = cv2.addWeighted(bgr, 0.65, gradcam_colored, 0.35, 0)

    summary = (
        f"Forensic scan complete. Anomaly index: {anomaly_score:.2f}. "
        f"{len(flagged_regions)} review indicator(s) surfaced."
    )

    return {
        "flagged_regions": flagged_regions,
        "heatmap_overlay": overlay,
        "gradcam_overlay": gradcam_overlay,
        "anomaly_score": anomaly_score,
        "metrics": {
            "ela_mean_error": mean_ela,
            "ela_max_variance": max_ela_var,
            "noise_inconsistency": noise_inconsistency,
            "copy_move_matches": copy_move_count,
            "patch_cnn_prob": patch_cnn_prob,
            "patch_cnn_trained": cnn_trained,
        },
        "summary": summary,
    }
