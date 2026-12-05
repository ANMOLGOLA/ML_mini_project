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

# Check Forgery Audit Engine (CTS-2010)

> **100% Offline, CPU-Only Autonomous Multi-Bank Cheque Forgery & Payee Discrepancy Audit Engine**  
> Explainable AI decision-support co-pilot for Indian CTS-2010 bank clearing—combining bilingual EN/HI amount verification, Positive Pay matching, Siamese CNN signature verification, calibrated ELA + Grad-CAM tamper heatmaps, and an append-only SQLite audit ledger.

---

## Core Trust & Safety Principles

| Principle | Guarantee |
|---|---|
| **Human-in-the-Loop** | Strictly decision-support (`LOW` / `MEDIUM` / `HIGH`). Never auto-debits or clears funds; an authenticated officer stamps final `approve` / `hold` / `reject`. |
| **Honest Abstention** | Missing vault references, faint signatures (`< 40` ink pixels), or low OCR confidence explicitly return **`UNABLE_TO_DETERMINE`** rather than guessing. |
| **100% Offline & Zero Cloud PII** | Runs locally on standard CPU hardware (`0` outbound API calls). Stored customer signature embeddings use **Fernet AES encryption at rest**. |
| **Immutable Audit Trail** | 5-table SQLite WAL ledger (`Account`, `SignatureRef`, `Check`, `ExtractedField`, `AuditResult`) with SHA-256 tamper hashes and finality triggers after officer review. |
| **Academic Scope Notice** | Benchmarked strictly on calibrated **synthetic CTS-2010 cheques and synthetic signatures** (no real customer bank PII). |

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
├── packages.txt                  # System packages (Tesseract OCR / OpenCV deps)
├── .env.example                  # Local key & database path configuration template
│
├── config/                       # Declarative banking templates & scoring policy
│   ├── layouts.yaml              # Multi-bank CTS-2010 A/B/C normalized field zones
│   └── risk_weights.yaml         # Explainable triad weights & LOW/MEDIUM/HIGH bounds
│
├── backend/                      # FastAPI gateway, security, persistence & AI core
│   ├── api.py                    # 14 REST endpoints + RBAC auth + compiled React static mount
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
| `GET /api/log` & `GET /api/ledger` | `auditor`, `admin` / Public | Paginated audit trail & officer review queue |
| `POST /api/ledger/{record_id}/decision` | Public Demo | Stamps officer decision on React Ledger view |
| `GET/PUT /api/thresholds` | `auditor`, `admin` | Inspects or updates LOW/MEDIUM risk thresholds |
| `GET /api/heatmaps/{file}` & `GET /api/download-report/{file}` | Public | Serves generated forensic JPEG heatmaps & ReportLab PDF certificates |

---

## Quickstart & Local Setup

### 1. Install Dependencies
```bash
git clone https://github.com/Krishna10072005/ML_mini_project.git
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
- **FastAPI + Enterprise React Clearing Portal (Primary):**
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
- **Archived Architecture & Defense Notes:** [`docs/archive/`](docs/archive/)

---

## Team Arch (ID `117`) — GLA University, Mathura

| Member | Roll No. | Primary Ownership |
|---|---|---|
| **Anmol Gola** | `12515500066` | Team Lead — Preprocessing, `0–100` Risk Fusion, FastAPI, Fernet/JWT Security, 5-Table SQLite Ledger & Dual UI |
| **Krishna Agrawal** | `12515500232` | ML Lead — Siamese CNN Signature Biometrics, Calibrated ELA + Patch-CNN Grad-CAM Forensics, Warmup & Golden Demo |
| **Jai Kumar Vidhani** | `12515500194` | Data & Extraction — Synthetic Data & 6 Attacks, 7-Field ONNX + OCR, EN/HI Amount & Payee Validation, QA Suite |
