"""Image Preprocessing and Validation Pipeline for Cheque Audit.

Contract:
    preprocess_image(image_input) -> Tuple[np.ndarray, Dict[str, Any]]
Validates file integrity and bounds, corrects perspective warp if captured on
a contrasting background, deskews tilted scans via line-orientation analysis,
denoises background grain, and applies CLAHE contrast enhancement.
"""

from pathlib import Path
from typing import Any, Dict, Tuple, Union

import cv2
import numpy as np
from PIL import Image


def validate_image(
    image: np.ndarray,
    min_width: int = 600,
    min_height: int = 250,
    max_width: int = 6000,
    max_height: int = 4000,
) -> Dict[str, Any]:
    """Validates cheque image dimensions, aspect ratio, and color channels."""
    if image is None or not isinstance(image, np.ndarray) or image.size == 0:
        return {
            "is_valid": False,
            "error": "Image is empty, unreadable, or corrupted.",
        }

    h, w = image.shape[:2]
    aspect_ratio = float(w) / float(max(h, 1))

    if w < min_width or h < min_height:
        return {
            "is_valid": False,
            "error": f"Image resolution ({w}x{h}) is too low. Minimum required: {min_width}x{min_height}.",
            "width": w,
            "height": h,
            "aspect_ratio": round(aspect_ratio, 2),
        }

    if w > max_width or h > max_height:
        return {
            "is_valid": False,
            "error": f"Image resolution ({w}x{h}) exceeds maximum supported dimensions ({max_width}x{max_height}).",
            "width": w,
            "height": h,
            "aspect_ratio": round(aspect_ratio, 2),
        }

    if not (1.5 <= aspect_ratio <= 3.2):
        return {
            "is_valid": False,
            "error": f"Aspect ratio ({aspect_ratio:.2f}) does not match standard cheque proportions (1.5 - 3.2).",
            "width": w,
            "height": h,
            "aspect_ratio": round(aspect_ratio, 2),
        }

    return {
        "is_valid": True,
        "width": w,
        "height": h,
        "aspect_ratio": round(aspect_ratio, 2),
        "channels": image.shape[2] if len(image.shape) > 2 else 1,
    }


def _order_quad_points(pts: np.ndarray) -> np.ndarray:
    """Orders 4 corner points as [top-left, top-right, bottom-right, bottom-left]."""
    rect = np.zeros((4, 2), dtype=np.float32)
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect


def correct_perspective(bgr_image: np.ndarray) -> Tuple[np.ndarray, bool]:
    """Applies 4-point perspective rectification when a tilted cheque sheet is framed on a dark background."""
    h, w = bgr_image.shape[:2]
    gray = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)

    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return bgr_image, False

    img_area = float(w * h)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)
    for cnt in contours[:3]:
        area = cv2.contourArea(cnt)
        # Only warp if contour clearly represents a framed document (45% to 94% of image)
        if not (0.45 * img_area <= area <= 0.94 * img_area):
            continue
        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.02 * peri, True)
        if len(approx) == 4:
            quad = _order_quad_points(approx.reshape(4, 2).astype(np.float32))
            width_top = np.linalg.norm(quad[1] - quad[0])
            width_bot = np.linalg.norm(quad[2] - quad[3])
            height_left = np.linalg.norm(quad[3] - quad[0])
            height_right = np.linalg.norm(quad[2] - quad[1])
            max_w = int(max(width_top, width_bot))
            max_h = int(max(height_left, height_right))
            if max_w >= 500 and max_h >= 200 and (1.5 <= max_w / float(max_h) <= 3.2):
                dst = np.array(
                    [[0, 0], [max_w - 1, 0], [max_w - 1, max_h - 1], [0, max_h - 1]],
                    dtype=np.float32,
                )
                mat = cv2.getPerspectiveTransform(quad, dst)
                warped = cv2.warpPerspective(bgr_image, mat, (max_w, max_h), flags=cv2.INTER_CUBIC)
                return warped, True
    return bgr_image, False


