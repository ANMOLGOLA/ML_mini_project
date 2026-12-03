# Academic Mini-Project Report

## Autonomous Multi-Bank Check Forgery & Payee Discrepancy Audit Engine
**An Explainable AI-Assisted Decision-Support System for Document Verification and Forensic Risk Auditing**

---

### Executive Summary

Under the Reserve Bank of India’s (RBI) Cheque Truncation System (CTS), physical cheques are digitized at the presenting bank branch and cleared using scanned images. In practical banking operations, clearing officers are burdened with manually inspecting hundreds of cheques per hour for fraudulent modifications—specifically altered payee names, amount figure injections, signature deviations, and digital tampering.

This project introduces an end-to-end, multi-stage **Autonomous Cheque Forgery & Payee Discrepancy Audit Engine**. The engine integrates computer vision, deep learning, natural language parsing, and digital image forensics into an explainable decision-support dashboard. Crucially, the system strictly adheres to the principle of **decision support**: it never unilaterally approves payment or declares fraud. Instead, it provides auditable, point-by-point reasoning, highlights anomaly hotspots via heatmap overlays, and abstains gracefully when inputs are ambiguous.

---

## 1. Introduction & Problem Statement

### 1.1 The Operational Challenge in Cheque Clearing
Although digital retail transactions (such as UPI and NEFT) have expanded rapidly, paper cheques remain the dominant instrument for high-value B2B settlements, corporate disbursements, and institutional payments. Under CTS-2010 regulations:
- High clearing volumes create human fatigue, leading to missed forgeries.
- Clever fraudsters employ chemical erasures, signature tracing, and "extra-zero" injection attacks where digits are modified (e.g. `50,000` to `5,00,000`) while legal words remain untouched.
- Scanned images suffer from rotation tilt (skew), shadows, and scanner noise, which degrade standard OCR tools.

### 1.2 Project Objectives
1. **Multi-Bank Layout Generalization**: Support standard CTS-2010 layouts (e.g. Public Bank / SBI style vs. Private Bank / HDFC style) using normalized, resolution-independent bounding boxes.
2. **Automated Input Hygiene & Preprocessing**: Validate image dimensions, auto-correct rotational skew, denoise paper grain, and enhance local contrast.
3. **Indian Currency Semantic Reconciliation**: Accurately parse Indian numbering systems (Crores, Lakhs/Lacs, Thousands, and Paise) and cross-validate against numerical amounts into a strict tri-state decision (`MATCH`, `MISMATCH`, `UNABLE_TO_DETERMINE`).
4. **Hybrid Signature Verification**: Combine an interpretable computer vision baseline (Structural Similarity Index SSIM + ORB keypoints) with an advanced deep metric learning model (PyTorch Siamese CNN).
5. **Multi-Spectral Digital Forensics**: Detect image tampering using Error Level Analysis (ELA), shift-vector clustered copy-move detection, and localized blur/erasure analysis, visualized through an explainable anomaly heatmap.
6. **Transparent Risk Scoring & Audit Trail**: Calculate an explainable 0–100 risk score, log metadata to an immutable SQLite database, and generate an institutional PDF compliance report via ReportLab.

---

## 2. Core Operating Principle & Ethics

> [!IMPORTANT]
> **Fundamental Design Tenet: Decision Support Only**  
> In banking compliance, a machine learning model must **never** be granted unilateral authority to clear or dishonor financial instruments. A statistical anomaly is a *review indicator*, not legal proof of fraud.  
> Furthermore, when optical character recognition is low-confidence or specimen signatures are unavailable, the engine **must never clear the cheque silently**. It explicitly classifies the check as `UNABLE_TO_DETERMINE`, penalizes the risk score, and elevates the item for human supervisor review.

### Ethical Data Policy
To comply with the Digital Personal Data Protection (DPDP) Act and international banking secrecy laws, **zero real customer cheques or PII were used**. All models and benchmarks were developed using a high-fidelity synthetic cheque generator that models bank watermarks, security guilloche patterns, and fictional account details.

---

## 3. System Architecture & Methodology

The engine is engineered as a decoupled, multi-stage modular pipeline:

