"""Region Cropping and OCR Extraction Engine.

Contract:
    extract_fields(image, layout_key) -> Dict[str, Any]
Extracts bounded regions according to normalized layout coordinates and executes
EasyOCR with confidence scoring and raw text extraction.
"""

from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List
import cv2
import numpy as np
import yaml

# Lazy-loaded singleton EasyOCR reader to save startup latency
_EASYOCR_READER = None


def get_ocr_reader():
    """Initializes and caches EasyOCR reader for English recognition."""
    global _EASYOCR_READER
    if _EASYOCR_READER is None:
        try:
            import easyocr
            # gpu=False ensures universal compatibility across machines
            _EASYOCR_READER = easyocr.Reader(["en"], gpu=False, verbose=False)
        except Exception as e:
            _EASYOCR_READER = None
    return _EASYOCR_READER


def crop_region(image: np.ndarray, norm_bbox: Dict[str, float]) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
    """Crops a region given normalized coordinates {x, y, w, h} (0.0 to 1.0).
    
    Returns:
        (cropped_image_array, (x1, y1, x2, y2))
    """
    h, w = image.shape[:2]
    x1 = max(0, int(norm_bbox["x"] * w))
    y1 = max(0, int(norm_bbox["y"] * h))
    x2 = min(w, x1 + int(norm_bbox["w"] * w))
    y2 = min(h, y1 + int(norm_bbox["h"] * h))
    
    crop = image[y1:y2, x1:x2].copy()
    return crop, (x1, y1, x2, y2)


def run_ocr_on_crop(crop_bgr: np.ndarray) -> Tuple[str, float, str]:
    """Runs OCR on an isolated text crop with preprocessing for maximum legibility.
    
    Returns:
        (cleaned_text, average_confidence, raw_ocr_text)
    """
    if crop_bgr is None or crop_bgr.size == 0:
        return "", 0.0, ""

    # Upscale small crops for better OCR recognition
    ch, cw = crop_bgr.shape[:2]
    if ch < 50 or cw < 150:
        scale = max(2.0, 60.0 / max(ch, 1))
        crop_bgr = cv2.resize(crop_bgr, (int(cw * scale), int(ch * scale)), interpolation=cv2.INTER_CUBIC)

    reader = get_ocr_reader()
    if reader is None:
        # Fallback if EasyOCR failed to load
        return "", 0.0, "[EasyOCR unavailable]"

    # EasyOCR takes RGB or grayscale
    crop_rgb = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB)
    results = reader.readtext(crop_rgb)

    if not results:
        return "", 0.0, ""

    text_parts = []
    confs = []
    for bbox, text, conf in results:
        cleaned = text.strip()
        if cleaned:
            text_parts.append(cleaned)
            confs.append(float(conf))

    raw_text = " ".join(text_parts)
    avg_conf = float(np.mean(confs)) if confs else 0.0
    return raw_text, round(avg_conf, 2), raw_text


def extract_fields(
    image: np.ndarray,
    layout_key: str = "layout_cts2010_a",
    config_path: str = "config/layouts.yaml",
) -> Dict[str, Any]:
    """Function Contract:
        extract_fields(image, layout) -> payee, numeric amount, written amount, confidence, raw text

    Extracts:
        - payee
        - amount_words
        - amount_numbers
        - signature (crop only)
        - date
    """
    cfg_file = Path(config_path)
    if not cfg_file.exists():
        raise FileNotFoundError(f"Layouts configuration not found at {config_path}")

    with open(cfg_file, "r", encoding="utf-8") as f:
        layouts = yaml.safe_load(f)["layouts"]

    if layout_key not in layouts:
        raise ValueError(f"Unknown layout key '{layout_key}'. Available: {list(layouts.keys())}")

    layout = layouts[layout_key]
    regions_cfg = layout["regions"]

    results: Dict[str, Any] = {
        "layout_used": layout_key,
        "fields": {},
        "signature_crop": None,
        "overall_confidence": 0.0,
    }

    confidences: List[float] = []

    for field_name in ["payee", "amount_words", "amount_numbers", "date"]:
        if field_name not in regions_cfg:
            continue
        crop, bbox = crop_region(image, regions_cfg[field_name])
        text, conf, raw = run_ocr_on_crop(crop)
        
        results["fields"][field_name] = {
            "text": text,
            "confidence": conf,
            "raw_text": raw,
            "bounding_box": bbox,
            "crop": crop,
        }
        if conf > 0:
            confidences.append(conf)

    # Signature is isolated as an image crop for Siamese / SSIM analysis (not text OCR)
    if "signature" in regions_cfg:
        sig_crop, sig_bbox = crop_region(image, regions_cfg["signature"])
        results["signature_crop"] = sig_crop
        results["fields"]["signature"] = {
            "bounding_box": sig_bbox,
            "has_crop": sig_crop is not None and sig_crop.size > 0,
        }

    results["overall_confidence"] = round(float(np.mean(confidences)), 2) if confidences else 0.0
    return results
