# PROJECT KNOWLEDGE BASE — Consolidated from GLA_MINI_PROJECT_REPORT.pdf (44 pp) + PROJECT_MASTER_DOSSIER.md

> Purpose: Single structured reference for the entire repository, architecture, models, verified metrics, and viva presentation, reconciled strictly against verified source files and tool outputs.

---

## 1. PROJECT IDENTITY

| Item | Value |
|---|---|
| Title | **Autonomous Multi-Bank Check Forgery & Payee Discrepancy Audit Engine** |
| Subtitle | A Local Decision-Support Prototype for Indian CTS-2010 Cheque Image Review |
| Institution | GLA University, Mathura — Dept. of Computer Engineering and Applications |
| Degree / Doc type | B.Tech CSE (AI & ML) — **Mini Project Report**, December 2026 |
| Team | **Team Arch / ID 117** |
| Repo | `Check_Forgery_Audit_Engine` at `D:\ACTIVE_PROJECTS\Check_Forgery_Audit_Engine\ML_mini_project` |
| Mentor / Course code | Deliberately blank (left for departmental entry) |

**Team & ownership**
- **Anmol Gola (`12515500066`)** — Team Lead: Systems, Fusion, API & Security. Architecture, preprocessing, fusion policy, FastAPI service, React/Streamlit UI, SQLite ledger, JWT/Fernet security.
- **Krishna Agrawal (`12515500232`)** — ML Lead: Siamese Signature, Forensics & Grad-CAM. Siamese network, `TamperPatchCNN` Grad-CAM, ONNX export, latency optimization & calibration.
- **Jai Kumar Vidhani (`12515500194`)** — Data Factory, OCR, EN/HI Amount Parsing & QA. Synthetic cheque/tamper generator, 7-field detector, OCR integration, EN/HI parsers, `pytest` & docs.

**Declaration:** Synthetic-data experiments only; NOT validation on live customer cheques.

---

## 2. PROBLEM & MOTIVATION

- Paper cheques remain essential in India (high-value corporate settlements, government disbursements, vendor payments, statutory escrow). RBI **CTS-2010** Cheque Truncation System clears scanned images rather than moving physical paper.
- **Four vulnerabilities** clearing officers face: (1) alteration / "check washing" (`₹12,500` -> `₹72,500`, payee overwrites, spliced/clone patches); (2) word-vs-figure discrepancies (legal amount words vs courtesy digits, English or Hindi); (3) signature forgery + visual fatigue across thousands of items; (4) cloud privacy/compliance risk of sending check images to third-party APIs.
- **Why plain OCR is not enough (§1.2):** Cannot reconcile EN/HI legal words vs numerals; cannot evaluate biometric stroke consistency vs enrolled reference; cannot spot image tampering (white-out splice, copy-move cloning, compression discontinuities, localized blur); black-box classifiers give opaque scores with no per-field explanation or visual evidence.

---

## 3. SOLUTION & HERO POINT

- **100% local, CPU-only, offline dual-vision forensic audit system** for Indian CTS-2010 checks; explainable **decision-support assistant** (human officer retains final legal control), never an autonomous auto-rejector.
- **Hero Point:** Every neural network, OCR engine, biometric matcher, and spectral tamper detector runs offline on CPU in **~1.7s–2.0s** (`< 5.0s` SLA); biometric references are encrypted at rest with Fernet; decisions lock inside an append-only SQLite ledger; and every risk flag is backed by pixel heatmaps and field-level reasons.
- Extracts **7 statutory CTS-2010 fields**: `date`, `payee`, `amount_words`, `amount_numbers`, `signature`, `micr_band`, `stamp`.
- **"Triad" fusion** of 3 pillars -> `0–100` risk: **LOW `0–29`**, **MEDIUM `30–64`**, **HIGH `65–100`**, with reason bullets, admin-tunable thresholds, honest `UNABLE_TO_DETERMINE` abstentions, immutable SQLite logs, and ReportLab PDF dossiers.

