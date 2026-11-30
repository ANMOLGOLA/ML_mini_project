"""Launcher for National Cheque Truncation & Forensic Audit Portal.
Starts the FastAPI server on port 8000 and opens the browser.
"""

import sys
import webbrowser
import time
from pathlib import Path
import uvicorn

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

def main():
    print("=" * 75)
    print(" 🏛️  GOVERNMENT OF INDIA & RESERVE BANK OF INDIA (CTS-2010 DIVISION)")
    print(" National Cheque Truncation & Forensic Audit Portal")
    print("=" * 75)
    print(" Port: http://localhost:8000")
    print(" Documentation: http://localhost:8000/docs")
    print(" Status: Operational & Ready")
    print("=" * 75)

    # Open browser shortly after server boots
    try:
        import threading
        def open_browser():
            time.sleep(1.2)
            webbrowser.open("http://localhost:8000")
        threading.Thread(target=open_browser, daemon=True).start()
    except Exception:
        pass

    uvicorn.run("backend.api:app", host="127.0.0.1", port=8000, log_level="info")

if __name__ == "__main__":
    main()
