"""Hugging Face Spaces entrypoint (Gradio SDK hosting FastAPI backend on port 7860)."""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Ensure synthetic CTS-2010 sample images exist in container environment
sample_check = PROJECT_ROOT / "data_synthetic" / "CHK_0001_clean.png"
if not sample_check.exists():
    print("[HF Startup] Generating synthetic CTS-2010 sample dataset...")
    from backend.data_generator import build_full_dataset

    build_full_dataset(num_clean=30, output_dir=str(PROJECT_ROOT / "data_synthetic"))
    print("[HF Startup] Synthetic dataset ready.")

import gradio as gr
import uvicorn
from backend.api import app as fastapi_app

# Mount minimal Gradio status panel at /status while keeping / and /api/* served by FastAPI
with gr.Blocks(title="National CTS-2010 Audit API") as status_ui:
    gr.Markdown(
        "# National Cheque Truncation & Forensic Audit Engine\n"
        "- **Portal UI:** `/`  \n"
        "- **API Docs:** `/docs`  \n"
        "- **Endpoints:** `/api/samples`, `/api/audit`, `/api/ledger`, `/api/download-report/{filename}`"
    )

app = gr.mount_gradio_app(fastapi_app, status_ui, path="/status")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port)
