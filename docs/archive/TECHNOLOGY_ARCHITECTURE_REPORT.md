# Technology & Engineering Architecture Report
## Autonomous Multi-Bank Cheque Forgery & Payee Discrepancy Audit Engine

---

## 1. High-Level System Overview

This project is an end-to-end **Explainable AI Decision-Support Platform** built for the Reserve Bank of India (RBI) **Cheque Truncation System (CTS-2010)** clearing workflow. It combines **Computer Vision (OpenCV)**, **Optical Character Recognition (EasyOCR)**, **Natural Language Currency Parsing**, **Deep Metric Learning (PyTorch Siamese CNN)**, **Digital Image Forensics**, **Rule-Based Explainable Risk Scoring**, **SQLite Persistence**, **Automated PDF Generation (ReportLab)**, a **FastAPI REST Backend**, and a **React + TypeScript + Tailwind CSS Web Portal**, deployed across **Vercel (Frontend)** and **Hugging Face Spaces (Backend)**.

### Core Architectural Flow

```text
User Browser (Upload / Live Camera / Synthetic Cheque)
       │
       ▼  HTTPS (REST + Multipart FormData)
[ Frontend: React 19 + TypeScript + Vite + Tailwind CSS ]  (Hosted on Vercel)
       │
       ▼  POST /api/audit
[ Backend: FastAPI + Uvicorn on Gradio 5 SDK (SSR=False) ] (Hosted on Hugging Face Spaces)
       │
       ├── Stage 1: Image Hygiene & Preprocessing (OpenCV)
       ├── Stage 2: Layout-Aware ROI Cropping & OCR (PyYAML + EasyOCR)
       ├── Stage 3A: Indian Currency Semantic Validation (Regex + Hierarchical Parser)
       ├── Stage 3B: Hybrid Signature Verification (SSIM + ORB + PyTorch Siamese CNN)
       ├── Stage 3C: Digital Image Forensics (ELA + Copy-Move + Noise + Jet Heatmap)
       ├── Stage 4: Config-Driven Explainable Risk Engine (0–100 Scale)
       └── Stage 5: Metadata Ledger (SQLite) + Compliance PDF (ReportLab)
```

---

## 2. Complete Technology Stack Matrix

| Layer | Technologies & Libraries | Role in the Project |
| :--- | :--- | :--- |
| **Frontend UI** | React 19, TypeScript 7, Vite 8, Tailwind CSS 3, Lucide React | Multi-page Indian CTS-2010 web portal, interactive cheque/heatmap viewer, live camera scanner (`MediaDevices getUserMedia`), clearing ledger UI. |
| **Code Quality & Build** | Oxlint, TypeScript (`tsc -b`), PostCSS, Autoprefixer | Zero-warning linting, strict static typing, optimized production bundle (`dist/`). |
| **Backend Web Server** | FastAPI, Uvicorn, Starlette, `python-multipart` | Async REST API endpoints, CORS middleware, `lru_cache` manifest caching, file upload handling, and static PDF/SPA serving. |
| **Computer Vision** | OpenCV (`opencv-python-headless`), NumPy, Pillow (PIL) | Image validation, contour deskewing, bilateral denoising, LAB-space CLAHE, ELA subtraction, ORB keypoint detection, Sobel edge masking, Jet heatmap blending. |
| **OCR Engine** | EasyOCR (CRAFT text detector + CRNN recognizer) | Extracts text and per-region confidence scores from upscaled ROI crops (`gpu=False` for universal CPU execution). |
| **Deep Learning** | PyTorch (`torch`, `torchvision`) | Custom 3-block **Siamese Convolutional Neural Network** generating 128-D L2-normalized signature embeddings. |
| **Forensics & Math** | SciPy, Scikit-learn, Matplotlib, Seaborn | Structural Similarity Index (SSIM), Hamming-distance keypoint matching, ROC-AUC, confusion matrices, benchmark plots. |
| **Persistence & Reporting** | SQLite3 (`reports/audit_history.db`), ReportLab, PyYAML | Metadata-only audit ledger, declarative layout & weight configs, institutional PDF report generation. |
| **Testing & QA** | Pytest (81 automated tests across 8 suites) | End-to-end verification of every algorithm, config schema, zero-leakage splits, and edge cases. |
| **Cloud Deployment** | Vercel (Frontend CDN), Hugging Face Spaces (Gradio 5 + ZeroGPU), GitHub | Split-cloud zero-cost deployment with `VITE_API_BASE_URL` env wiring and Linux apt OpenCV dependencies (`packages.txt`). |

