import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

APP_NAME = "Production AI Assistant"

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

MODEL_NAME = os.getenv(
    "MODEL_NAME",
    "qwen2.5:0.5b"
)

DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"

DATABASE_PATH = DATA_DIR / "assistant.db"

DATA_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)