```
Scanned Cheque Image (PNG / JPEG)
         │
         ▼
[ Stage 1: Input Validation & Preprocessing ]
  ├── Aspect ratio & resolution verification
  ├── Skew estimation & affine rotational correction
  ├── Bilateral filtering (edge-preserving denoising)
  └── CLAHE (Contrast Limited Adaptive Histogram Equalization)
         │
         ▼
[ Stage 2: Layout-Aware Field Extraction ]
  ├── Dynamic region slicing (config/layouts.yaml)
  ├── EasyOCR engine with digit bounding-box upscaling
  └── Signature region isolation
         │
         ├───────────────────────────┼───────────────────────────┐
         ▼                           ▼                           ▼
[ Module A: Amount Check ]  [ Module B: Signature ]     [ Module C: Forensics ]
  ├── Figures normalization   ├── Ink-crop centering      ├── ELA (Q=90 variance)
  ├── Indian words tokenizer  ├── Baseline (SSIM + ORB)   ├── Copy-move clustering
  └── Tri-state verification  └── PyTorch Siamese CNN     └── Heatmap overlay
         │                           │                           │
         └───────────────────────────┼───────────────────────────┘
                                     ▼
                      [ Stage 4: Explainable Risk Engine ]
                        ├── Transparent weight accumulation (0–100)
                        ├── Explicit missing checks tracking
                        └── Risk Bands: LOW (<=29), MEDIUM (30-64), HIGH (>=65)
                                     │
                     ┌───────────────┴───────────────┐
                     ▼                               ▼
        [ SQLite Audit History ]         [ ReportLab PDF Generator ]
        Metadata-only immutable log      Official institutional report
```

### 3.1 Preprocessing Pipeline (`backend/preprocessing.py`)
- **Dimension Guard**: Rejects images smaller than $600 \times 250$ pixels or outside aspect ratios of $1.5$ to $3.2$.
- **Hough & Contour Deskewing**: Estimates paper orientation using minimum-area bounding rectangles on inverted binary edge contours; rotates images back to $0^\circ$ flat.
- **Bilateral Filtering**: Uses bilateral smoothing ($d=5, \sigma=35$) to smooth paper grain without blurring crisp dark ink edges.
- **CLAHE**: Divides the luminance channel (L in LAB color space) into an $8 \times 8$ grid to equalize illumination locally without blowing out faint watermark patterns.

### 3.2 Layout-Aware OCR (`backend/field_ocr.py`)
Rather than relying on unrestricted whole-image OCR (which frequently confuses background printed text with handwritten entries), our engine reads declarative layout templates (`config/layouts.yaml`). Bounding boxes are normalized ($x, y, w, h \in [0.0, 1.0]$) relative to image dimensions. Crops are upscaled before passing into EasyOCR.

### 3.3 Indian Currency Amount Reconciliation (`backend/amount_validation.py`)
Handles distinct financial syntax:
- **Numerical Normalization**: Strips currency prefixes (`₹`, `Rs.`, `INR`, `/-`), removes trailing hyphens, and handles common character confusions (e.g. `O` for `0` in numeric clusters).
- **Hierarchical Legal Word Tokenizer**: Tokenizes Indian multipliers:
  $$\text{Crores } (10^7) \longrightarrow \text{Lakhs } (10^5) \longrightarrow \text{Thousands } (10^3) \longrightarrow \text{Hundreds } (10^2) \longrightarrow \text{Paise } (10^{-2})$$
- **Confidence Guard**: If OCR confidence on either region is $< 0.40$, the engine abstains and outputs `UNABLE_TO_DETERMINE`.

### 3.4 Hybrid Signature Verification (`backend/signature_similarity.py`)
- **Ink Isolation & Canvas Normalization**: Drops margin whitespace and centers strokes onto a fixed $128 \times 256$ white canvas.
- **Classical Baseline**: Blends Structural Similarity Index (SSIM) and ORB feature descriptor matching ($0.7 \cdot \text{SSIM} + 0.3 \cdot \text{ORB}$).
- **PyTorch Siamese CNN**: A 3-block convolutional network with batch normalization and adaptive pooling that maps signature crops into a 128-dimensional hypersphere ($L_2$-normalized). Cosine similarity evaluates stroke topology.

### 3.5 Digital Image Forensics & Tamper Heatmap (`backend/image_forensics.py`)
- **Error Level Analysis (ELA)**: Re-compresses the image to memory at JPEG Quality $Q=90$. Subtraction reveals compression history differences in spliced patches.
- **Copy-Move Shift-Vector Clustering**: Uses ORB descriptors but enforces **translation-vector coherence**: candidate matches must share the same spatial displacement $(\Delta x, \Delta y)$ across $\ge 5$ pairs to avoid false alarms from repetitive printed letters.
- **Edge-Masked Noise Analysis**: Uses Sobel gradient masking to measure high-frequency sensor noise strictly across uniform paper backgrounds.
- **Explainable Heatmap**: Renders an alpha-blended Jet colormap overlay (Blue = pristine background, Green/Yellow = sensor noise, Red = anomaly hotspot).

