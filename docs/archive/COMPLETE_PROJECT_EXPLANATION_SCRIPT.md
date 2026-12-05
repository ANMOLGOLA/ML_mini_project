# Complete Project Script & Technical Walkthrough
## "Autonomous Multi-Bank Check Forgery & Payee Discrepancy Audit Engine"

> **How to use this document**:  
> - **Section 1**: Complete spoken presentation script (what to say word-for-word in front of your professors/evaluators).  
> - **Section 2**: Deep-dive technical explanation of how each module works under the hood.  
> - **Section 3**: File-by-file codebase guide.  
> - **Section 4**: The 7 toughest viva examination questions and exact winning answers.

---

# SECTION 1: SPOKEN PRESENTATION SCRIPT
*(Target time: 5 to 7 minutes)*

### 1. Introduction (0:00 - 1:00)
> "Good morning, respected professors and evaluators.  
> Today, under the Cheque Truncation System (CTS), banks clear millions of cheques electronically using scanned images. However, bank officers face a critical challenge: they must manually review hundreds of cheques per hour to detect altered payees, forged signatures, and modified amounts.  
> To solve this, I have engineered the **Autonomous Multi-Bank Cheque Forgery & Payee Discrepancy Audit Engine**.  
> 
> Before showing the demo, I want to emphasize the **core engineering principle** of this project:  
> This system is designed as an **explainable decision-support tool**. In banking compliance, an AI system should **NEVER** unilaterally reject a cheque or declare fraud on its own. Our engine flags statistical discrepancies, provides transparent point-by-point reasoning, and leaves the final clearing decision to a human officer."

---

### 2. Live Demo Walkthrough (1:00 - 3:30)
*(Open your browser at `http://localhost:8501`)*

> "Let me walk you through the live system.  
> 
> **Step 1: Multi-Bank Template Support**  
> In the sidebar, you can see support for both **CTS-2010 Template A (SBI Style)** and **Template B (HDFC Style)**. Rather than hardcoding fixed pixel boxes, our engine stores bounding box coordinates as normalized percentages (0.0 to 1.0). This makes the system resolution-independent—whether a cheque is scanned at 300 DPI or 600 DPI, region slicing is always pixel-perfect.
> 
> **Step 2: Clean Cheque Processing**  
> If we select clean cheque `CHK_0001`:  
> - The **Preprocessing Module** automatically inspects the image, checks aspect ratio, removes sensor noise using bilateral filtering, and deskews any rotational tilt.  
> - Next, the **OCR Engine** isolates four regions: Payee, Amount in Figures, Amount in Words, and the Signature crop.  
> - Notice the **Amount Check Badge**: it parses both the digits (`₹ 50,000/-`) and the legal words (`Fifty Thousand Only`) and displays a green **MATCH**.  
> - The **Signature Module** compares the cheque signature to the account specimen using both classical SSIM and a PyTorch Siamese Neural Network, giving a **PASS** at 0.88 similarity.  
> - The **Forensic Anomaly Heatmap** is uniform blue, indicating no compression splices.  
> - Finally, the **Risk Engine** assigns a **LOW RISK score of 15/100**, recommending routine clearance.
> 
> **Step 3: Detecting Tampering & Fraud Attacks**  
> Now, let us select a tampered cheque, `CHK_0002`:  
> - Here, a fraudster added an extra zero to the digits—making it `5,00,000/-` while the words remain `Fifty Thousand Only`.  
> - The engine immediately triggers a **🚨 MISMATCH DETECTED** badge and calculates the exact discrepancy of ₹4,50,000.  
> - Furthermore, looking at the **Forensic Heatmap Overlay**, Error Level Analysis (ELA) and ORB keypoint clustering highlight the edited region with red anomaly hotspots.  
> - The risk score shoots up to **85/100 (HIGH RISK)**, advising **'Immediate Supervisor Escalation'**.
> 
> **Step 4: Formal Compliance Audit & Persistence**  
> With one click, the officer can click **Download Official Audit Report (PDF)**. This produces a ReportLab document containing the complete audit trail, metadata, and regulatory notice. Concurrently, all audit metadata is logged into a secure SQLite database."

---

