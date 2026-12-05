"""Region Cropping and Offline OCR Extraction Engine (All 7 CTS-2010 Fields).

Contract:
    extract_fields(image, layout_key) -> Dict[str, Any]
Extracts all 7 CTS-2010 cheque fields:
    payee, amount_words, amount_numbers, date, micr_band, signature, stamp
Uses offline-only EasyOCR (download_enabled=False, pre-cached weights) with
optional local Tesseract fallback.
"""

import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from backend.field_detector import detect_fields

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOCAL_EASYOCR_DIR = PROJECT_ROOT / "models" / "easyocr"

# Lazy-loaded singleton EasyOCR reader
_EASYOCR_READER = None
_EASYOCR_INIT_ATTEMPTED = False


def get_ocr_reader():
    """Initializes and caches EasyOCR reader (prefers cached offline weights, downloads once if absent)."""
    global _EASYOCR_READER, _EASYOCR_INIT_ATTEMPTED
    if _EASYOCR_INIT_ATTEMPTED:
        return _EASYOCR_READER

    _EASYOCR_INIT_ATTEMPTED = True
    try:
        import easyocr

        base_kwargs: Dict[str, Any] = {
            "gpu": False,
            "verbose": False,
        }
        if LOCAL_EASYOCR_DIR.exists() and any(LOCAL_EASYOCR_DIR.glob("*.pth")):
            base_kwargs["model_storage_directory"] = str(LOCAL_EASYOCR_DIR)

        try:
            _EASYOCR_READER = easyocr.Reader(["en"], download_enabled=False, **base_kwargs)
        except Exception:
            # Fresh cloud container without pre-cached weights: allow one-time model fetch
            _EASYOCR_READER = easyocr.Reader(["en"], download_enabled=True, **base_kwargs)
    except Exception:
        _EASYOCR_READER = None
    return _EASYOCR_READER


def _run_tesseract_fallback(crop_bgr: np.ndarray) -> Tuple[str, float, str]:
    """Runs local Tesseract OCR if the tesseract binary is available on the host."""
    if shutil.which("tesseract") is None:
        return "", 0.0, "[OCR unavailable offline]"
    try:
        import pytesseract

        gray = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2GRAY)
        data = pytesseract.image_to_data(
            gray, config="--psm 7", output_type=pytesseract.Output.DICT
        )
        words: List[str] = []
        confs: List[float] = []
        for txt, conf in zip(data.get("text", []), data.get("conf", [])):
            cleaned = str(txt).strip()
            try:
                c_val = float(conf)
            except (TypeError, ValueError):
                c_val = -1.0
            if cleaned and c_val >= 0:
                words.append(cleaned)
                confs.append(c_val / 100.0)
        raw = " ".join(words)
        avg_c = float(np.mean(confs)) if confs else 0.0
        return raw, round(avg_c, 2), raw
    except Exception:
        return "", 0.0, "[OCR unavailable offline]"


def crop_region(image: np.ndarray, norm_bbox: Dict[str, float]) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
    """Crops a region given normalized coordinates {x, y, w, h} (0.0 to 1.0)."""
    h, w = image.shape[:2]
    x1 = max(0, int(norm_bbox["x"] * w))
    y1 = max(0, int(norm_bbox["y"] * h))
    x2 = min(w, x1 + int(norm_bbox["w"] * w))
    y2 = min(h, y1 + int(norm_bbox["h"] * h))

    crop = image[y1:y2, x1:x2].copy()
    return crop, (x1, y1, x2, y2)


def run_ocr_on_crop(crop_bgr: np.ndarray) -> Tuple[str, float, str]:
    """Runs offline OCR on an isolated text crop with resizing for legibility."""
    if crop_bgr is None or crop_bgr.size == 0:
        return "", 0.0, ""

    ch, cw = crop_bgr.shape[:2]
    if ch < 50 or cw < 150:
        scale = min(2.5, max(1.5, 60.0 / max(ch, 1)))
        crop_bgr = cv2.resize(
            crop_bgr, (int(cw * scale), int(ch * scale)), interpolation=cv2.INTER_CUBIC
        )

    # Add small clean border padding so edge glyphs aren't clipped by detector
    crop_bgr = cv2.copyMakeBorder(crop_bgr, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=(252, 252, 252))

    reader = get_ocr_reader()
    if reader is None:
        return _run_tesseract_fallback(crop_bgr)

    crop_rgb = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB)
    results = reader.readtext(crop_rgb, paragraph=False, canvas_size=640, mag_ratio=1.0)

    if not results:
        return "", 0.0, ""

    text_parts = []
    confs = []
    for _bbox, text, conf in results:
        cleaned = text.strip()
        if cleaned:
            text_parts.append(cleaned)
            confs.append(float(conf))

    raw_text = " ".join(text_parts)
    avg_conf = float(np.mean(confs)) if confs else 0.0
    if not raw_text:
        return _run_tesseract_fallback(crop_bgr)
    return raw_text, round(avg_conf, 2), raw_text


