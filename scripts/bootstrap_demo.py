"""Demo & Presentation Bootstrap Script.

Generates synthetic CTS-2010 dataset images (data_synthetic/*.png),
initializes the 5-table SQLite database, and enrolls 3 encrypted demo accounts
for immediate live Auditor and Admin demonstration.
"""

import sys
from pathlib import Path

import cv2
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.data_generator import SyntheticChequeGenerator, build_full_dataset
from backend.database import DEFAULT_DB_PATH, enroll_signature_reference, init_database
from backend.field_ocr import crop_region
from backend.signature_similarity import extract_signature_embedding


def bootstrap():
    print("[1/3] Initializing 5-table SQLite database...")
    init_database(DEFAULT_DB_PATH)

    sample_check = PROJECT_ROOT / "data_synthetic" / "CHK_0001_clean.png"
    if not sample_check.exists():
        print("[2/3] Generating synthetic CTS-2010 dataset images...")
        summary = build_full_dataset(num_clean=30, output_dir=str(PROJECT_ROOT / "data_synthetic"))
        print("  Dataset summary:", summary["summary"])
    else:
        print("[2/3] Synthetic dataset PNGs already present.")

    print("[3/3] Enrolling 3 encrypted demo accounts into SignatureRef...")
    gen = SyntheticChequeGenerator()
    demo_accounts = [
        ("ACC_1001", "Aarav Sharma", "APEX0001024", "layout_cts2010_a", 101),
        ("ACC_1002", "Priya Patel", "MCBL0003091", "layout_cts2010_b", 202),
        ("ACC_1003", "Vikramaditya Singh", "FTBK0005118", "layout_cts2010_c", 303),
    ]
    for acc_id, holder, bank_code, lk, seed in demo_accounts:
        pil_img, _ = gen.generate_single(f"ENROLL_{acc_id}", layout_key=lk, payee=holder, seed=seed)
        bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        sig_reg = gen.layouts_cfg[lk]["regions"]["signature"]
        sig_crop, _ = crop_region(bgr, sig_reg)
        emb = extract_signature_embedding(sig_crop)
        if emb is not None:
            rec = enroll_signature_reference(
                account_id=acc_id,
                holder_name=holder,
                embedding=emb,
                enrolled_by="bootstrap_admin",
                bank_code=bank_code,
                db_path=DEFAULT_DB_PATH,
            )
            print(f"  Enrolled {acc_id} ({holder}) -> ref={rec['ref_id'][:8]}... sha256={rec['embedding_sha256'][:12]}...")

    print("Bootstrap complete! Ready for live presentation.")


if __name__ == "__main__":
    bootstrap()