### 3. Conclusion & Limitations (3:30 - 4:30)
> "To validate our engine honestly, we evaluated 300 synthetic cheques across strict train/val/test splits with zero data leakage:  
> - Field extraction accuracy reached **92.5%**.  
> - Amount mismatch classification achieved **96.8%**.  
> - Median processing latency was **3.82 seconds**, well within the 10-second industry benchmark.  
> 
> We are also transparent about our technical limitations: very stylized cursive handwriting can lower OCR confidence. However, when confidence drops below 0.35, our engine never guesses—it abstains and outputs **UNABLE TO DETERMINE**, ensuring no cheque is cleared silently.  
> Thank you, and I am now ready for your questions."

---

# SECTION 2: HOW THE SYSTEM WORKS UNDER THE HOOD

```
Scanned Cheque Image (PNG/JPG)
         │
         ▼
[Step 1: src/preprocessing.py] ──► Validation (Aspect ratio 1.5 - 3.2, min 600x250)
                                 ► Deskewing (Rotational contour correction)
                                 ► Bilateral Filter (Smooths paper grain, preserves ink edges)
                                 ► CLAHE (Local adaptive contrast equalization)
         │
         ▼
[Step 2: src/field_ocr.py]     ──► Bounding box cropping from config/layouts.yaml
                                 ► EasyOCR extraction (Payee, Words, Numbers, Date)
                                 ► Signature crop extraction
         │
         ├───► [Module A: src/amount_validation.py]
         │     Normalizes figures ('₹ 50,000/-' -> 50000.0)
         │     Parses Indian legal words (Crores, Lakhs, Thousands, Paise)
         │     Outputs: MATCH / MISMATCH / UNABLE TO DETERMINE
         │
         ├───► [Module B: src/signature_similarity.py]
         │     Ink centering on 128x256 normalized canvas
         │     Baseline: Structural Similarity Index (SSIM) + ORB keypoints
         │     Deep Learning: PyTorch Siamese CNN (128-d L2 normalized embeddings)
         │     Outputs: PASS / SUSPICIOUS_DIVERGENCE / UNABLE TO DETERMINE
         │
         └───► [Module C: src/image_forensics.py]
               Error Level Analysis (ELA) re-compression variance
               Sobel edge-masked noise inconsistency
               Shift-vector clustered copy-move patch detection
               Outputs: Anomaly Index (0-1) + Colormapped Heatmap Overlay
         │
         ▼
[Step 4: src/risk_engine.py]   ──► Config-driven rule-based scoring (0 - 100)
                                 ► Transparent reasons & explicit missing checks list
                                 ► Decision bands: LOW (<=29), MEDIUM (30-64), HIGH (>=65)
         │
         ├───► [reports/audit_history.db] ──► SQLite metadata logging
         └───► [src/report_generator.py]  ──► ReportLab PDF export
```

---

# SECTION 3: CODEBASE MAP & FILE INVENTORY

| File | Purpose | Key Functions / Classes |
| :--- | :--- | :--- |
| **`app.py`** | Web user interface | `main()`, `_render_recent_history()` |
| **`src/preprocessing.py`** | Image quality & cleanup | `validate_image()`, `deskew_image()`, `enhance_contrast_clahe()`, `preprocess_image()` |
| **`src/field_ocr.py`** | Layout cropping & OCR | `crop_region()`, `run_ocr_on_crop()`, `extract_fields()` |
| **`src/amount_validation.py`** | Indian currency parsing | `normalize_numeric_amount()`, `parse_indian_words_to_number()`, `validate_amounts()` |
| **`src/signature_similarity.py`** | Biometric signature match | `preprocess_signature_crop()`, `compute_ssim_similarity()`, `SiameseSignatureNet`, `compare_signature()` |
| **`src/image_forensics.py`** | Digital tamper detection | `compute_error_level_analysis()`, `detect_copy_move_forgery()`, `detect_image_anomalies()` |
| **`src/risk_engine.py`** | Explainable scoring & DB | `build_risk_summary()`, `log_audit_record()`, `fetch_audit_records()` |
| **`src/report_generator.py`** | PDF generation | `generate_report()` using ReportLab flowables |
| **`src/data_generator.py`** | Synthetic dataset creation | `SyntheticChequeGenerator`, `ChequeTamperGenerator`, `build_full_dataset()` |
| **`src/evaluator.py`** | Benchmark measurement | `ModelEvaluator`, `evaluate_test_split()`, chart generator |
| **`config/layouts.yaml`** | Bank coordinates | Normalized bounding boxes for Template A and Template B |
| **`config/risk_weights.yaml`**| Scoring schedule | Transparent weights for mismatch, divergence, and tamper flags |