---

## 3. Deep Dive: How Each Core Technology Works Internally

### Stage 1: Input Hygiene & Image Preprocessing (`backend/preprocessing.py`)
Before running ML models, raw cheque scans are sanitized using classical computer vision:
1. **Dimension & Aspect Ratio Guard:** Rejects corrupted/non-cheque images smaller than `600 × 250` px or outside aspect ratio `[1.5, 3.2]` (returns HTTP `422 REJECTED_INPUT`).
2. **Rotational Deskewing:** Converts to grayscale, extracts inverted binary contours, computes the minimum-area bounding rectangle (`cv2.minAreaRect`), estimates tilt angle, and applies an affine rotation (`cv2.warpAffine`) back to `0°`.
3. **Edge-Preserving Denoising:** Applies a **Bilateral Filter** (`d=5, sigmaColor=35, sigmaSpace=35`) that removes scanner paper grain while preserving sharp handwritten ink edges.
4. **Local Illumination Equalization (CLAHE):** Converts BGR → CIE LAB color space and applies **Contrast Limited Adaptive Histogram Equalization** (`8×8` tile grid) strictly to the Luminance (`L`) channel, normalizing scanner shadows without distorting security watermarks.

---

### Stage 2: Declarative Layout-Aware OCR (`backend/field_ocr.py` + `config/layouts.yaml`)
Running whole-image OCR on cheques fails because printed bank text, watermarks, and MICR codes pollute handwritten entries.
- **Resolution-Independent Templates:** `config/layouts.yaml` defines normalized coordinates `(x, y, w, h) ∈ [0.0, 1.0]` for multiple bank templates (`layout_cts2010_a` and `layout_cts2010_b`).
- **Targeted ROI Extraction:** Crops `payee`, `amount_words`, `amount_numbers`, `date`, and `signature` dynamically for any scan resolution.
- **EasyOCR Pipeline (Lazy Singleton):**
  - Uses **CRAFT** (Character Region Awareness for Text Detection) + a **ResNet/BiLSTM/CTC** recognition model.
  - Loaded lazily once into memory (`_EASYOCR_READER`) to minimize startup time.
  - Crops are upscaled before OCR to maximize accuracy on thin pen strokes, returning both extracted text and mean confidence scores.

---

### Stage 3A: Indian Currency Semantic Validation (`backend/amount_validation.py`)
Detects "extra-zero injection" and figure-vs-words tampering (e.g., `50,000` altered to `5,00,000` while legal words still read *"Fifty Thousand Only"*).
1. **Numeric Normalization:** Strips Indian currency symbols (`₹`, `Rs.`, `INR`, `/-`), commas, and repairs common OCR confusions (e.g., `O` → `0`, `l/I` → `1` in numeric clusters).
2. **Hierarchical Indian Numbering Parser:** Tokenizes English legal words following Indian place-value grouping:
   $$\text{Crores }(10^7) \;\rightarrow\; \text{Lakhs / Lacs }(10^5) \;\rightarrow\; \text{Thousands }(10^3) \;\rightarrow\; \text{Hundreds }(10^2) \;\rightarrow\; \text{Paise }(10^{-2})$$
3. **Strict Tri-State Output with Abstention:**
   - If OCR confidence `< 0.40` or either side fails parsing → **`UNABLE_TO_DETERMINE`** (never silently passes).
   - If `|numeric - words| <= 0.01` → **`MATCH`** (`+0` risk pts).
   - Otherwise → **`MISMATCH`** (`+45` risk pts).

---

