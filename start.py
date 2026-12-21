"""Start both local services using the current Python environment."""
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError

root = Path(__file__).resolve().parent
server = subprocess.Popen([sys.executable, "-m", "uvicorn", "api:app", "--port", "8000"], cwd=root)
try:
    for _ in range(60):
        if server.poll() is not None:
            raise SystemExit("FastAPI failed to start. Check port 8000.")
        try:
            with urlopen("http://127.0.0.1:8000/health", timeout=1) as r:
                if r.status == 200:
                    break
        except URLError:
            time.sleep(0.5)
    else:
        raise SystemExit("FastAPI timeout")
    print("DocLens: http://127.0.0.1:8501", flush=True)
    subprocess.run([sys.executable, "-m", "streamlit", "run", "ui.py",
                    "--server.showEmailPrompt=false", "--server.port=8501",
                    "--global.developmentMode=false", "--server.address=127.0.0.1", "--browser.gatherUsageStats=false",
                    "--server.maxUploadSize=10"], cwd=root, check=True)
finally:
    server.terminate()
    server.wait()

