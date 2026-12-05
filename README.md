---
title: National Cheque Audit API
emoji: 🏦
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 5.23.3
python_version: 3.11
app_file: hf_app.py
pinned: false
---

<div align="center">

# Check Forgery Audit Engine (`CTS-2010`)

### 100% Offline, Explainable AI Co-Pilot for Multi-Bank Indian Cheque Forensics & Discrepancy Triage

[![Live Portal](https://img.shields.io/badge/Live_Dashboard-Vercel-000000?logo=vercel&logoColor=white)](https://react-portal-kappa.vercel.app/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-2.0.0-009688?logo=fastapi&logoColor=white)](backend/api.py)
[![React 19 + TS](https://img.shields.io/badge/React_19-TypeScript-61DAFB?logo=react&logoColor=black)](frontend/react-portal)
[![PyTorch CPU](https://img.shields.io/badge/Inference-100%25_Offline_CPU-EE4C2C?logo=pytorch&logoColor=white)](backend/signature_similarity.py)
[![Tests](https://img.shields.io/badge/Tests-95%20Passed-2EA44F)](tests/)

**Live Deployed Frontend & Audit Dashboard:** https://react-portal-kappa.vercel.app/

*Catch altered amounts, washed payee names, pasted digits, forged signatures, and non-cheque uploads in under 2 seconds on standard branch-desk CPU hardware—with visual proof, bilingual English & Hindi parsing, encrypted customer biometrics, and zero cloud data leakage.*

</div>

---

## Why We Built This

Under India's **Cheque Truncation System (`CTS-2010`)**, physical cheques no longer travel across cities—scanned images travel instead. Yet once a cheque image lands at a clearing desk, verification still depends heavily on **manual human visual inspection** across hundreds of leaves per day.

- **Subtle Alterations Slip Through:** Adding an extra zero (`12,500` to `1,25,000`), altering leading digits (`12,500` to `72,500`), chemically "washing" a payee name, or splicing pixels often looks clean at a quick glance.
- **No Explainable Proof at the Desk:** When an officer suspects tampering, manual review offers no instant heatmap highlighting *where* pixels were edited or *how closely* a signature matches bank records.
- **Cloud AI Violates Banking Privacy:** Sending real customer cheques, MICR numbers, payee names, and bank signatures to third-party cloud LLM or Vision APIs exposes sensitive PII outside the bank perimeter.
- **Accountability Gaps:** Without tamper-evident logging, audit approvals and rejections risk silent modification during post-clearance disputes.

The **Check Forgery Audit Engine** acts as a fast, local **"second set of eyes"** for clearing officers—triaging genuine cheques cleanly while arming human reviewers with **exact pixel heatmaps, bilingual discrepancy checks, biometric similarity scores, and downloadable forensic PDF certificates** before any money moves.

---

## Flagship Capabilities

| Pillar | What It Does | Why It Matters |
|---|---|---|
| **1. CTS-2010 Guard & Geometric Polish** | Validates size/aspect, rejects non-cheque uploads (`+60` risk gate), applies 4-point warp, `±15°` deskew, LAB-CLAHE & denoising | Stops blank/unrelated documents early and stabilizes skewed smartphone or branch scans |
| **2. 7-Zone Detection & Offline OCR** | Extracts `payee`, `date`, `amount_words`, `amount_numbers`, `signature`, `micr_code`, `ifsc_code` using local ONNX + `layouts.yaml` A/B/C + EasyOCR/Tesseract | Works across multi-bank Indian CTS-2010 templates with **zero internet access** |
| **3. Bilingual EN/HI Currency & Positive Pay** | Parses both **English & Hindi/Devanagari** amount words against numeric digits and verifies Positive Pay payee expectations via RapidFuzz | Catches altered digits immediately—even across English, Hindi, or mixed bilingual cheques |
| **4. Siamese Signature Biometrics** | Compares cheque signature against encrypted customer vault embeddings via a local PyTorch Siamese CNN fused with SSIM/ORB features | Flags signature drift while **honestly abstaining (`UNABLE_TO_DETERMINE`)** on faint ink (`<40` px) or missing references |
| **5. Pixel Tamper Forensics & Heatmaps** | Combines calibrated Error Level Analysis (**ELA**), **Patch-CNN Grad-CAM**, ORB copy-move matching, Sobel noise, and blur erasure | Generates a clear visual JPEG heatmap pinpointing washed payees, pasted patches, and smudged ink |
| **6. Explainable `0–100` Risk Engine** | Fuses all forensic triad signals via policy weights (`config/risk_weights.yaml`) into **LOW / MEDIUM / HIGH** triage + human-readable reasons | Strictly **decision-support**—human officers hold final `approve`, `hold`, or `reject` authority |
| **7. Encrypted Vault & Append-Only Ledger** | Protects biometric embeddings with **Fernet AES encryption**, APIs with **JWT RBAC** (`auditor`/`admin`), and decisions in a 5-table **SQLite WAL** DB with finality triggers | Prevents raw signature theft and blocks silent updates or deletions once finalized |
| **8. Dual Clearing Portals, CBS & PWA** | Serves an installable **React 19 + TS** PWA terminal (with Core Banking account/KYC lookup & live biometric enrollment) alongside **Streamlit** & **ReportLab** PDF export | Ready both for live branch-queue workflows and interactive single-leaf forensic demos |

---

## Live 4-Scenario Golden Demo (`data_synthetic/demo_samples/` & `testing data/`)

Reproducible showcase scenarios generated via `scripts/create_golden_demo.py` (and mirrored as an upload test pack in [`testing data/`](testing%20data/TEST_DATA_GUIDE.md)):

| Scenario File | Forgery / Condition Exercised | Engine Outcome |
|---|---|---|
| `01_genuine_autoclear.png` | Clean `CTS-2010` cheque (`Aarav Sharma`, `₹12,500` in words & digits, valid signature) | **`LOW` (`0 / 100`)** in `~1.64s` — Auto-clear candidate |
| `02_amount_mismatch.png` | Legal words *"Twelve Thousand Five Hundred Only"* vs altered digits `₹72,500/-` | **`HIGH` (`65 / 100`)** — Bilingual word/digit mismatch flagged |
| `03_payee_tamper_ela.png` | Scanned JPEG base with altered payee (`Kishore Fraudulent Corp` vs `Aarav Sharma`) | **`HIGH` (`65 / 100`)** — Payee mismatch + glowing ELA/Grad-CAM heatmap |
| `04_borderline_sig_review.png` | Clean amount/payee with synthetically altered/faint signature crop | **`MEDIUM` (`35 / 100`)** — Escalated for human officer review |

---

## Core Trust, Governance & Safety Commitments

1. **Human-in-the-Loop Only:** The engine *never* debits accounts or clears funds autonomously; it strictly assists qualified clearing officers.
2. **Honest Abstention Over False Certainty:** Low OCR confidence, clipped regions, missing bank references, or ultra-faint ink trigger explicit **`UNABLE_TO_DETERMINE`** flags routed to manual review.
3. **Sovereign Local Execution:** Runs end-to-end on local CPUs (`0` external cloud API calls), keeping customer cheques inside the branch perimeter.
4. **Academic Synthetic Scope Disclosure:** Developed and benchmarked strictly on calibrated **synthetic CTS-2010 cheques and synthetic signatures** (no real banking customer PII).

---

## System Architecture

```text
+------------------------------------------------------------------------------+
|                            CLIENT & PORTAL LAYER                             |
|   React 19 + TS Terminal (dist/ @ /)  |  Streamlit Workbench (app.py)        |
+------------------------------------+-----------------------------------------+
                                     | REST JSON + JWT RBAC (auditor / admin)
+------------------------------------v-----------------------------------------+
|                        FASTAPI AUDIT GATEWAY (backend/api.py)                |
|  Hygiene, CTS-2010 Non-Cheque Gate (<=10MB, Min 600x250) & Policy Thresholds  |
+------------------------------------+-----------------------------------------+
                                     | Shared Orchestrator (backend/pipeline.py)
+------------------------------------v-----------------------------------------+
|                        5-STAGE OFFLINE AI PIPELINE (CPU)                     |
|  1. Geometric Polish  : 4-pt perspective warp, +/-15 deg deskew, CLAHE, blur |
|  2. 7-Field Extract   : ONNX CTS-2010 detector + layouts.yaml + EasyOCR/Tess |
|  3. Triad Branch A    : EN/HI words-vs-digits amount + RapidFuzz Positive Pay|
|  4. Triad Branch B    : PyTorch Siamese CNN + SSIM/ORB biometric matching    |
|  5. Triad Branch C    : Localized ELA + Patch-CNN Grad-CAM + Copy-Move/Blur  |
+------------------------------------+-----------------------------------------+
                                     | Config Policy (config/risk_weights.yaml)
+------------------------------------v-----------------------------------------+
|                    RISK FUSION, REPORT & ENCRYPTED PERSISTENCE               |
|  0-100 Score & Reasons | ReportLab PDF + JPEG Heatmaps | 5-Table SQLite WAL  |
+------------------------------------------------------------------------------+
```

---

## Strict Project Structure

```text
ML_mini_project/
├── app.py                        # Root launcher delegating to frontend/app.py (Streamlit)
├── run_portal.py                 # Primary FastAPI + React Portal launcher (http://localhost:8000)
├── hf_app.py                     # Hugging Face Spaces Gradio + FastAPI /api/* bridge
├── pyproject.toml                # Python package metadata & pytest configuration
├── requirements.txt              # Verified Python dependencies
├── packages.txt                  # System packages (Tesseract OCR / OpenCV / DejaVu fonts)
├── .env.example                  # Local key & database path configuration template
│
├── config/                       # Declarative banking templates & scoring policy
│   ├── layouts.yaml              # Multi-bank CTS-2010 A/B/C normalized field zones
│   └── risk_weights.yaml         # Explainable triad weights & LOW/MEDIUM/HIGH bounds
│
├── backend/                      # FastAPI gateway, security, persistence & AI core
│   ├── api.py                    # 15 /api/* REST routes + RBAC auth + compiled React PWA mount
│   ├── pipeline.py               # Unified 5-stage audit orchestrator & <2s model warmup
│   ├── preprocessing.py          # File validation, perspective deskew, LAB CLAHE & denoising
│   ├── field_detector.py         # Local ONNX 7-field detector with layouts.yaml fallback
│   ├── field_ocr.py              # Region cropping + offline EasyOCR / Tesseract fallback
│   ├── amount_validation.py      # Bilingual English & Hindi/Devanagari currency parser
│   ├── payee_validation.py       # RapidFuzz Positive Pay payee verification
│   ├── signature_similarity.py   # PyTorch Siamese CNN + SSIM/ORB biometric verifier
│   ├── image_forensics.py        # Calibrated ELA + Patch-CNN Grad-CAM + ORB copy-move + blur
│   ├── risk_engine.py            # Config-driven 0-100 scoring, abstention guards & triage
│   ├── report_generator.py       # ReportLab PDF forensic certificate generator
│   ├── database.py               # 5-table normalized SQLite WAL schema & finality triggers
│   ├── security.py               # Fernet encryption at rest, SHA-256 digests & JWT RBAC
│   ├── data_generator.py         # Synthetic CTS-2010 cheque & 6-attack generator
│   ├── evaluator.py              # Automated evaluation split & failure-case benchmark runner
│   ├── train_siamese.py          # SiameseSignatureNet & Patch-CNN training pipeline
│   └── {preprocess,detect,ocr,amount_check,payee_match,signature,tamper,fusion,orchestrator}.py
│                                 # Canonical short-name module aliases
│
├── frontend/                     # Dual User Portals
│   ├── app.py                    # Interactive Streamlit visual workbench
│   └── react-portal/             # React 19 + TypeScript + Tailwind + Vite portal (+ dist/)
│
├── models/                       # Local CPU model weights (ONNX / PyTorch / EasyOCR)
├── data_synthetic/               # Synthetic CTS-2010 dataset + demo_samples/ Golden Demo kit
├── testing data/                 # Standalone PNG test pack + upload guide for portal demos
├── scripts/                      # train_models.py, bootstrap_demo.py, create_golden_demo.py, benchmark_pipeline.py
├── tests/                        # 10 unit & end-to-end integration suites (95 tests)
├── reports/                      # Evaluation benchmark metrics, PNG plots & runtime audit DB/heatmaps
├── docs/                         # Mini Project Report PDF, Viva Handbook PDF, Knowledge Base & archive/
└── notebooks/                    # Reserved experimental evaluation notebooks
```

---

## Core API Endpoints (`backend/api.py`)

| Method & Endpoint | Role / Auth | Purpose |
|---|---|---|
| `GET /` | Public | Serves compiled React Clearing Terminal (`frontend/react-portal/dist`) |
| `POST /api/auth/token` | Public | Issues local JWT access token (`auditor` / `admin`) |
| `GET /api/samples` & `GET /api/sample-image/{id}/{variant}` | Public | Lists synthetic CTS-2010 samples & serves sample images |
| `POST /api/audit` | Authenticated / Form | Executes full 5-stage audit -> `check_id`, risk breakdown, heatmap URL & PDF link |
| `GET /api/checks/{check_id}` | `auditor`, `admin` | Retrieves stored `Check`, 7 `ExtractedField` rows & `AuditResult` |
| `POST /api/checks/{check_id}/review` | `auditor`, `admin` | Stamps immutable officer decision (`approve` / `hold` / `reject`) |
| `POST /api/signatures/enroll` & `GET /api/accounts` | `admin` / `auditor` | Enrolls Fernet-encrypted biometric reference / lists enrolled accounts |
| `GET /api/accounts/{account_id}` | Public Demo / CBS | Core Banking System (CBS) account & KYC profile lookup |
| `GET /api/log` & `GET /api/ledger` | `auditor`, `admin` / Public | Paginated audit trail & officer review queue |
| `POST /api/ledger/{record_id}/decision` | Public Demo | Stamps officer decision on React Ledger view |
| `GET/PUT /api/thresholds` | `auditor`, `admin` | Inspects or updates LOW/MEDIUM risk thresholds |
| `GET /api/heatmaps/{file}` & `GET /api/download-report/{file}` | Public | Serves generated forensic JPEG heatmaps & ReportLab PDF certificates |

---

## Quickstart & Local Setup

### 1. Install Dependencies
```bash
git clone https://github.com/ANMOLGOLA/ML_mini_project.git
cd ML_mini_project
pip install -r requirements.txt
cp .env.example .env   # Optional: leave blank to auto-generate local keys in config/
```

### 2. Initialize Models, Demo Vault & Golden Kit *(First Run)*
```bash
python scripts/train_models.py        # Generates/updates ONNX + Siamese + Patch-CNN weights
python scripts/bootstrap_demo.py      # Initializes 5-table SQLite DB & enrolls demo accounts
python scripts/create_golden_demo.py  # Generates & verifies the 4 Golden Demo showcase cheques
```

### 3. Launch User Portals
- **Live Deployed Frontend / Clearing Dashboard (Vercel):** https://react-portal-kappa.vercel.app/
- **FastAPI + Enterprise React Clearing Portal (Local Primary):**
  ```bash
  python run_portal.py
  # Portal UI: http://localhost:8000 | Swagger Docs: http://localhost:8000/docs
  ```
- **Streamlit Visual Forensic Workbench:**
  ```bash
  streamlit run app.py
  # Opens interactive single-cheque upload & heatmap explorer on http://localhost:8501
  ```

### 4. Run Verification & Benchmarks
```bash
python -m pytest -q                   # Full 95-test automated unit & integration suite
python scripts/benchmark_pipeline.py  # Evaluates speed & risk calibration, updates reports/
```

---

## Verified MVP Status & Benchmarks

All measurements below were verified directly on local CPU execution without GPU acceleration:

| Metric / Deliverable | Verified Outcome | Source |
|---|---|---|
| **Automated Test Suite** | **`95 passed / 0 failed`** (`pytest -q`) | `tests/` (10 test modules) |
| **Tamper Forensics (`15` test samples)** | Precision **`0.889`**, Recall **`0.800`**, F1 **`0.842`** | `reports/evaluation_metrics.json` |
| **Signature Biometrics (`15` pairs)** | ROC-AUC **`1.000`** at threshold **`0.65`** | `reports/evaluation_metrics.json` |
| **Evaluation Latency (CPU)** | Median **`1.52s`**, P95 **`1.57s`** (`target < 5.0s`) | `reports/evaluation_metrics.json` |
| **Golden Demo Kit (`4` cheques)** | Clean `0/100` (`1.64s`), Mismatch `65/100`, Payee ELA `65/100`, Borderline Sig `35/100` | `scripts/create_golden_demo.py` |
| **External Network Calls** | **`0`** outbound cloud API requests | Offline CPU pipeline |

---

## Documentation (`docs/`)

- **Official Mini Project Report (45 Pages):** [`docs/GLA_MINI_PROJECT_REPORT.pdf`](docs/GLA_MINI_PROJECT_REPORT.pdf)
- **Presentation & Surface-Level Viva Handbook (11 Pages):** [`docs/PRESENTATION_AND_VIVA_HANDBOOK.pdf`](docs/PRESENTATION_AND_VIVA_HANDBOOK.pdf)
- **Verified Technical Knowledge Base:** [`docs/PROJECT_KNOWLEDGE_BASE.md`](docs/PROJECT_KNOWLEDGE_BASE.md)
- **Portal Demo Upload Guide:** [`testing data/TEST_DATA_GUIDE.md`](testing%20data/TEST_DATA_GUIDE.md)
- **Archived Architecture & Defense Notes:** [`docs/archive/`](docs/archive/)

---

## Team Arch (ID `117`) — GLA University, Mathura

| Member | Roll No. | Primary Ownership |
|---|---|---|
| **Anmol Gola** | `12515500066` | Team Lead — Preprocessing, `0–100` Risk Fusion, FastAPI, Fernet/JWT Security, 5-Table SQLite Ledger & Dual UI |
| **Krishna Agrawal** | `12515500232` | ML Lead — Siamese CNN Signature Biometrics, Calibrated ELA + Patch-CNN Grad-CAM Forensics, Warmup & Golden Demo |
| **Jai Kumar Vidhani** | `12515500194` | Data & Extraction — Synthetic Data & 6 Attacks, 7-Field ONNX + OCR, EN/HI Amount & Payee Validation, QA Suite |