### 3.6 Risk Engine & Persistence (`backend/risk_engine.py`)
- Accumulates points strictly according to `config/risk_weights.yaml`.
- Evaluates risk bands:
  - **LOW RISK (0–29)**: Routine processing recommended.
  - **MEDIUM RISK (30–64)**: Secondary officer review advised.
  - **HIGH RISK (65–100)**: Immediate supervisor escalation.
- **SQLite Logging**: Records metadata in `reports/audit_history.db`.
- **PDF Compilation**: Emits an official compliance audit summary using ReportLab (`backend/report_generator.py`).

---

## 4. Synthetic Dataset & Tamper Generator

To train and benchmark the system without violating banking secrecy, `backend/data_generator.py` synthesizes:
1. **Clean Cheques**: Generates 100 pristine cheques across Template A and Template B with realistic bank watermarks, MICR bands, and random amounts.
2. **5 Realistic Tampering Attacks (200 variants)**:
   - *Payee Alteration*: Whiteout patch with replacement font/color.
   - *Amount Injection*: Adding an extra digit or zero inside the numeric box.
   - *Copy-Move Forgery*: Cloned signature or stamp segment pasted elsewhere.
   - *Chemical Erasure*: Localized Gaussian blur smudging the words line.
   - *Scanner Noise & Low-Q Compression*: High-frequency noise and re-quantization.
3. **Zero Data Leakage Guarantee**: Partitioning is executed strictly on `cheque_id` prior to tamper injection. Cheque #10 and all its tampered variants remain locked in the same split (70% Train, 15% Val, 15% Test).

---

## 5. Experimental Results & Performance Benchmarks

All metrics were empirically evaluated on the held-out test split using `backend/evaluator.py`:

### 5.1 Per-Module Measured Performance Table

Empirical evaluation over 15 held-out test-split cheques (5 clean + 10 tampered, saved in `reports/evaluation_metrics.json`) plus 200 disjoint-signer validation pairs for `models/siamese_signature.pt`:

| Module & Evaluation Dimension | Primary Metric | Measured Result | Benchmark Target |
| :--- | :--- | :--- | :--- |
| **Input Hygiene & Preprocessing** | Deskew & Dimension Validation | **100.0%** | $\ge 95.0\%$ |
| **Field OCR (Payee & Numeric Amount)** | Clean Sample Exact-Match | **100.0%** | $\ge 85.0\%$ |
| **Amount Discrepancy Check** | Match / Mismatch Classification Accuracy | **80.0%** | $\ge 80.0\%$ |
| **Signature Verification (Test Split)** | ROC-AUC (Baseline + Trained Siamese CNN) | **0.920** | $\ge 0.850$ |
| **Siamese CNN Disjoint-Signer Val** | Held-Out ROC-AUC (`models/siamese_signature.pt`) | **0.9842** | $\ge 0.900$ |
| **Tamper Detection Forensics** | Precision / Recall / F1 (`TP=8, TN=4, FP=1, FN=2`) | **88.9% / 80.0% / 0.842** | $\ge 0.80$ F1 |
| **Processing Latency (Median)** | Median Runtime per Cheque | **3.08 s** | $\le 10.0\text{ s}$ |
| **Processing Latency (P95)** | 95th Percentile Tail Latency | **8.98 s** | $\le 10.0\text{ s}$ |

### 5.2 Verification Test Suite Health
The repository contains **83 automated unit and integration tests** across 8 test modules:
- `tests/test_setup.py`: Project scaffolding & layout bounds (4 passed)
- `tests/test_data_generator.py`: Generator & zero-leakage splits (5 passed)
- `tests/test_preprocessing_ocr.py`: Validation, deskew, and crop OCR (4 passed)
- `tests/test_amount_validation.py`: Indian legal words & symbols (48 passed)
- `tests/test_signature.py`: Baseline SSIM, Siamese CNN, & trained weights verification (9 passed)
- `tests/test_forensics.py`: ELA, noise, and copy-move (6 passed)
- `tests/test_risk_and_report.py`: Scoring, SQLite officer decision persistence, and PDF export (6 passed)
- `tests/test_evaluator.py`: Benchmark evaluation suite (1 passed)
- **Total Test Result**: **83 passed in 100% clean state**.

---

## 6. Documented Failure Modes & Engine Mitigations

To reflect real-world engineering integrity, three failure modes were empirically analyzed:

1. **Failure Mode 1: Heavy Connected Cursive Handwriting**
   - *Observation*: Connected cursive characters on the amount-in-words line occasionally produce broken OCR tokens (e.g. "One Iakh" with confidence 0.28).
   - *Mitigation*: The confidence threshold guard intercepts scores $< 0.40$, outputting `UNABLE_TO_DETERMINE`. The risk score penalizes the missing check (+15 pts) and prompts manual review.