**Top 5 Flagship Features**
1. Triad explainable risk fusion engine (`0–100` verdict).
2. Dual visual forensics: calibrated localized ELA + `TamperPatchCNN` Grad-CAM, interactive Cross-Fade Opacity Slider / side-by-side / 7-field crop anchors in React.
3. Zero-plaintext biometric vault (`128-d` L2-normalized embeddings, `Fernet` = AES-128-CBC + HMAC-SHA256, `SHA-256` fingerprinted) + tamper-evident append-only SQLite ledger (triggers block `DELETE` and allow a single `NULL/hold -> approve/reject` transition).
4. Indian CTS-2010 + bilingual EN/HI intelligence (`Crores`/`Lakhs`/`Thousands`/`Hundreds`/`Paise`; Hindi Devanagari `करोड़`, `लाख`, `हज़ार`, `सौ`, `पैसे`, `एक–निन्यानवे`, digits `०–९`; transliterations; Indian comma format `₹1,25,000/-`; OCR normalization `O -> 0`; multi-bank templates in [`config/layouts.yaml`](file:///d:/ACTIVE_PROJECTS/Check_Forgery_Audit_Engine/ML_mini_project/config/layouts.yaml)).
5. Dual UIs (Streamlit workbench + React/TS gov-styled portal) + WebRTC camera scanner with `2.2:1` CTS-2010 guide frame, auto-crop + upscale to `1200px`.

---

## 4. OBJECTIVES (§1.3) & SCOPE

1. **Image hygiene & normalization** — validate raster, `<= 10 MB`, `600x250` -> `6000x4000`, aspect `1.5–3.2`; 4-point perspective correction, `±15°` deskew, LAB CLAHE, bilateral denoising.
2. **7-field CTS-2010 localization & offline OCR** — ONNX `models/cts_fields_detector.onnx` + `config/layouts.yaml` fallback; EasyOCR/Tesseract (`download_enabled=False`).
3. **Bilingual INR & payee reconciliation** — `Crores`/`Lakhs`/`Thousands`/`Hundreds`/`Paise` EN+HI; cross-check vs courtesy figures & optional expectations; RapidFuzz payee.
4. **Encrypted biometric signature verification** — PyTorch `SiameseSignatureNet` `128-d` L2 embeddings + SSIM + ORB vs Fernet-encrypted SQLite references.
5. **Multi-signal forensics & heatmaps** — localized ELA, edge-masked noise inconsistency, blur variance, ORB copy-move clustering, `TamperPatchCNN` Grad-CAM.
6. **Explainable fusion, dual UI & immutable audit trail** — `LOW`/`MEDIUM`/`HIGH` bands, abstention, FastAPI + Streamlit + React, SQLite append-only triggers, ReportLab PDF, `< 5.0s` CPU.

- **In scope:** Synthetic multi-bank CTS-2010 cheques; local CPU; offline OCR; explainable scoring; FastAPI/Streamlit/React; PDF; SQLite history.
- **Out of scope:** Real customer PII, live banking/NPCI integration, mobile apps, cheque-back endorsements, legal admissibility certification, external licensed datasets (`CEDAR`, `GPDS`, `BHSig260`, `IAM` — absent locally); synthetic fonts do not replicate physical paper fibers, pen pressure, or chemical washing.
- **Positioning (Table 1.1):** Parascript `CheckXpert.AI` & Tungsten `FraudOne` = commercial references; Chakraborty et al. 2024 (*JIAS*) two-stage CNN Indian cheque validation; Khan et al. 2024 (*ICDAR DAS*) transformer signature verification. This project: academic-integration prototype whose contribution is **full-stack privacy-preserving engineering integration**.

---

## 5. REQUIREMENTS

**Functional `F1`–`F12` (All Implemented & `pytest`-Verified)**

| ID | Requirement | Verified Implementation Evidence |
| :--- | :--- | :--- |
| **F1** | Preprocessing & image hygiene | `backend/preprocessing.py` (`validate_image`: 4-pt warp, `±15°` deskew, LAB CLAHE, bilateral) |
| **F2** | 7-class field detection | `backend/field_detector.py` + `models/cts_fields_detector.onnx` + `config/layouts.yaml` drift fallback |
| **F3** | Offline text & MICR extraction | `backend/field_ocr.py` (EasyOCR offline, Tesseract fallback, MICR regex, stamp `ink_ratio >= 0.015`) |
| **F4** | EN/HI amount parsing & cross-check | `backend/amount_validation.py` (`48` unit tests; `0.40` confidence guard) |
| **F5** | Optional expected payee match | `backend/payee_validation.py` (RapidFuzz `token_sort_ratio` + `WRatio`, threshold `0.85`) |
| **F6** | Encrypted reference signature check | `backend/signature_similarity.py` (`128-d` Siamese + SSIM + ORB; Fernet vault in `backend/database.py`) |
| **F7** | Tamper forensics & heatmaps | `backend/image_forensics.py` (localized ELA + copy-move ORB + Sobel noise + blur + `TamperPatchCNN` Grad-CAM) |
| **F8** | Risk fusion, reasons & triage | `backend/risk_engine.py` (`0–100`; `LOW <= 29`, `MEDIUM 30–64`, `HIGH >= 65`; forensics cap `45`) |
| **F9** | Audit UI & append-only history | `backend/api.py`, `frontend/app.py`, `frontend/react-portal` (React 19); 5-table SQLite WAL |
| **F10** | Visual & text explainability | Jet heatmaps, 7 ROI crops, cross-fade slider, plain-English reasons, ReportLab PDF |
| **F11** | Indian CTS-2010 & EN/HI support | 3 templates (`layout_cts2010_a/b/c`); Crores/Lakhs/Paise; Hindi Devanagari + transliterated |
| **F12** | Benchmark & failure evaluation | `backend/evaluator.py` + `scripts/benchmark_pipeline.py` (metrics, charts, 3 failure modes) |

- **NFRs (Table 2.2):** Zero outbound cloud calls (static scan -> `outbound_cloud_imports: []`); `< 5.0s` CPU latency (median `2.022s`, P95 `2.212s`, max `2.252s`; golden `1.643s–1.924s`); RBAC + Fernet + SHA-256 + triggers + `10 MB` cap (no independent pen-test); explainability artifacts in API/UI/PDF; zero real PII (fictional banks `APEX`, `MCBL`, `FTBK`); explicit text labels alongside color (formal WCAG audit not done).
- **Actors & Use Cases:** Clearing Officer / Auditor; Branch Supervisor / Triage Reviewer; System Administrator (admin: enrollment, `config/risk_weights.yaml` tuning, log inspection).
  - **UC-01 Run Cheque Audit:** Golden demo / synthetic / WebRTC camera / upload `<= 10 MB`; optional `account_id`, `expected_payee`, `expected_amount`; low-confidence OCR or missing ref -> `UNABLE_TO_DETERMINE` / `MISSING_CHECK`, never silent clearance.
  - **UC-02 Enroll Reference Signature (admin):** Specimen + metadata; HTTP `422` if insufficient ink; `128-d` L2 vector -> Fernet -> SHA-256 -> `SignatureRef`; raw images never needed downstream.
  - **UC-03 Triage & Finalize:** `approve` / `hold` / `reject` + notes; trigger `trg_audit_immutable_core`: `NULL -> hold -> approve/reject` once, then locked (`HTTP 409 Conflict` on repeat edit).

---

## 6. GOVERNANCE & SCHEDULE

- **RACI (Table 2.5):** Scope `R/A=Anmol`; Synthetic data & tamper factory `R=Jai/A=Anmol/C=Krishna`; 7-field & OCR `R=Jai/A=Anmol`; Siamese model `R=Krishna/A=Anmol/C=Mentor`; ELA/Clone/Grad-CAM `R=Krishna/A=Anmol/C=Jai`; Fusion/API/vault `R/A=Anmol/C=Krishna`; Dashboards `R=Anmol+Jai`; Testing & benchmarking `R=Jai+Krishna`; Final report `R=Team/A=Anmol/I=Department`.
- **Five-Week Schedule (Table 2.6):**
  - `W1 (12–18 Oct 2026)` Data & Detector -> `data_generator.py`, `preprocessing.py`, `field_detector.py`, `cts_fields_detector.onnx`
  - `W2 (19–25 Oct 2026)` Text Integrity & DB -> `field_ocr.py`, `amount_validation.py`, `payee_validation.py`, `database.py`
  - `W3 (26 Oct–1 Nov 2026)` Signature Biometrics -> `signature_similarity.py`, `train_siamese.py`, `siamese_signature.pt`
  - `W4 (2–8 Nov 2026)` Forensics & Fusion -> `image_forensics.py`, `tamper_patch_cnn.pt`, `config/risk_weights.yaml`
  - `W5 (9–15 Nov 2026)` UI, Benchmarks & Audit Report -> `frontend/app.py`, `react-portal`, `api.py`, `benchmark_pipeline.py`, `93` passing tests

---

## 7. ARCHITECTURE & WORKFLOW

- **Layers:** Client (Streamlit `frontend/app.py` + React/TS `frontend/react-portal`) -> API & Security Gate (FastAPI `backend/api.py`; Fernet, HS256 JWT RBAC, SHA-256, `10 MB` cap, localhost CORS) -> **5-Stage CPU Forensic Core (`backend/pipeline.py`)** -> Encrypted Storage & Config (YAML policies, local weights, 5-table append-only SQLite WAL + Fernet vault).
- **Cold Start:** `warmup_models()` pushes a `(550, 1200, 3)` tensor through OpenCV, ONNX Runtime, EasyOCR CRAFT+CRNN, Siamese CNN, and PatchCNN at startup.
- **Canonical Alias Modules:** `preprocess.py`, `detect.py`, `ocr.py`, `amount_check.py`, `payee_match.py`, `signature.py`, `tamper.py`, `orchestrator.py`, `fusion.py`.
- **Deployment Modes:** (1) Local Sovereign (`streamlit run app.py` or `python run_portal.py`; FastAPI `127.0.0.1:8000`; zero external calls); (2) Hosted Demo Packaging (`hf_app.py`, Gradio `SSR=False` for HF Spaces; Vite SPA via `VITE_API_BASE_URL`; synthetic payloads only).

---

## 8. DATABASE (`reports/audit_history.db`, SQLite WAL, `PRAGMA foreign_keys=ON`)

| Table | Verified Columns (`backend/database.py` & `risk_engine.py`) | Integrity Enforcement |
| :--- | :--- | :--- |
| **`Account`** | `account_id` PK, `holder_name`, `bank_code`, `created_at` | Anchor for accounts & checks |
| **`SignatureRef`** | `ref_id` PK, `account_id` FK (`ON DELETE RESTRICT`), `embedding_enc` BLOB, `embedding_sha256`, `enrolled_by`, `created_at` | Fernet-only `128-d` storage |
| **`Check`** | `check_id` PK, `account_id` FK, `layout_used`, `image_hash`, `expected_payee`, `expected_amount`, `submitted_by`, `created_at` | `trg_check_no_delete`, `trg_check_no_update` |
| **`ExtractedField`** | `field_id` PK, `check_id` FK, `field_name`, `raw_text`, `normalized_val`, `confidence`, `bbox_json` | `trg_field_no_delete`, `trg_field_no_update` |
| **`AuditResult`** | `audit_id` PK, `check_id` FK UNIQUE, `risk_score`, `risk_level`, `amount_score`, `payee_score`, `sig_score`, `tamper_score`, `reasons_json`, `missing_checks_json`, `heatmap_path`, `report_path`, `reviewer_decision`, `reviewer_notes`, `reviewed_by`, `reviewed_at`, `created_at` | `trg_audit_no_delete`, `trg_audit_immutable_core` (`NULL/hold -> approve/reject` once) |
| **`audit_history`** | Legacy summary mirror (`id`, `cheque_id`, `officer_decision`, `bank_name`, `report_path`, etc.) | React `LedgerPage.tsx` bridge |

---

## 9. SECURITY, RISK RULES, MODELS & FORENSICS

- **Security:** `Fernet` (`AES-128-CBC + HMAC-SHA256`) on float32 embeddings via `AUDIT_MASTER_KEY` or `config/.audit_master.key`; `SHA-256` on uploads & embeddings; `HS256` JWT (`480 min` expiry) via `POST /api/auth/token`.
- **Risk Fusion (`config/risk_weights.yaml`):** `low_risk_max: 29`, `medium_risk_max: 64`, `high_risk_min: 65`:
  - Amount: `MATCH 0`, `MISMATCH 65`, `UNABLE_TO_DETERMINE 30`, `MISSING_CHECK 15`
  - Payee (`threshold 0.85`): `MATCH 0`, `PARTIAL_SUSPICIOUS 20`, `MISMATCH 35`, `UNABLE_TO_DETERMINE 10`
  - Signature (`siamese >= 0.78`, `baseline >= 0.65`): `PASS 0`, `SUSPICIOUS_DIVERGENCE 35`, `UNABLE_TO_DETERMINE 15`, `NO_REFERENCE_PROVIDED 10`
  - Forensics (`max_forensics_cap: 45`): `ela_high_variance 30`, `copy_move_match_found 25`, `patch_cnn_tamper_detected 25`, `noise_variance_inconsistent 15`, `edge_blur_discontinuity 10`
  - Input hygiene: `low_resolution 15`, `excessive_skew 10`, `high_compression_artifacts 10`
- **Local Neural Models (`models/`):**
  - `cts_fields_detector.onnx` (`1,160,034 B` | `fa94be4528f29a47`): `(1,3,160,320) -> (1,28)` 7 normalized boxes, opset 17.
  - `siamese_signature.pt` (`4,709,838 B` | `1be6544513512bc9`): 3-block Conv+BN+MaxPool -> `128-d` L2 vector (`CosineEmbeddingLoss(margin=0.35)`).
  - `tamper_patch_cnn.pt` (`104,483 B` | `a8ffc9dd3c1c11f4`): `TamperPatchCNN` trained on 48 clean/tampered variants (`24` cheques × 2 variants, `BCEWithLogitsLoss`, 12 epochs) + Grad-CAM hooks.
  - `models/easyocr/` + `pytesseract` fallback (`gpu=False, download_enabled=False`).
- **5 Forensic Signals:** (1) Localized ELA (`Q=90x15`, `loc_mean/mean >= 1.35`, `loc_var/var >= 1.30`, `loc_var > 220`); (2) Half-scale ORB Copy-Move clustering (`std > 14, MAD < 10`); (3) Edge-masked `5x5` Sobel noise (`48x48` blocks); (4) Whole + tile Laplacian blur variance; (5) `TamperPatchCNN` Grad-CAM Jet overlay (`55%` check / `45%` heatmap).

---

## 10. BENCHMARKS, GOLDEN DEMO & FAILURE MODES

- **Pytest Suite:** **`93 passed, 0 failed`** across 10 modules (`65.94s` in latest live run; `44.47s` in earlier run).
- **12-Check Benchmark (`scripts/benchmark_pipeline.py`):** **`1.0` triage accuracy**, CPU median **`2.022s`**, P95 **`2.212s`**, max **`2.252s`**, `outbound_cloud_imports: []` (stage medians: pre `0.3153s`, OCR `1.4354s`, text `0.0001s`, sig `0.0109s`, forensics `0.1474s`, fusion `0.008s`).
- **Evaluation Harness (`reports/evaluation_metrics.json`):** Latency median `1.52s`, P95 `1.57s`; Signature ROC-AUC `1.0` (15 pairs, thr `0.65`); Tamper P/R/F1 = `0.889 / 0.800 / 0.842` (`TP=8, TN=4, FP=1, FN=2`).
- **Golden Demo Kit (`ACC_DEMO_101`):**
  1. `01_genuine_autoclear.png`: **LOW (`0/100`)** in `1.733s`
  2. `02_amount_mismatch.png`: **HIGH (`65/100`)** in `1.652s`
  3. `03_payee_tamper_ela.png`: **HIGH (`65/100`)** in `1.924s`
  4. `04_borderline_sig_review.png`: **MEDIUM (`35/100`)** in `1.643s`
- **3 Documented Failure Cases (`backend/evaluator.py`):**
  1. `FAIL_001_CONNECTED_CURSIVE`: Cursive misread (`conf 0.28`) -> guarded by `< 0.40` `UNABLE_TO_DETERMINE (+30)`.
  2. `FAIL_002_HEAVY_SCANNER_SHADOW`: Harsh shadow inflates ELA (`0.42`) -> review indicator + CLAHE + `max_forensics_cap: 45`.
  3. `FAIL_003_LIGHT_PENCIL_INK`: `< 40` ink pixels -> `UNABLE_TO_DETERMINE (Insufficient Ink)` abstention.

---

## 11. QUICK COMMANDS

- `python scripts/bootstrap_demo.py` — generate synthetic samples, init DB, enroll demo accounts
- `python -m pytest -q` — run all 93 automated tests
- `python scripts/create_golden_demo.py` — verify all 4 Golden Demo scenarios
- `python scripts/benchmark_pipeline.py` — measure CPU latency, accuracy & offline locality
- `streamlit run app.py` — launch Streamlit Operations & Triage Workbench
- `python run_portal.py` (or `python hf_app.py`) — launch FastAPI + React Portal
