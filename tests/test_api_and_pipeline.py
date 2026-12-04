"""End-to-End FastAPI Contracts, RBAC Security, Latency & Input Hardening Tests."""

import time
import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

import backend.api as api_mod
import backend.database as db_mod
import backend.pipeline as pipe_mod
import backend.risk_engine as re_mod
from backend.data_generator import SyntheticChequeGenerator


@pytest.fixture
def isolated_client(tmp_path, monkeypatch):
    test_db = tmp_path / "api_test.db"
    monkeypatch.setattr(api_mod, "DEFAULT_DB_PATH", test_db)
    monkeypatch.setattr(db_mod, "DEFAULT_DB_PATH", test_db)
    monkeypatch.setattr(pipe_mod, "HEATMAPS_DIR", tmp_path / "heatmaps")
    monkeypatch.setattr(re_mod, "DB_PATH", test_db)
    db_mod.init_database(test_db)
    return TestClient(api_mod.app)


def _get_token(client: TestClient, username: str, password: str) -> str:
    res = client.post("/api/auth/token", json={"username": username, "password": password})
    assert res.status_code == 200
    return res.json()["access_token"]


def test_full_api_workflows_rbac_and_latency(isolated_client):
    client = isolated_client

    # Unauthenticated request rejected
    assert client.get("/api/log").status_code == 401

    auditor_tok = _get_token(client, "auditor", "auditor123")
    admin_tok = _get_token(client, "admin", "admin123")
    aud_headers = {"Authorization": f"Bearer {auditor_tok}"}
    adm_headers = {"Authorization": f"Bearer {admin_tok}"}

    # Generate synthetic cheque & extract signature crop for enrollment
    gen = SyntheticChequeGenerator()
    pil_img, meta = gen.generate_single("API_E2E_001", layout_key="layout_cts2010_a", amount_numeric=50000, payee="Aarav Sharma", seed=77)
    bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    _, chk_png = cv2.imencode(".png", bgr)

    # Signature crop from layout_cts2010_a
    h, w = bgr.shape[:2]
    sig_crop = bgr[int(0.64 * h):int(0.88 * h), int(0.68 * w):int(0.96 * w)]
    _, sig_png = cv2.imencode(".png", sig_crop)

    # RBAC: auditor cannot enroll signatures (403)
    r_forbid = client.post(
        "/api/signatures/enroll",
        headers=aud_headers,
        data={"account_id": "ACC_77", "holder_name": "Aarav Sharma"},
        files={"file": ("sig.png", sig_png.tobytes(), "image/png")},
    )
    assert r_forbid.status_code == 403

    # Admin enrolls signature (201)
    r_enroll = client.post(
        "/api/signatures/enroll",
        headers=adm_headers,
        data={"account_id": "ACC_77", "holder_name": "Aarav Sharma"},
        files={"file": ("sig.png", sig_png.tobytes(), "image/png")},
    )
    assert r_enroll.status_code == 201
    assert r_enroll.json()["account_id"] == "ACC_77"

    # Warmup once, then measure warm CPU latency of POST /api/audit
    client.post(
        "/api/audit",
        headers=aud_headers,
        data={"account_id": "ACC_77", "expected_payee": "Aarav Sharma", "expected_amount": "50000", "layout_key": "layout_cts2010_a"},
        files={"file": ("chk.png", chk_png.tobytes(), "image/png")},
    )

    t0 = time.perf_counter()
    r_audit = client.post(
        "/api/audit",
        headers=aud_headers,
        data={"account_id": "ACC_77", "expected_payee": "Aarav Sharma", "expected_amount": "50000", "layout_key": "layout_cts2010_a"},
        files={"file": ("chk.png", chk_png.tobytes(), "image/png")},
    )
    elapsed = time.perf_counter() - t0
    assert r_audit.status_code == 200
    body = r_audit.json()
    assert "check_id" in body and "risk" in body and "reasons" in body and "heatmap_url" in body
    assert body["triad_checks"]["signature_check"]["status"] == "PASS"
    assert elapsed < 5.0, f"Warm CPU audit latency {elapsed:.2f}s exceeded 5.0s target"

    cid = body["check_id"]
    # GET /api/checks/{id}
    r_get = client.get(f"/api/checks/{cid}", headers=aud_headers)
    assert r_get.status_code == 200
    assert r_get.json()["check_id"] == cid

    # POST /api/checks/{id}/review
    r_rev = client.post(f"/api/checks/{cid}/review", headers=aud_headers, json={"decision": "approve"})
    assert r_rev.status_code == 200
    assert r_rev.json()["reviewer_decision"] == "approve"

    # GET /api/log paginated
    r_log = client.get("/api/log?page=1&page_size=10", headers=aud_headers)
    assert r_log.status_code == 200
    assert r_log.json()["total"] >= 2

    # Input hardening checks: corrupt (400), unknown layout (400), undersized (422), oversized (413)
    assert client.post("/api/audit", headers=aud_headers, files={"file": ("bad.png", b"corrupt", "image/png")}).status_code == 400
    assert client.post("/api/audit", headers=aud_headers, data={"layout_key": "invalid_layout"}, files={"file": ("chk.png", chk_png.tobytes(), "image/png")}).status_code == 400

    tiny = np.zeros((40, 40, 3), dtype=np.uint8)
    _, tiny_png = cv2.imencode(".png", tiny)
    assert client.post("/api/audit", headers=aud_headers, files={"file": ("tiny.png", tiny_png.tobytes(), "image/png")}).status_code == 422

    big_payload = b"0" * (10 * 1024 * 1024 + 10)
    assert client.post("/api/audit", headers=aud_headers, files={"file": ("big.png", big_payload, "image/png")}).status_code == 413


