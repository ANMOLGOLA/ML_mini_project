"""Digital Image Forensics and Explainable Tamper Heatmap Engine.

Contract:
    detect_image_anomalies(image, regions) -> flagged_regions + heatmap

Implements:
1. Error Level Analysis (ELA): Detects JPEG compression level discrepancies.
2. Masked Noise Inconsistency: Measures sensor noise variations excluding text edges.
3. Copy-Move Forgery Detection: Shift-vector clustering on ORB keypoints to detect duplicated patches.
4. Edge & Blur Discontinuity: Laplacian variance checking for chemical erasure smudges or pasted borders.
5. Explainable Heatmap Overlay: Visualizes suspicious anomaly hotspots for human decision support.
"""

import io
from collections import defaultdict
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple, Union
import cv2
import numpy as np
from PIL import Image


def compute_error_level_analysis(
    bgr_image: np.ndarray,
    quality: int = 90,
    scale_multiplier: float = 15.0,
) -> Tuple[np.ndarray, float, float]:
    """Computes Error Level Analysis (ELA).
    
    Returns:
        (ela_diff_gray, mean_error, max_variance)
    """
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
    """Measures sensor noise inconsistency specifically in non-edge background areas.
    
    Excludes high-contrast text strokes using Sobel edge masking to prevent false positives.
    """
    # 1. Edge mask using Sobel magnitude
    grad_x = cv2.Sobel(gray_image, cv2.CV_32F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray_image, cv2.CV_32F, 0, 1, ksize=3)
    grad_mag = cv2.magnitude(grad_x, grad_y)
    non_edge_mask = (grad_mag < 25.0).astype(np.uint8)

    # 2. High-pass noise residual via median filtering
    blurred = cv2.medianBlur(gray_image, 3)
    noise_residual = cv2.absdiff(gray_image, blurred)

    # 3. Compute variance across spatial grid patches on non-edge pixels
    h, w = gray_image.shape
    patch_size = 48
    variances = []

    for y in range(0, h - patch_size, patch_size):
        for x in range(0, w - patch_size, patch_size):
            mask_patch = non_edge_mask[y:y + patch_size, x:x + patch_size]
            if np.sum(mask_patch) > (patch_size * patch_size * 0.40):
                # Only evaluate patches with sufficient flat background
                residual_patch = noise_residual[y:y + patch_size, x:x + patch_size]
                flat_pixels = residual_patch[mask_patch > 0]
                if len(flat_pixels) > 30:
                    variances.append(float(np.var(flat_pixels)))

    if len(variances) < 5:
        return noise_residual, 0.0

    inconsistency = float(np.std(variances))
    return noise_residual, round(inconsistency, 2)


def detect_copy_move_forgery(
    gray_image: np.ndarray,
    min_spatial_distance: float = 50.0,
    match_threshold: float = 32.0,
    min_cluster_size: int = 5,
) -> Tuple[List[Tuple[Tuple[int, int], Tuple[int, int]]], int]:
    """Detects duplicated / cloned image patches using ORB keypoint displacement clustering.
    
    Requires that matched keypoint pairs share a consistent spatial displacement vector
    (shift-vector clustering), eliminating isolated false matches from repetitive text.
    """
    orb = cv2.ORB_create(nfeatures=400, fastThreshold=15)
    keypoints, descriptors = orb.detectAndCompute(gray_image, None)

    if descriptors is None or len(descriptors) < 15:
        return [], 0

    n = len(keypoints)
    candidate_matches = []

    # Find matched pairs separated by at least min_spatial_distance
    for i in range(n):
        pt1 = keypoints[i].pt
        des1 = descriptors[i]
        for j in range(i + 1, n):
            pt2 = keypoints[j].pt
            dx = pt1[0] - pt2[0]
            dy = pt1[1] - pt2[1]
            spatial_dist = np.hypot(dx, dy)

            if spatial_dist >= min_spatial_distance:
                dist = cv2.norm(des1, descriptors[j], cv2.NORM_HAMMING)
                if dist < match_threshold:
                    candidate_matches.append((pt1, pt2, dx, dy))

    if not candidate_matches:
        return [], 0

    # Cluster by displacement vector (bin size = 25 pixels)
    bin_size = 25.0
    clusters = defaultdict(list)
    for pt1, pt2, dx, dy in candidate_matches:
        bin_x = int(round(dx / bin_size))
        bin_y = int(round(dy / bin_size))
        clusters[(bin_x, bin_y)].append((pt1, pt2))

    # Keep only clusters with consistent translation vectors
    clustered_pairs = []
    for (bx, by), pairs in clusters.items():
        if len(pairs) >= min_cluster_size:
            for p1, p2 in pairs:
                clustered_pairs.append(((int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1]))))

    return clustered_pairs, len(clustered_pairs)


def check_blur_and_edge_artifacts(gray_image: np.ndarray, bbox: Tuple[int, int, int, int]) -> Dict[str, Any]:
    """Measures blur (Laplacian variance) and edge sharpness within a region."""
    x1, y1, x2, y2 = bbox
    crop = gray_image[y1:y2, x1:x2]
    if crop is None or crop.size < 50:
        return {"laplacian_var": 0.0, "is_blurred": False}

    lap_var = float(cv2.Laplacian(crop, cv2.CV_64F).var())
    is_blurred = lap_var < 55.0

    return {
        "laplacian_var": round(lap_var, 2),
        "is_blurred": is_blurred,
    }