### Stage 3B: Hybrid Signature Verification (`backend/signature_similarity.py`)
Combines interpretable classical computer vision with a PyTorch deep metric learning network:
1. **Ink Isolation & Canvas Normalization:** Thresholds dark ink pixels, verifies ink density (`< 40` pixels triggers `UNABLE_TO_DETERMINE` for faint/starved ink), trims empty margins, and centers strokes onto a canonical `128 × 256` grayscale canvas.
2. **Classical Interpretable Baseline:**
   - **SSIM (Structural Similarity Index):** Measures luminance, contrast, and structural correlation over `11×11` Gaussian windows, rescaled from `[-1, 1]` to `[0, 1]`.
   - **ORB Keypoints + Brute-Force Hamming Matcher:** Extracts up to `250` oriented FAST/BRIEF keypoints (`cv2.ORB_create(nfeatures=250)`), cross-checks Hamming distances (`< 55`), and computes keypoint match ratio.
   - Combined baseline formula: `0.7 × SSIM + 0.3 × ORB` (threshold `0.65`).
3. **Deep Metric Learning (`SiameseSignatureNet` in PyTorch):**
   - **Architecture:** 3 convolutional blocks (`Conv2d(1→32) → BN → ReLU → MaxPool`, `Conv2d(32→64) → BN → ReLU → MaxPool`, `Conv2d(64→128) → BN → ReLU → MaxPool`) → `AdaptiveAvgPool2d((4, 8))` → `Linear(4096→256) → ReLU → Dropout(0.2) → Linear(256→128)`.
   - **L2-Normalized Embedding Space:** Outputs a unit-norm 128-dimensional vector (`F.normalize(emb, p=2, dim=1)`), where cosine similarity directly quantifies stroke topology alignment (threshold `0.75`).

---

### Stage 3C: Multi-Spectral Digital Image Forensics (`backend/image_forensics.py`)
Detects pixel-level manipulation even when OCR text looks valid:
1. **Error Level Analysis (ELA):** Re-encodes the cheque image in memory at JPEG quality `Q=90` and computes absolute pixel differences against the original. Spliced patches or pasted whiteout boxes exhibit distinct re-compression error variance (`+20` risk pts if anomalous).
2. **Shift-Vector Coherent Copy-Move Detection:** Computes ORB descriptors across the cheque and matches non-adjacent regions. To prevent false alarms from repeated printed letters, matches are grouped by quantized spatial displacement vectors $(\Delta x, \Delta y)$ — flagged only when `>= 5` keypoint pairs share a coherent translation vector (`+25` risk pts).
3. **Edge-Masked Background Noise Inconsistency:** Applies Sobel gradient masking to exclude text ink strokes and measures high-frequency sensor noise variance strictly across uniform paper regions (`+15` risk pts).
4. **Edge/Blur Discontinuity:** Uses Laplacian variance around text ROIs to flag chemical erasure smudges or sharp pasted borders (`+10` risk pts).
5. **Explainable Anomaly Heatmap:** Synthesizes forensic error maps into an alpha-blended OpenCV **Jet Colormap** overlay (Blue = clean, Yellow/Green = mild sensor variance, Red = localized anomaly hotspot), returned as Base64 JPEG to the frontend visualizer.

---

### Stage 4: Config-Driven Explainable Risk Engine (`backend/risk_engine.py` + `config/risk_weights.yaml`)
Replaces black-box fraud verdicts with auditable point accumulation capped at `100`:
- **Amount Validation:** `MATCH = 0`, `MISMATCH = +45`, `UNABLE_TO_DETERMINE = +15`, `MISSING_CHECK = +10`
- **Signature Verification:** `PASS = 0`, `SUSPICIOUS_DIVERGENCE = +35`, `UNABLE_TO_DETERMINE = +15`, `NO_REFERENCE = +10`
- **Image Forensics (capped at `45`):** ELA (`+20`), Copy-Move (`+25`), Noise (`+15`), Blur/Edge (`+10`)
- **Input Hygiene:** Low resolution (`+15`), excessive skew (`+10`), compression artifacts (`+10`)
- **Decision-Support Bands:**
  - `0–29` → **LOW RISK** (Routine processing candidate)
  - `30–64` → **MEDIUM RISK** (Secondary officer verification advised)
  - `65–100` → **HIGH RISK** (Immediate senior supervisor escalation)

