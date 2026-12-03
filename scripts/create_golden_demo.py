"""Generates the 4 Golden Demo Kit Showcase Cheques in data_synthetic/demo_samples/
and verifies their end-to-end risk classification & latency.
"""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.data_generator import ChequeTamperGenerator, SyntheticChequeGenerator
from backend.database import DEFAULT_DB_PATH, enroll_signature_reference, init_database
from backend.field_ocr import crop_region
from backend.pipeline import run_cheque_audit, warmup_models
from backend.signature_similarity import extract_signature_embedding


def build_golden_demo():
    demo_dir = PROJECT_ROOT / "data_synthetic" / "demo_samples"
    demo_dir.mkdir(parents=True, exist_ok=True)
    init_database(DEFAULT_DB_PATH)
    warmup_models()

    gen = SyntheticChequeGenerator()
    tamp = ChequeTamperGenerator()

    # Enroll ACC_DEMO_101 for Aarav Sharma (used by all 4 demo scenarios)
    clean_pil, clean_meta = gen.generate_single(
        "DEMO_01", layout_key="layout_cts2010_a", amount_numeric=12500, payee="Aarav Sharma", seed=101
    )
    clean_bgr = cv2.cvtColor(np.array(clean_pil), cv2.COLOR_RGB2BGR)
    sig_reg = gen.layouts_cfg["layout_cts2010_a"]["regions"]["signature"]
    sig_crop, _ = crop_region(clean_bgr, sig_reg)
    emb = extract_signature_embedding(sig_crop)
    if emb is not None:
        enroll_signature_reference("ACC_DEMO_101", "Aarav Sharma", emb, enrolled_by="demo_admin", db_path=DEFAULT_DB_PATH)

    # 1. 01_genuine_autoclear.png -> Low Risk
    p1 = demo_dir / "01_genuine_autoclear.png"
    clean_pil.save(p1)

    # 2. 02_amount_mismatch.png -> Legal "Twelve Thousand Five Hundred Only" vs ₹72,500/-
    amt_pil = clean_pil.copy()
    from PIL import ImageDraw
    draw2 = ImageDraw.Draw(amt_pil)
    w, h = amt_pil.size
    n_cfg = gen.layouts_cfg["layout_cts2010_a"]["regions"]["amount_numbers"]
    nx, ny, nw, nh = int(n_cfg["x"] * w), int(n_cfg["y"] * h), int(n_cfg["w"] * w), int(n_cfg["h"] * h)
    draw2.rectangle([nx + 2, ny + 2, nx + nw - 2, ny + nh - 2], fill=(255, 255, 255))
    draw2.text((nx + 8, ny + int(nh * 0.2)), "₹", fill=(50, 50, 50), font=gen.font_title)
    draw2.text((nx + 35, ny + int(nh * 0.22)), "72,500/-", fill=(10, 10, 30), font=gen.font_body)
    p2 = demo_dir / "02_amount_mismatch.png"
    amt_pil.save(p2)

    # 3. 03_payee_tamper_ela.png -> Scanned JPEG base + spliced payee alteration (glowing ELA + Payee Mismatch)
    import io
    from PIL import Image
    jpg_buf = io.BytesIO()
    clean_pil.save(jpg_buf, format="JPEG", quality=45)
    jpg_buf.seek(0)
    scanned_base = Image.open(jpg_buf).convert("RGB")
    pay_pil, _ = tamp.apply_payee_alteration(scanned_base, clean_meta)
    p3 = demo_dir / "03_payee_tamper_ela.png"
    pay_pil.save(p3)

    # 4. 04_borderline_sig_review.png -> Signature drift/forgery on clean amount & payee (Medium Risk)
    sig_pil, _ = tamp.apply_forged_signature(clean_pil, clean_meta)
    p4 = demo_dir / "04_borderline_sig_review.png"
    sig_pil.save(p4)

    scenarios = [
        ("01_genuine_autoclear.png", p1, "Aarav Sharma", 12500.0),
        ("02_amount_mismatch.png", p2, "Aarav Sharma", None),
        ("03_payee_tamper_ela.png", p3, "Aarav Sharma", 12500.0),
        ("04_borderline_sig_review.png", p4, "Aarav Sharma", 12500.0),
    ]

    print("=== Golden Demo Kit Verification ===")
    for name, path, exp_payee, exp_amt in scenarios:
        bgr = cv2.imread(str(path))
        res = run_cheque_audit(
            image_bgr=bgr,
            raw_bytes=path.read_bytes(),
            account_id="ACC_DEMO_101",
            expected_payee=exp_payee,
            expected_amount=exp_amt,
            layout_key="layout_cts2010_a",
            submitted_by="demo_auditor",
            db_path=DEFAULT_DB_PATH,
        )
        print(
            f"  {name}: risk={res['risk_summary']['risk_level']} ({res['risk_summary']['risk_score']}/100) "
            f"| latency={res['latency_seconds']}s | breakdown={res['risk_summary']['breakdown']}"
        )


if __name__ == "__main__":
    build_golden_demo()
