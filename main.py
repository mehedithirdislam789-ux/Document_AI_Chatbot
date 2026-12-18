import os
import sys
import time
import subprocess
import webbrowser
import logging

from pathlib import Path
from urllib.request import urlopen


FROZEN = getattr(sys, "frozen", False)

ROOT = (
    Path(sys.executable).parent
    if FROZEN
    else Path(__file__).resolve().parent
)

PYTHON = (
    ROOT / ".venv" / "Scripts" / "python.exe"
    if FROZEN
    else Path(sys.executable)
)

DATA = Path("D:/Document_AI_Chatbot_Data")

for folder in (
    "Temp",
    "Cache",
    "Cache/huggingface",
    "Cache/torch",
    "Models",
    "Logs"
):

    (DATA / folder).mkdir(
        parents=True,
        exist_ok=True
    )


os.environ["TEMP"] = str(DATA / "Temp")
os.environ["TMP"] = str(DATA / "Temp")

os.environ["HF_HOME"] = str(
    DATA / "Cache/huggingface"
)

os.environ["TORCH_HOME"] = str(
    DATA / "Cache/torch"
)

os.environ["OLLAMA_MODELS"] = str(
    DATA / "Models"
)

os.environ["PYTHONUNBUFFERED"] = "1"


logging.basicConfig(
    filename=str(DATA / "Logs/startup.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)


BACKEND_URL = "http://127.0.0.1:8000"

FRONTEND_URL = "http://127.0.0.1:8501"

processes = []


def is_ready(url):

    try:

        with urlopen(url, timeout=2) as response:

            return response.status == 200

    except Exception:

        return False


def start_service(name, arguments, health_url):

    if is_ready(health_url):

        print(
            f"{name} is already running.",
            flush=True
        )

        return

    print(
        f"Starting {name}...",
        flush=True
    )

    process = subprocess.Popen(
        [str(PYTHON), *arguments],
        cwd=str(ROOT),
        env=os.environ.copy()
    )

    processes.append(process)

    deadline = time.monotonic() + 180

    while time.monotonic() < deadline:

        if process.poll() is not None:

            raise RuntimeError(
                f"{name} stopped with exit code "
                f"{process.returncode}"
            )

        if is_ready(health_url):

            print(
                f"{name} READY",
                flush=True
            )

            return

        time.sleep(1)

    raise RuntimeError(
        f"{name} startup timed out."
    )


def main():

    if not PYTHON.exists():

        raise RuntimeError(
            "Project Python environment not found."
        )

    print("=" * 45)
    print("DOCUMENT AI CHATBOT")
    print("=" * 45)

    start_service(
        "FastAPI Backend",
        [
            "-m",
            "uvicorn",
            "backend.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000"
        ],
        BACKEND_URL + "/health"
    )

    start_service(
        "Streamlit Frontend",
        [
            "-m",
            "streamlit",
            "run",
            "frontend/app.py",
            "--server.address",
            "127.0.0.1",
            "--server.port",
            "8501",
            "--server.headless",
            "true",
            "--browser.gatherUsageStats",
            "false"
        ],
        FRONTEND_URL + "/_stcore/health"
    )

    print("=" * 45)
    print("DOCUMENT AI CHATBOT READY")
    print(FRONTEND_URL)
    print("=" * 45)

    logging.info("Application started.")

    webbrowser.open(FRONTEND_URL)

    while True:

        for process in processes:

            if process.poll() is not None:

                raise RuntimeError(
                    "An application service stopped."
                )

        time.sleep(2)


if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        print("\nApplication closed.")

    except Exception as error:

        print(f"\nSTARTUP ERROR: {error}")

        logging.exception("Application startup failed.")

        sys.exit(1)

    finally:

        for process in reversed(processes):

            if process.poll() is None:

                process.terminate()

                try:

                    process.wait(timeout=10)

                except subprocess.TimeoutExpired:

                    process.kill()
                    process.wait()