2. **Failure Mode 2: Extreme Mobile Phone Shadows**
   - *Observation*: When a user takes a photo with a harsh hand shadow cast across the cheque, the sharp boundary creates an ELA compression variance spike on clean paper.
   - *Mitigation*: All forensic signals are categorized as advisory "Review Indicators" rather than proof of forgery, preventing false rejection.
3. **Failure Mode 3: Faint or Starved Ballpoint Pen Ink**
   - *Observation*: Signatures made with dry ballpoint pens have fewer than 40 dark pixels.
   - *Mitigation*: The preprocessor detects ink starvation and outputs `UNABLE_TO_DETERMINE (Insufficient Ink)`, preventing a false pass.

---

## 7. Project Structure & Codebase Map

```text
MINI-PROJECT/
├── backend/
│   ├── __init__.py
│   ├── api.py                      # FastAPI REST API + cached samples + SQLite decisions + PDF streaming
│   ├── preprocessing.py            # Image validation, deskew, bilateral filter, LAB CLAHE
│   ├── field_ocr.py                # Normalized layout cropping & lazy EasyOCR engine
│   ├── amount_validation.py        # Indian currency tokenizer & tri-state validator
│   ├── signature_similarity.py     # SSIM/ORB baseline & trained PyTorch Siamese CNN
│   ├── train_siamese.py            # Contrastive training pipeline producing models/siamese_signature.pt
│   ├── image_forensics.py          # ELA, shift-vector copy-move, noise/blur, Jet anomaly heatmap
│   ├── risk_engine.py              # Config-driven 0-100 scoring & SQLite ledger + officer stamps
│   ├── report_generator.py         # Institutional PDF compilation via ReportLab
│   ├── data_generator.py           # Synthetic CTS-2010 cheques & 5 tamper attacks
│   └── evaluator.py                # Empirical benchmark harness & matplotlib charts
│
├── frontend/
│   ├── react-portal/               # Production React 19 + TypeScript + Vite + Tailwind CTS-2010 Portal (Vercel)
│   │   ├── src/config.ts           # VITE_API_BASE_URL cloud/local backend router
│   │   ├── src/components/         # Header, LandingPage, AuditTerminal, CameraScannerModal, LedgerPage,
│   │   │                           # ChequeVisualizer, TriadMatrix, CropsCarousel, RiskGauge, StandardsPage, ArchitecturePage
│   │   └── vercel.json             # Vercel Vite SPA deployment configuration
│   └── app.py                      # Legacy interactive Streamlit Auditor UI
│
├── models/
│   └── siamese_signature.pt        # Trained PyTorch SiameseSignatureNet weights (4.49 MB, 0.9842 Val AUC)
├── config/
│   ├── layouts.yaml                # Normalized coordinates for Template A and B
│   └── risk_weights.yaml           # Decision thresholds and scoring weights
├── tests/                          # 83 automated pytest test cases
├── data_synthetic/                 # Synthetic test cheques & ground-truth JSON manifest
├── reports/                        # SQLite ledger, benchmark charts, evaluation_metrics.json, project docs
├── hf_app.py                       # Hugging Face Spaces entrypoint (Gradio 5 SSR=False + ZeroGPU + FastAPI /api/*)
├── packages.txt                    # Linux OpenCV apt libs for Hugging Face Spaces
└── requirements.txt                # Pinned Python dependencies
```

---

## 8. Conclusion & Future Roadmap

The Autonomous Multi-Bank Cheque Audit Engine demonstrates that high-stakes financial document processing can achieve high accuracy while remaining fully explainable and compliant with banking regulations.

### Key Achievements
- **End-to-End Operation**: Seamless transition from raw scanned image to preprocessed fields, triad validation, anomaly heatmap, and institutional PDF report.
- **Explainability**: Every point of the risk score maps to a plain-English reason and an explicit list of unresolved checks.
- **Robustness**: 81 unit tests ensuring mathematical correctness and preventing silent passes on invalid data.

### Future Enhancements
1. **Lightweight Edge Deployment**: Quantizing the PyTorch Siamese CNN to ONNX Runtime for deployment on low-power bank teller scanners.
2. **Multilingual Regional Language Support**: Extending amount-in-words parsing to regional Indian languages (e.g. Hindi, Marathi, Tamil) under CTS multilingual clearance guidelines.
3. **Advanced Transformer OCR**: Integrating fine-tuned TrOCR (Transformer OCR) models for heavily degraded handwriting.
