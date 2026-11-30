import os
import subprocess
import sys

from dotenv import load_dotenv

_project_dir = os.path.dirname(os.path.abspath(__file__))

# opentelemetry-instrument reads the OTEL_* settings from the environment when
# it starts, before any app code runs, so .env has to be loaded here and
# inherited by the instrumented child process. uvicorn's --reload is not used:
# the reloader's worker process is not reliably auto-instrumented.
load_dotenv(os.path.join(_project_dir, ".env"))

if __name__ == "__main__":
    sys.exit(subprocess.call(
        [
            "opentelemetry-instrument",
            sys.executable, "-m", "uvicorn", "app:app",
            "--app-dir", "src", "--host", "127.0.0.1", "--port", "8000",
        ],
        cwd=_project_dir,
    ))
