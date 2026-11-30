import os
import subprocess
import sys

from dotenv import load_dotenv

_project_dir = os.path.dirname(os.path.abspath(__file__))

# opentelemetry-instrument reads the OTEL_* settings from the environment when
# it starts, before any app code runs, so .env has to be loaded here and
# inherited by the instrumented child process.
load_dotenv(os.path.join(_project_dir, ".env"))

if __name__ == "__main__":
    host = os.getenv("MCP_HOST", "127.0.0.1")
    port = os.getenv("MCP_PORT", "3001")
    print(f"Starting MCP server on http://{host}:{port}")

    sys.exit(subprocess.call(
        [
            "opentelemetry-instrument",
            sys.executable, "-m", "uvicorn", "app:asgi_app",
            "--app-dir", "src", "--host", host, "--port", port,
        ],
        cwd=_project_dir,
    ))
