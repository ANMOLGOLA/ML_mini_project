# Synthetic cheque test pack

These four PNG files are the repository's own generated demonstration cases. They contain fictional names, a fictional bank, and synthetic cheque artwork. They are suitable for exercising the prototype; they are not real bank documents and do not prove fraud-detection accuracy.

## What to enter in the deployed portal

1. Open **Audit Terminal**.
2. Select **State Bank of India** as the layout. The repository's golden demo images were generated with `layout_cts2010_a`, which is the portal's SBI layout.
3. Upload one PNG at a time using **Upload Leaf**.
4. If the portal asks for an expected payee, enter **Aarav Sharma** for each sample. This is the intended account payee in the repository's demo generator.
5. Run the audit and inspect the extracted fields, risk indicators, and heatmap. Treat each as prototype output; exact results can vary by deployment/model availability.

The React portal's upload form does not expose an expected-amount field. The backend API accepts `expected_amount`, but for the web UI use the amount words-versus-figures contrast in sample 02 as the test case.

## Samples

| File | Known synthetic content | What it exercises | Intended scenario |
|---|---|---|---|
| `01_genuine_autoclear.png` | Aarav Sharma; words: Twelve Thousand Five Hundred Only; figures: ₹12,500 | Baseline clean cheque and field extraction | Lower-risk clean case |
| `02_amount_mismatch.png` | Aarav Sharma; words: Twelve Thousand Five Hundred Only; figures: ₹72,500 | Amount words-versus-figures consistency | Mismatch / manual review signal |
| `03_payee_tamper_ela.png` | Original intended payee: Aarav Sharma; visible altered payee: Kishore Fraudulent Corp | Payee alteration and image-forensics visualization | Altered-payee review signal |
| `04_borderline_sig_review.png` | Aarav Sharma; amount remains ₹12,500; signature region is synthetically changed | Signature comparison / review workflow | Borderline or elevated-review scenario |

## Important notes

- The filenames and scenario labels describe the test intent in `scripts/create_golden_demo.py`; they do not guarantee the deployed service will return a particular risk score or decision.
- The demo generator uses an enrolled reference signature (`ACC_DEMO_101`) for its local golden-demo script. That local database is not automatically available to the deployed site. If the portal provides a **Upload Specimen** control, a reference signature image must be supplied for signature comparison; otherwise evaluate the other available indicators.
- The backend's image-upload endpoint requires an authenticated auditor/admin session. If upload is unavailable on the deployed site, sign in through the portal or run the project locally with its documented setup.
- These are test images from the supplied GitHub repository archive. No real account, cheque number, or customer data is included intentionally.
