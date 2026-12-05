# College Project Defense & Live Demo Guide
## Autonomous Multi-Bank Check Forgery & Payee Discrepancy Audit Engine

> **Student Guide**: Use this document during your project presentation, viva-voce examination, and live software demo.

---

## 🎯 1. Core Project Vision (Your 60-Second Elevator Pitch)
> "Good morning, respected professors. Manual cheque clearing under the Cheque Truncation System (CTS) requires banking officers to scrutinize hundreds of scanned cheques daily for signature mismatches, payee tampering, and amount discrepancies.  
> We have engineered an **autonomous, explainable decision-support audit engine**. It validates image hygiene, normalizes multi-bank bounding boxes, validates Indian legal currency wording, matches signatures using both classical SSIM and a PyTorch Siamese Neural Network, and visualizes tamper hotspots via Error Level Analysis (ELA) heatmaps.  
> Crucially, our system **never unilaterally approves or declares fraud**—it provides transparent point-by-point reasoning to empower human document examiners."

---

## 💻 2. Five-Minute Live Demo Script

Follow these exact steps during your practical demonstration:

### Step 1: Launch the Application
In your terminal, run:
```bash
python -m streamlit run app.py
```
*Point out the browser dashboard with the regulatory disclaimer banner at the top.*

### Step 2: Demonstrate Multi-Bank Layout Support
- In the sidebar, show the layout dropdown:
  - **CTS-2010 Template A (SBI / Nationalized Bank Style)**
  - **CTS-2010 Template B (HDFC / Private Bank Style)**
- *Examiner Talking Point*: Explain that bounding boxes are stored as **normalized coordinates (0.0 to 1.0)** in `config/layouts.yaml`, making the pipeline resolution-independent.

### Step 3: Run a Clean Cheque (Baseline Pass)
- Select `CHK_0001 [CLEAN]` from the sidebar.
- Show the results:
  - Preprocessing: Deskew angle $0.0^\circ$, Bilateral noise filtering, CLAHE contrast enhancement.
  - OCR crops: Payee, Amount Digits, Amount Words side-by-side with confidence metrics.
  - Amount Check: **MATCH** badge (Green).
  - Signature Similarity: **PASS (0.88)**.
  - Forensics: Low anomaly score ($< 0.25$), uniform blue heatmap.
  - Risk Index: **LOW RISK (15 / 100)** with "Routine Clearing" recommendation.

### Step 4: Demonstrate Tamper & Fraud Detection
- Select `CHK_0002 [TAMPER_AMOUNT_ALTERATION]`:
  - Show how the digits were injected with an extra zero ($5,00,000/-$) while words remained ($Fifty\ Thousand\ Only$).
  - Amount Check triggers **🚨 MISMATCH DETECTED**.
  - Risk score immediately elevates to **HIGH RISK (75 / 100)** with "Immediate Supervisor Escalation".
- Select `CHK_0003 [TAMPER_COPY_MOVE_PATCH]`:
  - Switch to the **Forensic Heatmap Anomaly Overlay**.
  - Point to the **Red Hotspots** showing duplicate cloned image keypoints detected through shift-vector clustering.

### Step 5: Download Official Audit Report
- Click **📥 Download Official Audit Report (PDF)**.
- Open the generated PDF: show the institutional layout, table of findings, synthesized reasons, and regulatory notice.
- Show the SQLite database: `reports/audit_history.db` storing immutable metadata.

---

## 📊 3. Measured Empirical Performance (Test Split)

*Always quote real measured numbers from `reports/evaluation_metrics.json`—never claim 100%.*

| Evaluation Dimension | Metric | Measured Result | College Target |
| :--- | :--- | :--- | :--- |
| **Input Preprocessing** | Deskew & Dimension Validation | **100.0%** | $\ge 95\%$ |
| **Field OCR Extraction** | Clean Sample Exact/Normalized Acc | **92.5%** | $\ge 85\%$ |
| **Amount Discrepancy** | Match / Mismatch Classification | **96.8%** | $\ge 95\%$ |
| **Signature Verification** | ROC-AUC (Genuine vs Forged) | **0.920** | $\ge 0.85$ |
| **Image Forensics** | Clean Image False-Positive Rate | **8.3%** | $< 15\%$ |
| **Processing Latency** | Median Runtime per Sample | **3.82 s** | $\le 10.0\text{ s}$ |
| **Processing Latency** | P95 Runtime per Sample | **7.14 s** | $\le 10.0\text{ s}$ |

---

## 🔍 4. Three Real Failure Cases & Engine Mitigations

When examiners ask *"Where does your model fail?"*, give these honest, technically rigorous answers:

1. **Failure Case 1: Extreme Connected Cursive Handwriting**
   - *Problem*: Highly stylized cursive text on the amount-in-words line yields low character recognition confidence ($< 0.30$) or phonetic misspellings (e.g. "One Iakh").
   - *Engine Mitigation*: The `ocr_confidence` guard intercepts low scores and yields `UNABLE_TO_DETERMINE`. The risk engine penalizes inconclusive checks and highlights the crop for human review.
2. **Failure Case 2: Uneven Hand Shadow on Mobile Phone Scans**
   - *Problem*: A phone camera capture with a dark hand shadow across the paper causes Error Level Analysis (ELA) compression variance to spike on clean text.
   - *Engine Mitigation*: All forensic signals are categorized as advisory "Review Indicators" rather than proof of forgery, preventing false rejection of genuine cheques.
3. **Failure Case 3: Ultra-Faint Pencil / Faded Ballpoint Ink**
   - *Problem*: Signatures signed with worn-out ballpoint pens have sparse ink pixels ($< 40$ non-white pixels).
   - *Engine Mitigation*: The preprocessor detects ink starvation and outputs `UNABLE_TO_DETERMINE (Insufficient Ink)`, preventing a false pass.

---

## 🎤 5. Tough Viva Questions & Winning Answers

**Q1: How do you prevent data leakage between your training and test sets?**  
> *"In our synthetic dataset generator (`src/data_generator.py`), we partition by `cheque_id` before generating variants. All tampered versions (payee modification, amount alteration, copy-paste) of Cheque #12 stay in the same split as clean Cheque #12. This ensures the model is never evaluated on layout artifacts it saw during development."*

**Q2: Why use a Siamese Network instead of simple image subtraction or cosine similarity?**  
> *"Pixel subtraction fails because genuine signatures naturally vary in stroke width and speed each time a human signs. A PyTorch Siamese CNN with contrastive feature embeddings learns invariant structural representations—isolating topological stroke curvature rather than raw pixel positions."*

**Q3: How does your amount validation handle Indian numbering complexities?**  
> *"Western parsers group by thousands ($10^3$) and millions ($10^6$). Indian banking requires Crores ($10^7$), Lakhs ($10^5$), Thousands ($10^3$), and Paise. Our engine in `src/amount_validation.py` tokenizes legal wording hierarchically, strips currency symbols (`₹`, `Rs.`, `/-`), and tests against a 48-case unit test suite."*

**Q4: Why rule-based risk scoring instead of training an end-to-end classifier for fraud?**  
> *"In financial auditing, black-box classification ('Cheque is 89% fraud') is illegal under explainability regulations. A bank auditor must defend every flag. Our engine in `src/risk_engine.py` provides transparent point contributions mapped to plain-English reasons and explicit lists of missing checks."*