def test_non_cheque_images_flagged_high_risk(isolated_client):
    """Verify non-cheque webcam photos (room/object/blank paper) are NEVER scored LOW RISK."""
    client = isolated_client
    tok = _get_token(client, "auditor", "auditor123")
    headers = {"Authorization": f"Bearer {tok}"}

    # 1. Colorful / dark natural non-cheque scene with cheque aspect ratio (1200x550)
    rng = np.random.default_rng(123)
    scene = rng.integers(20, 120, size=(550, 1200, 3), dtype=np.uint8)
    _, scene_png = cv2.imencode(".png", scene)
    r1 = client.post("/api/audit", headers=headers, files={"file": ("room.png", scene_png.tobytes(), "image/png")})
    assert r1.status_code == 200
    body1 = r1.json()
    assert body1["risk_assessment"]["risk_score"] >= 65
    assert body1["risk_assessment"]["risk_level"] == "HIGH RISK"
    assert any("NON-CHEQUE" in r for r in body1["risk_assessment"]["reasons"])

    # 2. Blank white sheet with cheque aspect ratio (zero text fields)
    blank = np.full((550, 1200, 3), 245, dtype=np.uint8)
    _, blank_png = cv2.imencode(".png", blank)
    r2 = client.post("/api/audit", headers=headers, files={"file": ("blank.png", blank_png.tobytes(), "image/png")})
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2["risk_assessment"]["risk_score"] >= 75
    assert body2["risk_assessment"]["risk_level"] == "HIGH RISK"
    assert any("NON-CHEQUE" in r for r in body2["risk_assessment"]["reasons"])

    # 3. Bright non-cheque document/screenshot with random text and numbers (no MICR / no currency words)
    doc = np.full((550, 1200, 3), 248, dtype=np.uint8)
    cv2.putText(doc, "Quarterly Project Report 2026", (120, 140), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (30, 30, 30), 2)
    cv2.putText(doc, "Summary of tasks completed this week", (120, 230), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (40, 40, 40), 2)
    cv2.putText(doc, "Page 14 of 28", (900, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (40, 40, 40), 2)
    cv2.putText(doc, "Contact: hello@example.com", (250, 495), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (50, 50, 50), 2)
    _, doc_png = cv2.imencode(".png", doc)
    r3 = client.post("/api/audit", headers=headers, files={"file": ("doc.png", doc_png.tobytes(), "image/png")})
    assert r3.status_code == 200
    body3 = r3.json()
    assert body3["risk_assessment"]["risk_score"] >= 75
    assert body3["risk_assessment"]["risk_level"] == "HIGH RISK"
    assert any("NON-CHEQUE" in r for r in body3["risk_assessment"]["reasons"])