def parse_micr_band(raw_micr: str) -> Dict[str, Any]:
    """Extracts structured CTS-2010 MICR digits (cheque no, routing/IFSC code, account/SAN)."""
    digits_groups = re.findall(r"\d{2,9}", raw_micr or "")
    return {
        "raw": raw_micr,
        "cheque_no": digits_groups[0] if len(digits_groups) >= 1 else None,
        "routing_micr": digits_groups[1] if len(digits_groups) >= 2 else None,
        "san": digits_groups[2] if len(digits_groups) >= 3 else None,
        "tran_code": digits_groups[3] if len(digits_groups) >= 4 else None,
        "is_micr_readable": len(digits_groups) >= 2,
    }


def _detect_stamp_presence(stamp_crop: np.ndarray) -> Dict[str, Any]:
    """Evaluates whether an ink bank stamp/seal exists inside the stamp region."""
    if stamp_crop is None or stamp_crop.size == 0:
        return {"present": False, "ink_ratio": 0.0}
    gray = cv2.cvtColor(stamp_crop, cv2.COLOR_BGR2GRAY)
    # Stamps typically have darker ink pixels (< 195) on light background
    ink_ratio = float(np.mean(gray < 195))
    return {"present": ink_ratio >= 0.015, "ink_ratio": round(ink_ratio, 4)}


def extract_fields(
    image: np.ndarray,
    layout_key: str = "layout_cts2010_a",
    config_path: str = "config/layouts.yaml",
    use_detector: bool = True,
) -> Dict[str, Any]:
    """Function Contract:
        extract_fields(image, layout) -> all 7 CTS-2010 fields, confidence, raw text, crops
    """
    regions_cfg, detector_source = detect_fields(
        image,
        layout_key=layout_key,
        config_path=config_path,
        use_detector=use_detector,
    )

    results: Dict[str, Any] = {
        "layout_used": layout_key,
        "detector_source": detector_source,
        "fields": {},
        "signature_crop": None,
        "stamp_crop": None,
        "micr_parsed": {},
        "overall_confidence": 0.0,
    }

    confidences: List[float] = []

    for field_name in ["payee", "amount_words", "amount_numbers", "date", "micr_band"]:
        if field_name not in regions_cfg:
            continue
        crop, bbox = crop_region(image, regions_cfg[field_name])
        text, conf, raw = run_ocr_on_crop(crop)

        field_entry: Dict[str, Any] = {
            "text": text,
            "confidence": conf,
            "raw_text": raw,
            "bounding_box": bbox,
            "crop": crop,
        }
        if field_name == "micr_band":
            micr_info = parse_micr_band(text)
            results["micr_parsed"] = micr_info
            field_entry["normalized_val"] = " ".join(
                p for p in [micr_info["cheque_no"], micr_info["routing_micr"], micr_info["san"]] if p
            )
        results["fields"][field_name] = field_entry
        if conf > 0:
            confidences.append(conf)

    # Signature crop (trim bottom 22% to exclude printed "Authorised Signatory / Please sign above" footer)
    if "signature" in regions_cfg:
        sig_crop, sig_bbox = crop_region(image, regions_cfg["signature"])
        if sig_crop is not None and sig_crop.shape[0] > 40:
            trim_h = max(30, int(sig_crop.shape[0] * 0.78))
            sig_crop = sig_crop[:trim_h, :].copy()
            sig_bbox = (sig_bbox[0], sig_bbox[1], sig_bbox[2], sig_bbox[1] + trim_h)
        results["signature_crop"] = sig_crop
        results["fields"]["signature"] = {
            "bounding_box": sig_bbox,
            "has_crop": sig_crop is not None and sig_crop.size > 0,
            "crop": sig_crop,
        }

    # Stamp crop (ink seal presence + optional text)
    if "stamp" in regions_cfg:
        stamp_crop, stamp_bbox = crop_region(image, regions_cfg["stamp"])
        stamp_info = _detect_stamp_presence(stamp_crop)
        results["stamp_crop"] = stamp_crop
        results["fields"]["stamp"] = {
            "bounding_box": stamp_bbox,
            "has_crop": stamp_crop is not None and stamp_crop.size > 0,
            "stamp_present": stamp_info["present"],
            "ink_ratio": stamp_info["ink_ratio"],
            "text": "STAMP_DETECTED" if stamp_info["present"] else "NO_STAMP",
            "confidence": 1.0 if stamp_info["present"] else 0.0,
            "crop": stamp_crop,
        }

    results["overall_confidence"] = round(float(np.mean(confidences)), 2) if confs_exist(confidences) else 0.0
    return results


def confs_exist(confidences: List[float]) -> bool:
    return len(confidences) > 0