def estimate_skew_angle(gray_image: np.ndarray) -> float:
    """Estimates rotational skew angle using Hough line & horizontal text-line orientation.

    Returns the angle (in degrees) of the tilt so deskew_image can rotate it back to horizontal.
    Positive return means image lines slope downward-right (or clockwise/CCW consistent with warpAffine).
    """
    h, w = gray_image.shape[:2]
    # Crop inner 90% ROI to avoid rotated canvas corner borders biasing orientation
    mx, my = max(10, int(w * 0.05)), max(10, int(h * 0.05))
    roi = gray_image[my:h - my, mx:w - mx]
    if roi.size == 0:
        return 0.0

    # 1. Probabilistic Hough lines on crisp edges (catches cheque rule lines and text baselines)
    edges = cv2.Canny(roi, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(
        edges,
        rho=1,
        theta=np.pi / 1800.0,  # 0.1 degree precision
        threshold=80,
        minLineLength=max(60, int(w * 0.12)),
        maxLineGap=15,
    )

    angles = []
    if lines is not None:
        for line in np.asarray(lines).reshape(-1, 4):
            x1, y1, x2, y2 = int(line[0]), int(line[1]), int(line[2]), int(line[3])
            if x2 == x1:
                continue
            ang = float(np.degrees(np.arctan2(y2 - y1, x2 - x1)))
            if abs(ang) <= 15.0:
                angles.append(ang)

    if len(angles) >= 3:
        return round(float(np.median(angles)), 2)

    # 2. Fallback: morphological text-line blob orientation
    binary = cv2.adaptiveThreshold(
        roi, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 15, 10
    )
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 3))
    connected = cv2.dilate(binary, kernel, iterations=1)
    contours, _ = cv2.findContours(connected, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    blob_angles = []
    for cnt in contours:
        if cv2.contourArea(cnt) < 250:
            continue
        rect = cv2.minAreaRect(cnt)
        rw, rh = rect[1]
        ang = rect[2]
        if rw < rh:
            ang = ang - 90.0
        # Normalize to [-45, 45]
        while ang < -45.0:
            ang += 90.0
        while ang > 45.0:
            ang -= 90.0
        if abs(ang) <= 15.0:
            blob_angles.append(float(ang))

    if blob_angles:
        return round(float(np.median(blob_angles)), 2)
    return 0.0


def deskew_image(image: np.ndarray, angle: float) -> np.ndarray:
    """Rotates image around its center to correct skew (OpenCV CCW positive angle)."""
    if abs(angle) < 0.2:
        return image

    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    # In image coords (y downward), a line with slope dy/dx > 0 has positive atan2 angle;
    # rotating by +angle in cv2.getRotationMatrix2D (CCW) levels it back to horizontal.
    rot_mat = cv2.getRotationMatrix2D(center, angle, 1.0)
    deskewed = cv2.warpAffine(
        image,
        rot_mat,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(255, 255, 255) if len(image.shape) > 2 else 255,
    )
    return deskewed


def adaptive_threshold_binarize(gray_image: np.ndarray) -> np.ndarray:
    """Applies Gaussian adaptive thresholding to isolate ink foreground from paper background."""
    return cv2.adaptiveThreshold(
        gray_image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 21, 10
    )


def enhance_contrast_clahe(bgr_image: np.ndarray) -> np.ndarray:
    """Applies CLAHE on the L-channel of LAB color space to equalize lighting without shifting colors."""
    lab = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced_l = clahe.apply(l_channel)

    merged_lab = cv2.merge([enhanced_l, a_channel, b_channel])
    return cv2.cvtColor(merged_lab, cv2.COLOR_LAB2BGR)


def preprocess_image(
    image_input: Union[np.ndarray, Image.Image, str, Path],
    denoise: bool = True,
    apply_clahe: bool = True,
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Master preprocessing pipeline.

    Function Contract:
        preprocess_image(image) -> cleaned_bgr_image, validation_metadata
    """
    if isinstance(image_input, (str, Path)):
        img = cv2.imread(str(image_input), cv2.IMREAD_COLOR)
    elif isinstance(image_input, Image.Image):
        rgb_np = np.array(image_input.convert("RGB"))
        img = cv2.cvtColor(rgb_np, cv2.COLOR_RGB2BGR)
    elif isinstance(image_input, np.ndarray):
        img = image_input.copy()
    else:
        raise ValueError(f"Unsupported image input type: {type(image_input)}")

    val_meta = validate_image(img)
    if not val_meta["is_valid"]:
        return img, {
            "validation": val_meta,
            "status": "REJECTED_INPUT",
            "applied_steps": [],
        }

    applied_steps = ["dimension_and_aspect_validation"]

    # Perspective correction for camera-captured scans
    img, persp_applied = correct_perspective(img)
    if persp_applied:
        applied_steps.append("perspective_correction")

    # Deskewing
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    skew_angle = estimate_skew_angle(gray)
    if abs(skew_angle) >= 0.2:
        img = deskew_image(img, skew_angle)
        applied_steps.append(f"deskew_{skew_angle:.2f}_deg")

    # Denoising (Bilateral filter preserves sharp text edges while removing grain)
    if denoise:
        img = cv2.bilateralFilter(img, d=5, sigmaColor=35, sigmaSpace=35)
        applied_steps.append("bilateral_denoise")

    # Contrast Enhancement
    if apply_clahe:
        img = enhance_contrast_clahe(img)
        applied_steps.append("clahe_contrast_enhancement")

    # Adaptive Thresholding foreground ink density validation
    gray_after = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _thresh_map = adaptive_threshold_binarize(gray_after)
    applied_steps.append("adaptive_threshold")

    metadata = {
        "validation": val_meta,
        "status": "PREPROCESSED_SUCCESS",
        "skew_angle": round(skew_angle, 2),
        "perspective_corrected": persp_applied,
        "applied_steps": applied_steps,
        "final_shape": list(img.shape),
    }

    return img, metadata