---

### Stage 5: Persistence, Compliance Reporting & Synthetic Data Ethics
- **SQLite Audit Ledger (`reports/audit_history.db`):** Stores metadata-only records (timestamp, cheque ID, layout, extracted fields, scores, reasons) — zero raw PII or full customer images.
- **Institutional PDF Reports (`backend/report_generator.py`):** Uses **ReportLab** `SimpleDocTemplate` + styled tables to compile downloadable compliance certificates including the mandatory decision-support disclaimer.
- **Synthetic Data Generator (`backend/data_generator.py`):** Programmatically renders CTS-2010 cheques (fictional banks, watermarks, guilloche borders, MICR bands) and applies 5 controlled tamper attacks (payee whiteout, amount digit injection, copy-move patch, blur erasure, scanner noise) with **zero-leakage splitting** (all variants of a `cheque_id` stay locked in the same `train/val/test` split).

---

## 4. Frontend & Web API Architecture

### FastAPI REST Layer (`backend/api.py`)
- **Endpoints:**
  - `GET /api/samples` — Cached via `@lru_cache` keyed by `dataset_manifest.json` `mtime`.
  - `GET /api/sample-image/{cheque_id}/{variant}` — Encodes sample cheque to Base64 JPEG.
  - `POST /api/audit` — Orchestrates all 5 pipeline stages on either multipart uploaded files (file drop / live webcam capture) or synthetic samples; returns JSON + Base64 visual assets (`original_cheque`, `heatmap_overlay`, individual ROI crops) + PDF URL.
  - `GET /api/ledger` — Fetches historical records from SQLite.
  - `GET /api/download-report/{filename}` — Validates `Path(filename).name` + `.pdf` extension against path traversal and streams the PDF.

### React + TypeScript Frontend (`frontend/react-portal/`)
- **Browser Camera Capture (`CameraScannerModal.tsx`):** Uses the WebRTC `navigator.mediaDevices.getUserMedia` API with guide overlay, camera switching, and HTML5 `<canvas>` JPEG capture into a standard `File` object uploaded to `POST /api/audit`.
- **Environment-Driven API Routing (`src/config.ts`):** Reads `import.meta.env.VITE_API_BASE_URL` so local runs use relative `/api/*` paths while Vercel production builds call the live Hugging Face backend.

---

## 5. Cloud Deployment Engineering (Zero-Cost Split Architecture)

1. **Frontend on Vercel (`frontend/react-portal/vercel.json`):**
   - Builds the Vite SPA via `npm run build` and serves `dist/` globally over Vercel's CDN with SPA rewrites (`/(.*) → /index.html`).
   - Connects to the ML backend via client-side env var `VITE_API_BASE_URL=https://anmolgola-cheque-audit-engine.hf.space`.
2. **Backend on Hugging Face Spaces (`hf_app.py` + `packages.txt` + `README.md`):**
   - Runs on **Gradio 5 SDK + ZeroGPU** (free tier with ample RAM for PyTorch + EasyOCR + OpenCV).
   - **3 Engineering Bridges Solved in `hf_app.py`:**
     1. **ZeroGPU Startup Hook:** Imports `spaces` before `torch` and binds a `@spaces.GPU` health handler to `demo.launch()` so ZeroGPU initializes cleanly.
     2. **Gradio 5 SSR Bypass:** Sets `GRADIO_SSR_MODE=False` and `ssr_mode=False`, then inserts all FastAPI `/api/*` routes at index `0` of `demo.app.router.routes` so `/api/*` returns JSON directly instead of Gradio HTML.
     3. **ZeroGPU CPU DataLoader Patch:** EasyOCR internally checks `torch.cuda.is_available()` (stubbed `True` by ZeroGPU) and enables `pin_memory=True` even when `gpu=False`. `hf_app.py` wraps `torch.utils.data.DataLoader.__init__` to force `pin_memory=False`, preventing `RuntimeError: No CUDA GPUs are available`.
     4. **Ephemeral Container Bootstrap:** Auto-generates synthetic CTS-2010 PNGs on container startup if absent (since `.png` binaries are kept out of Git).
