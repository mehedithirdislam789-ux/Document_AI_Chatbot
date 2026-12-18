import os
import sys
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = (
    Path(sys.executable).parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parents[2]
)

load_dotenv(BASE_DIR / ".env", encoding="utf-8-sig")

DATA_ROOT = Path(
    os.getenv(
        "DATA_ROOT",
        "D:/Document_AI_Chatbot_Data"
    )
)

if DATA_ROOT.drive.upper() != "D:":
    raise ValueError("Application data must remain on D drive.")

DATABASE_DIR = DATA_ROOT / "Database"
DOCUMENTS_DIR = DATA_ROOT / "Documents"
VECTOR_DB_DIR = DATA_ROOT / "VectorDB"
MODELS_DIR = DATA_ROOT / "Models"
LOGS_DIR = DATA_ROOT / "Logs"
TEMP_DIR = DATA_ROOT / "Temp"
CACHE_DIR = DATA_ROOT / "Cache"

for directory in (
    DATABASE_DIR,
    DOCUMENTS_DIR,
    VECTOR_DB_DIR,
    MODELS_DIR,
    LOGS_DIR,
    TEMP_DIR,
    CACHE_DIR / "pip",
    CACHE_DIR / "huggingface",
    CACHE_DIR / "torch"
):
    directory.mkdir(parents=True, exist_ok=True)

os.environ["TEMP"] = str(TEMP_DIR)
os.environ["TMP"] = str(TEMP_DIR)
os.environ["PIP_CACHE_DIR"] = str(CACHE_DIR / "pip")
os.environ["HF_HOME"] = str(CACHE_DIR / "huggingface")
os.environ["TORCH_HOME"] = str(CACHE_DIR / "torch")
os.environ["OLLAMA_MODELS"] = str(MODELS_DIR)

DATABASE_PATH = DATABASE_DIR / "document_ai.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434"
)

AI_MODEL = os.getenv(
    "AI_MODEL",
    "qwen2.5:3b"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "intfloat/multilingual-e5-small"
)

TESSERACT_CMD = os.getenv(
    "TESSERACT_CMD",
    "D:/Program Files/Tesseract-OCR/tesseract.exe"
)

MAX_BYTES = 25 * 1024 * 1024