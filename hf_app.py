"""Hugging Face Spaces entrypoint launching FastAPI backend on port 7860.
Supports both CPU Basic and ZeroGPU Space hardware.
"""

import os
import sys
import traceback
from pathlib import Path

# ZeroGPU requires `import spaces` before torch/ML imports and at least one @spaces.GPU function
try:
    import spaces

    @spaces.GPU
    def _zerogpu_health_probe() -> str:
        return "ready"
except ImportError:
    spaces = None  # Running on CPU Basic or local environment

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def main() -> None:
    # 1. Ensure synthetic CTS-2010 sample images exist in container environment
    sample_check = PROJECT_ROOT / "data_synthetic" / "CHK_0001_clean.png"
    if not sample_check.exists():
        print("[HF Startup] Generating synthetic CTS-2010 sample dataset...", flush=True)
        from backend.data_generator import build_full_dataset

        build_full_dataset(num_clean=30, output_dir=str(PROJECT_ROOT / "data_synthetic"))
        print("[HF Startup] Synthetic dataset ready.", flush=True)

    # 2. Import FastAPI app directly
    print("[HF Startup] Importing FastAPI backend...", flush=True)
    import uvicorn
    from backend.api import app as fastapi_app

    # 3. Start Uvicorn on Hugging Face Spaces port (7860)
    port = int(os.environ.get("PORT", 7860))
    print(f"[HF Startup] Launching Uvicorn on 0.0.0.0:{port}...", flush=True)
    uvicorn.run(fastapi_app, host="0.0.0.0", port=port, log_level="info")


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:
        print(f"[HF Startup ERROR] {type(exc).__name__}: {exc}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        raise