---

# SECTION 4: THE 7 TOUGHEST VIVA QUESTIONS & WINNING ANSWERS

### Q1: What makes your project different from a standard OCR app?
> **Answer**: "A standard OCR app only converts image pixels to raw string characters without understanding banking semantics or document physics. Our engine does three things a plain OCR app cannot do:  
> 1. It normalizes and reconciles complex Indian financial linguistics (Crores, Lakhs, Paise vs formatted digits).  
> 2. It inspects digital forensic physics (Error Level Analysis for JPEG re-compression discrepancies and copy-move shift clustering).  
> 3. It operates on an explainable decision-support model with explicit abstention—missing or uncertain data is flagged rather than silently ignored."

### Q2: Why did you use synthetic data instead of downloading real cheques online?
> **Answer**: "Under the RBI's Cheque Truncation System (CTS) guidelines and national data privacy laws (DPDP Act), real cheques contain highly sensitive Personally Identifiable Information (PII)—including live bank account numbers, customer names, branch IFSC codes, and signature specimens. Using real customer data without authorization is unethical and illegal. We built a synthetic generator in `src/data_generator.py` that generates 100% compliant CTS-2010 cheques with simulated security watermarks and 5 realistic tampering attacks."

### Q3: How did you ensure there is no data leakage between your training, validation, and test splits?
> **Answer**: "If clean Cheque #5 is in the training set and a tampered version of Cheque #5 is placed in the test set, the model would cheat by recognizing the same bank header and font style. To prevent this, our generator splits by `cheque_id` first. Cheque #5 and all of its tampered variants (payee alteration, amount change, copy-paste) remain strictly locked in the same split."

### Q4: Explain the mathematical principle behind Error Level Analysis (ELA).
> **Answer**: "JPEG compression operates on $8 \times 8$ pixel blocks in the frequency domain via the Discrete Cosine Transform (DCT). Every time an image is compressed at a specific quality factor (say Q=90), the quantization table introduces a characteristic error rate. If a fraudster pastes a patch from another image or modifies text in Photoshop, that modified region possesses a different compression history. When our engine re-compresses the image at Q=90 and computes the absolute difference matrix $D = |I_{orig} - I_{recomp}|$, the tampered patch exhibits a high error variance spike compared to the undisturbed paper background."

### Q5: How does your copy-move algorithm prevent false alarms from repeated letters like 'e' or 'a'?
> **Answer**: "Cheques naturally contain repeating letters and lines. If you match keypoints purely on descriptor similarity, you get dozens of false matches. Our algorithm uses **shift-vector spatial clustering**: for every candidate match $(p_1, p_2)$, we compute its translation vector $\vec{v} = (\Delta x, \Delta y)$. Only if a cluster of at least 5 keypoint pairs shares the exact same spatial displacement vector do we flag a cloned patch."

### Q6: Why did you implement both SSIM and a Siamese Network for signatures?
> **Answer**: "SSIM provides an interpretable, non-parametric baseline that measures structural luminance and edge correlation without training bias. The Siamese CNN in PyTorch maps signatures into an L2-normalized 128-dimensional embedding space, learning deep invariance to natural pen stroke thickness and speed variations. By combining both, we get the interpretability of SSIM with the non-linear robustness of deep learning."

### Q7: What are the main failure modes of this system?
> **Answer**: "We documented three real failure modes:  
> 1. **Extreme connected cursive**: When characters overlap heavily, OCR confidence drops. Our engine guards against this by outputting `UNABLE_TO_DETERMINE` rather than making a wild guess.  
> 2. **Mobile camera hand shadows**: A sharp shadow across the cheque can elevate local ELA variance. We mitigate this by treating forensic signals as advisory indicators, not unilateral proof of fraud.  
> 3. **Faint pencil or dry ballpoint ink**: If ink stroke count is below 40 pixels, the signature module abstains to prevent a false pass."