def generate_heatmap_overlay(
    bgr_image: np.ndarray,
    ela_map: np.ndarray,
    noise_map: np.ndarray,
    copy_move_pairs: List[Tuple[Tuple[int, int], Tuple[int, int]]],
) -> np.ndarray:
    """Generates an explainable heatmap overlay highlighting tamper hotspots."""
    norm_ela = cv2.normalize(ela_map.astype(np.float32), None, 0.0, 1.0, cv2.NORM_MINMAX)
    norm_noise = cv2.normalize(noise_map.astype(np.float32), None, 0.0, 1.0, cv2.NORM_MINMAX)

    combined = 0.70 * norm_ela + 0.30 * norm_noise

    for (x1, y1), (x2, y2) in copy_move_pairs[:20]:
        cv2.circle(combined, (x1, y1), 22, 1.0, -1)
        cv2.circle(combined, (x2, y2), 22, 1.0, -1)

    smoothed = cv2.GaussianBlur(combined, (25, 25), 0)
    scaled_8u = np.clip(smoothed * 255.0, 0, 255).astype(np.uint8)

    heatmap_colored = cv2.applyColorMap(scaled_8u, cv2.COLORMAP_JET)
    overlay = cv2.addWeighted(bgr_image, 0.65, heatmap_colored, 0.35, 0)
    return overlay


def detect_image_anomalies(
    image_input: Union[np.ndarray, Image.Image],
    regions: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Function Contract:
        detect_image_anomalies(image, regions) -> flagged regions + heatmap

    Returns:
        {
            "flagged_regions": List[Dict[str, Any]],
            "heatmap_overlay": np.ndarray (BGR),
            "anomaly_score": float,  # 0.0 (pristine) to 1.0 (highly suspicious)
            "metrics": Dict[str, Any],
            "summary": str,
        }
    """
    if isinstance(image_input, Image.Image):
        bgr = cv2.cvtColor(np.array(image_input.convert("RGB")), cv2.COLOR_RGB2BGR)
    elif isinstance(image_input, np.ndarray):
        bgr = image_input.copy()
    else:
        raise ValueError(f"Unsupported image input type: {type(image_input)}")

    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    # 1. Error Level Analysis
    ela_map, mean_ela, max_ela_var = compute_error_level_analysis(bgr)

    # 2. Noise Inconsistency (masked for text)
    noise_map, noise_inconsistency = compute_noise_inconsistency(gray)

    # 3. Copy-Move Forgery Detection (shift-vector clustered)
    copy_move_pairs, copy_move_count = detect_copy_move_forgery(gray)

    # 4. Regional Blur / Discontinuity checks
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
                        "anomaly_type": "blur_erasure_smudge",
                        "severity": "MEDIUM",
                        "detail": f"Unusually low laplacian variance ({blur_info['laplacian_var']}) indicates potential erasure or blur.",
                    })

    # Flag ELA compression variance
    if max_ela_var > 650.0:
        flagged_regions.append({
            "region": "global_compression",
            "anomaly_type": "ela_variance_spike",
            "severity": "HIGH",
            "detail": f"Significant JPEG error level variance ({max_ela_var}) indicates spliced or edited segments.",
        })

    # Flag Copy-Move Clones
    if copy_move_count >= 5:
        flagged_regions.append({
            "region": "replicated_patch",
            "anomaly_type": "copy_move_clusters",
            "severity": "HIGH",
            "detail": f"Detected {copy_move_count} duplicate feature keypoints with coherent displacement vectors.",
        })

    # Flag Noise Inconsistency
    if noise_inconsistency > 12.0:
        flagged_regions.append({
            "region": "sensor_noise",
            "anomaly_type": "noise_inconsistency",
            "severity": "MEDIUM",
            "detail": f"Sensor noise distribution across background patches is non-uniform (std: {noise_inconsistency}).",
        })

    # Normalized score components
    c_ela = min(1.0, max_ela_var / 750.0) * 0.40
    c_cm = min(1.0, copy_move_count / 8.0) * 0.40
    c_noise = min(1.0, noise_inconsistency / 15.0) * 0.20

    anomaly_score = round(float(c_ela + c_cm + c_noise), 3)
    anomaly_score = min(1.0, max(0.0, anomaly_score))

    overlay = generate_heatmap_overlay(bgr, ela_map, noise_map, copy_move_pairs)

    summary = (
        f"Forensic scan complete. Anomaly index: {anomaly_score:.2f}. "
        f"{len(flagged_regions)} review indicator(s) surfaced."
    )

    return {
        "flagged_regions": flagged_regions,
        "heatmap_overlay": overlay,
        "anomaly_score": anomaly_score,
        "metrics": {
            "ela_mean_error": mean_ela,
            "ela_max_variance": max_ela_var,
            "noise_inconsistency": noise_inconsistency,
            "copy_move_matches": copy_move_count,
        },
        "summary": summary,
    }
