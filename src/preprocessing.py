"""Image Preprocessing and Validation Pipeline for Cheque Audit.

Contract:
    preprocess_image(image_input) -> Tuple[np.ndarray, Dict[str, Any]]
Validates file integrity, deskews tilted scans, denoises background noise,
and applies Contrast Limited Adaptive Histogram Equalization (CLAHE).
"""

from pathlib import Path
from typing import Union, Tuple, Dict, Any, Optional
import cv2
import numpy as np
from PIL import Image


def validate_image(image: np.ndarray, min_width: int = 600, min_height: int = 250) -> Dict[str, Any]:
    """Validates cheque image dimensions, aspect ratio, and color channels."""
    if image is None or not isinstance(image, np.ndarray) or image.size == 0:
        return {
            "is_valid": False,
            "error": "Image is empty, unreadable, or corrupted.",
        }

    h, w = image.shape[:2]
    aspect_ratio = float(w) / float(h)

    # CTS-2010 cheques standard aspect ratio is ~2.18 (acceptable range 1.6 to 3.0)
    if w < min_width or h < min_height:
        return {
            "is_valid": False,
            "error": f"Image resolution ({w}x{h}) is too low. Minimum required: {min_width}x{min_height}.",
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


def estimate_skew_angle(gray_image: np.ndarray) -> float:
    """Estimates skew angle of a scanned document using minAreaRect on edge contours."""
    # Invert and threshold to highlight text lines
    thresh = cv2.adaptiveThreshold(
        gray_image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 15, 10
    )

    # Find non-zero points
    pts = np.column_stack(np.where(thresh > 0))
    if len(pts) < 100:
        return 0.0

    rect = cv2.minAreaRect(pts)
    angle = rect[-1]

    # Normalize OpenCV angle conventions
    if angle < -45:
        angle = -(90 + angle)
    elif angle > 45:
        angle = 90 - angle

    # Constrain reasonable skew range (-15 to +15 deg)
    if abs(angle) > 15.0:
        return 0.0
    return float(angle)


def deskew_image(image: np.ndarray, angle: float) -> np.ndarray:
    """Rotates image around its center to correct skew."""
    if abs(angle) < 0.2:
        return image

    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    rot_mat = cv2.getRotationMatrix2D(center, -angle, 1.0)
    deskewed = cv2.warpAffine(
        image,
        rot_mat,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(255, 255, 255) if len(image.shape) > 2 else 255,
    )
    return deskewed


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

    Args:
        image_input: File path, PIL Image, or BGR numpy array.
        denoise: Whether to apply fast bilateral filter.
        apply_clahe: Whether to apply CLAHE contrast enhancement.

    Returns:
        (cleaned_bgr_image, metadata_dict)
    """
    # 1. Load input into OpenCV BGR format
    if isinstance(image_input, (str, Path)):
        img = cv2.imread(str(image_input), cv2.IMREAD_COLOR)
    elif isinstance(image_input, Image.Image):
        rgb_np = np.array(image_input.convert("RGB"))
        img = cv2.cvtColor(rgb_np, cv2.COLOR_RGB2BGR)
    elif isinstance(image_input, np.ndarray):
        img = image_input.copy()
    else:
        raise ValueError(f"Unsupported image input type: {type(image_input)}")

    # 2. Input validation
    val_meta = validate_image(img)
    if not val_meta["is_valid"]:
        return img, {
            "validation": val_meta,
            "status": "REJECTED_INPUT",
            "applied_steps": [],
        }

    applied_steps = ["dimension_and_aspect_validation"]

    # 3. Deskewing
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    skew_angle = estimate_skew_angle(gray)
    if abs(skew_angle) >= 0.2:
        img = deskew_image(img, skew_angle)
        applied_steps.append(f"deskew_{skew_angle:.2f}_deg")

    # 4. Denoising (Bilateral filter preserves sharp text edges while removing sensor grain)
    if denoise:
        img = cv2.bilateralFilter(img, d=5, sigmaColor=35, sigmaSpace=35)
        applied_steps.append("bilateral_denoise")

    # 5. Contrast Enhancement
    if apply_clahe:
        img = enhance_contrast_clahe(img)
        applied_steps.append("clahe_contrast_enhancement")

    metadata = {
        "validation": val_meta,
        "status": "PREPROCESSED_SUCCESS",
        "skew_angle": round(skew_angle, 2),
        "applied_steps": applied_steps,
        "final_shape": list(img.shape),
    }

    return img, metadata
