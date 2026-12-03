"""End-to-End CPU Latency, Offline Locality, and Accuracy Benchmark Script."""

import json
import re
import sys
import time
from pathlib import Path

import cv2
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.amount_validation import validate_amounts
from backend.data_generator import ChequeTamperGenerator, SyntheticChequeGenerator
from backend.field_ocr import extract_fields
from backend.image_forensics import detect_image_anomalies
from backend.payee_validation import validate_payee
from backend.pipeline import warmup_models
from backend.preprocessing import preprocess_image
from backend.risk_engine import build_risk_summary
from backend.signature_similarity import compare_signature_embedding, extract_signature_embedding


def scan_offline_locality() -> list:
    patterns = [
        r"\bimport\s+requests\b", r"\bfrom\s+requests\b",
        r"\bimport\s+urllib\b", r"\bfrom\s+urllib\b",
        r"\bimport\s+httpx\b", r"\bfrom\s+httpx\b",
        r"\bimport\s+openai\b", r"\bfrom\s+openai\b",
        r"huggingface_hub", r"hf_hub_download",
    ]
    hits = []
    for pf in sorted((PROJECT_ROOT / "backend").glob("*.py")):
        txt = pf.read_text(encoding="utf-8", errors="ignore")
        for pat in patterns:
            if re.search(pat, txt):
                hits.append(f"{pf.name}: {pat}")
    return hits


def run_benchmark(num_cheques: int = 6):
    warmup_models()
    gen = SyntheticChequeGenerator()
    tamp = ChequeTamperGenerator()

    latencies = []
    stage_times = {"pre": [], "ocr": [], "txt": [], "sig": [], "for": [], "fus": []}
    correct_triage = 0
    total_cases = 0

    for i in range(num_cheques):
        lk = ["layout_cts2010_a", "layout_cts2010_b", "layout_cts2010_c"][i % 3]
        c_pil, c_meta = gen.generate_single(f"BM_{i}", layout_key=lk, amount_numeric=25000, payee="Aarav Sharma", seed=500 + i)
        c_bgr = cv2.cvtColor(np.array(c_pil), cv2.COLOR_RGB2BGR)
        h, w = c_bgr.shape[:2]
        s_reg = gen.layouts_cfg[lk]["regions"]["signature"]
        ref_crop = c_bgr[int(s_reg["y"]*h):int((s_reg["y"]+s_reg["h"])*h), int(s_reg["x"]*w):int((s_reg["x"]+s_reg["w"])*w)]
        ref_emb = extract_signature_embedding(ref_crop)

        for variant_name, img_pil, is_clean in [
            ("clean", c_pil, True),
            ("amount_alt", tamp.apply_amount_alteration(c_pil, c_meta)[0], False),
        ]:
            bgr = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
            t_start = time.perf_counter()

            t0 = time.perf_counter(); cleaned, p_meta = preprocess_image(bgr); stage_times["pre"].append(time.perf_counter() - t0)
            t0 = time.perf_counter(); ocr_res = extract_fields(cleaned, layout_key=lk); stage_times["ocr"].append(time.perf_counter() - t0)
            t0 = time.perf_counter()
            amt = validate_amounts(ocr_res["fields"]["amount_numbers"]["text"], ocr_res["fields"]["amount_words"]["text"], ocr_confidence=ocr_res["overall_confidence"])
            pay = validate_payee(ocr_res["fields"]["payee"]["text"], "Aarav Sharma")
            stage_times["txt"].append(time.perf_counter() - t0)
            t0 = time.perf_counter(); sig = compare_signature_embedding(ocr_res["signature_crop"], ref_emb); stage_times["sig"].append(time.perf_counter() - t0)
            t0 = time.perf_counter(); fr = detect_image_anomalies(cleaned, regions=ocr_res); stage_times["for"].append(time.perf_counter() - t0)
            t0 = time.perf_counter()
            risk = build_risk_summary({
                "input_validation": {"is_valid": True, "skew_angle": p_meta.get("skew_angle", 0.0)},
                "amount_validation": amt, "payee_validation": pay,
                "signature_verification": sig, "image_forensics": fr,
            })
            stage_times["fus"].append(time.perf_counter() - t0)

            latencies.append(time.perf_counter() - t_start)
            total_cases += 1
            if is_clean and risk["risk_level"] == "LOW RISK":
                correct_triage += 1
            elif not is_clean and risk["risk_level"] in ("MEDIUM RISK", "HIGH RISK"):
                correct_triage += 1

    cloud_hits = scan_offline_locality()
    report = {
        "cases_evaluated": total_cases,
        "triage_accuracy": round(correct_triage / max(1, total_cases), 3),
        "cpu_latency_seconds": {
            "median": round(float(np.median(latencies)), 3),
            "p95": round(float(np.percentile(latencies, 95)), 3),
            "max": round(float(np.max(latencies)), 3),
            "target_bound": 5.0,
            "stage_medians": {k: round(float(np.median(v)), 4) for k, v in stage_times.items()},
        },
        "outbound_cloud_imports": cloud_hits,
    }
    print(json.dumps(report, indent=2))
    assert report["cpu_latency_seconds"]["p95"] < 5.0, "P95 CPU latency exceeded 5.0s!"
    assert len(cloud_hits) == 0, f"Cloud imports detected: {cloud_hits}"


if __name__ == "__main__":
    run_benchmark()
