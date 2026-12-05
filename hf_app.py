"""Hugging Face Spaces entrypoint (ZeroGPU + Gradio 5 SDK hosting FastAPI /api/* routes)."""

import os
import sys
import traceback
from pathlib import Path

# Disable Gradio 5 Node SSR proxy so FastAPI serves port 7860 directly (enables /api/* JSON routes)
os.environ["GRADIO_SSR_MODE"] = "False"

# Must import `spaces` before torch/ML modules on ZeroGPU Spaces
try:
    import spaces
except ImportError:
    spaces = None

import gradio as gr

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def _gpu_decorator(fn):
    return spaces.GPU(fn) if spaces is not None else fn


@_gpu_decorator
def check_engine_status() -> str:
    """ZeroGPU-bound health check handler registered with Gradio."""
    return "National CTS-2010 Cheque Audit Engine API is ONLINE and ready."


# Ensure synthetic CTS-2010 sample images exist in container environment
sample_check = PROJECT_ROOT / "data_synthetic" / "CHK_0001_clean.png"
if not sample_check.exists():
    print("[HF Startup] Generating synthetic CTS-2010 sample dataset...", flush=True)
    from backend.data_generator import build_full_dataset

    build_full_dataset(num_clean=30, output_dir=str(PROJECT_ROOT / "data_synthetic"))
    print("[HF Startup] Synthetic dataset ready.", flush=True)

# Ensure trained SiameseSignatureNet weights exist in container (avoids binary .pt in git)
siamese_weights = PROJECT_ROOT / "models" / "siamese_signature.pt"
if not siamese_weights.exists():
    print("[HF Startup] Training SiameseSignatureNet weights on container startup...", flush=True)
    from backend.train_siamese import train_and_save_model

    train_and_save_model(output_path=siamese_weights, epochs=10, batch_size=32)
    print("[HF Startup] Trained Siamese weights ready.", flush=True)

print("[HF Startup] Importing FastAPI backend & initializing SQLite vault...", flush=True)
from backend.database import DEFAULT_DB_PATH, init_database
from backend.api import app as fastapi_app, _seed_demo_cbs_accounts

init_database(DEFAULT_DB_PATH)
_seed_demo_cbs_accounts()

with gr.Blocks(title="National CTS-2010 Audit API") as demo:
    gr.Markdown(
        "# National Cheque Truncation & Forensic Audit Engine API\n"
        "Backend API powering the Vercel CTS-2010 Portal.\n\n"
        "- `GET /api/samples`\n"
        "- `POST /api/audit`\n"
        "- `GET /api/ledger`\n"
        "- `GET /api/download-report/{filename}`"
    )
    status_out = gr.Textbox(label="Engine Status", value="Ready")
    check_btn = gr.Button("Check Engine Health")
    check_btn.click(fn=check_engine_status, inputs=[], outputs=[status_out])


if __name__ == "__main__":
    try:
        port = int(os.environ.get("PORT", 7860))
        print(f"[HF Startup] Launching Gradio (SSR=False) + FastAPI /api/* on 0.0.0.0:{port}...", flush=True)
        launched_app, _, _ = demo.launch(
            server_name="0.0.0.0",
            server_port=port,
            prevent_thread_lock=True,
            ssr_mode=False,
            show_error=True,
        )

        # Attach all FastAPI /api/* routes ahead of Gradio catch-all routes
        gradio_app = launched_app or demo.app
        api_routes = [
            r for r in fastapi_app.routes if getattr(r, "path", "").startswith("/api/")
        ]
        for route in reversed(api_routes):
            gradio_app.router.routes.insert(0, route)

        print(
            f"[HF Startup] Mounted {len(api_routes)} FastAPI routes: "
            f"{[getattr(r, 'path', '') for r in api_routes]}",
            flush=True,
        )

        # EasyOCR checks torch.cuda.is_available() internally (which ZeroGPU stubs as True)
        # and passes pin_memory=True to DataLoader even with gpu=False. Force pin_memory=False
        # so CPU inference inside FastAPI endpoints never calls CUDA pin_memory().
        import torch

        _orig_dl_init = torch.utils.data.DataLoader.__init__

        def _cpu_safe_dl_init(self, *args, **kwargs):
            kwargs["pin_memory"] = False
            return _orig_dl_init(self, *args, **kwargs)

        torch.utils.data.DataLoader.__init__ = _cpu_safe_dl_init

        # Pre-warm EasyOCR weights on startup so first user audit is fast & accurate
        print("[HF Startup] Warming up EasyOCR reader...", flush=True)
        from backend.field_ocr import get_ocr_reader

        reader = get_ocr_reader()
        print(f"[HF Startup] EasyOCR reader ready: {reader is not None}", flush=True)

        demo.block_thread()
    except BaseException as exc:
        print(f"[HF Startup ERROR] {type(exc).__name__}: {exc}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        raise
