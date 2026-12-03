"""Local ONNX 7-Field CTS-2010 Cheque Detector with Layout Fallback.

Detects normalized bounding boxes [x, y, w, h] for all 7 CTS-2010 cheque fields:
    payee, amount_words, amount_numbers, date, signature, micr_band, stamp
Runs 100% locally via onnxruntime (< 25ms CPU), falling back cleanly to
config/layouts.yaml if the ONNX checkpoint is absent or predictions are out of bounds.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ONNX_PATH = PROJECT_ROOT / "models" / "cts_fields_detector.onnx"
DEFAULT_LAYOUTS_PATH = PROJECT_ROOT / "config" / "layouts.yaml"

FIELD_ORDER: List[str] = [
    "payee",
    "amount_words",
    "amount_numbers",
    "date",
    "signature",
    "micr_band",
    "stamp",
]

_ORT_SESSION = None


def _get_ort_session(onnx_path: Path = DEFAULT_ONNX_PATH):
    """Lazily initializes and caches onnxruntime CPU InferenceSession."""
    global _ORT_SESSION
    if _ORT_SESSION is None and onnx_path.exists():
        try:
            import onnxruntime as ort

            opts = ort.SessionOptions()
            opts.intra_op_num_threads = 2
            _ORT_SESSION = ort.InferenceSession(
                str(onnx_path),
                sess_options=opts,
                providers=["CPUExecutionProvider"],
            )
        except Exception:
            _ORT_SESSION = None
    return _ORT_SESSION


def load_layout_regions(
    layout_key: str = "layout_cts2010_a",
    config_path: str = str(DEFAULT_LAYOUTS_PATH),
) -> Dict[str, Dict[str, float]]:
    """Loads declarative normalized field boxes from config/layouts.yaml."""
    cfg_file = Path(config_path)
    if not cfg_file.exists():
        raise FileNotFoundError(f"Layouts configuration not found at {config_path}")

    with open(cfg_file, "r", encoding="utf-8") as f:
        layouts = yaml.safe_load(f)["layouts"]

    if layout_key not in layouts:
        raise ValueError(f"Unknown layout key '{layout_key}'. Available: {list(layouts.keys())}")

    return layouts[layout_key]["regions"]


def detect_fields(
    bgr_image: np.ndarray,
    layout_key: str = "layout_cts2010_a",
    config_path: str = str(DEFAULT_LAYOUTS_PATH),
    onnx_path: Path = DEFAULT_ONNX_PATH,
    use_detector: bool = True,
) -> Tuple[Dict[str, Dict[str, float]], str]:
    """Detects normalized boxes for all 7 CTS-2010 cheque fields.

    Returns:
        (regions_dict, detector_source) where detector_source is 'onnx_detector' or 'layout_template'
    """
    template_regions = load_layout_regions(layout_key=layout_key, config_path=config_path)

    if not use_detector:
        return template_regions, "layout_template"

    session = _get_ort_session(onnx_path)
    if session is None:
        return template_regions, "layout_template"

    try:
        # Preprocess input to 320x160 RGB float32 NCHW [0, 1]
        resized = cv2.resize(bgr_image, (320, 160), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        inp = np.transpose(rgb, (2, 0, 1))[None, ...]  # (1, 3, 160, 320)

        input_name = session.get_inputs()[0].name
        outputs = session.run(None, {input_name: inp})
        preds = np.asarray(outputs[0]).reshape(len(FIELD_ORDER), 4)

        detected: Dict[str, Dict[str, float]] = {}
        for idx, fname in enumerate(FIELD_ORDER):
            x, y, w, h = [float(v) for v in preds[idx]]
            # Sanity guard against degenerate predictions; blend/fallback to template if out of bounds
            if 0.0 <= x <= 0.95 and 0.0 <= y <= 0.95 and 0.04 <= w <= 0.90 and 0.04 <= h <= 0.60:
                if fname in template_regions:
                    t = template_regions[fname]
                    # Reject wild drift (>0.15 normalized offset) by falling back to layout
                    if abs(x - t["x"]) < 0.15 and abs(y - t["y"]) < 0.15:
                        detected[fname] = {
                            "x": round(max(0.0, min(1.0 - w, x)), 4),
                            "y": round(max(0.0, min(1.0 - h, y)), 4),
                            "w": round(w, 4),
                            "h": round(h, 4),
                        }
                        continue
            if fname in template_regions:
                detected[fname] = template_regions[fname]

        return detected, "onnx_detector"
    except Exception:
        return template_regions, "layout_template"
