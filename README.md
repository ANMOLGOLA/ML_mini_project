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

# Autonomous Multi-Bank Check Forgery & Payee Discrepancy Audit Engine

> **Academic ML Decision-Support Prototype**  
> An AI-assisted auditing pipeline designed to inspect scanned cheque images for signs of tampering, payee/amount discrepancies, and signature deviations to empower human auditors.

---

## ⚠️ Core Operating Principle
This system is an **explainable decision-support tool**.
- It flags suspicious indicators and inconsistencies; it **NEVER** approves payment or unilaterally marks fraud.
- Final clearing decisions always rest with a qualified human banking officer.
- Missing or low-confidence checks are explicitly reported as **"UNABLE TO DETERMINE"** and never silently cleared.
- Evaluated strictly using **synthetic datasets** and public benchmarks (no real customer PII).

---

## 📁 Project Structure

```text
check-audit-engine/
├── app.py                      # Interactive Streamlit auditor dashboard
├── config/                     # Declarative templates & scoring configs
│   ├── layouts.yaml            # Multi-bank normalized bounding box layouts
│   └── risk_weights.yaml       # Rule-based risk engine weights & thresholds
├── src/                        # Modular engine pipelines
│   ├── __init__.py
│   ├── preprocessing.py        # Validation, deskew, contrast, crop
│   ├── field_ocr.py            # Region OCR (EasyOCR / Tesseract fallback)
│   ├── amount_validation.py    # Legal words vs numerical amount comparison
│   ├── signature_similarity.py # Baseline SSIM & Siamese CNN verification
│   ├── image_forensics.py      # ELA, copy-move (ORB/SIFT), noise consistency
│   ├── risk_engine.py          # Explainable scoring & reason synthesis
│   ├── report_generator.py     # PDF audit summary export (ReportLab)
│   └── data_generator.py       # Synthetic cheque & tamper dataset generator
├── data_synthetic/             # Generated synthetic cheque dataset with ground truth
├── models/                     # Saved model weights (e.g., Siamese checkpoint)
├── tests/                      # Automated unit and integration test suite
├── reports/                    # Generated PDF audit exports & forensic heatmaps
├── notebooks/                  # Evaluation notebooks, ROC curves, error analysis
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## 🛠️ Tech Stack
- **Language**: Python 3.10+
- **Computer Vision & Forensics**: OpenCV, Pillow, scikit-image
- **OCR Engine**: EasyOCR with Tesseract fallback
- **Deep Learning**: PyTorch, torchvision (Siamese Verification)
- **Web Interface**: Streamlit
- **Audit Reports & Persistence**: ReportLab, SQLite
- **Testing**: pytest

---

## 🚀 Quickstart & Setup

1. **Activate working branch**:
   ```bash
   git checkout anmol
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the test suite**:
   ```bash
   pytest tests/ -v
   ```

---

## 🔒 Data & Privacy Policy
In compliance with strict data privacy guidelines, this repository uses **only synthetic cheques** generated with fictional names, amounts, and MICR codes, combined with public academic signature verification datasets (e.g. CEDAR, BHSig260).

