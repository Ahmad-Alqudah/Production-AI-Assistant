import json
import logging
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler

from app.core.config import LOGS_DIR


class JsonFormatter(logging.Formatter):

    def format(self, record):
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "event": record.getMessage(),
        }

        if hasattr(record, "details"):
            payload.update(record.details)

        return json.dumps(payload, ensure_ascii=False)


def setup_logger():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("production_ai_assistant")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        handler = RotatingFileHandler(
            LOGS_DIR / "assistant.jsonl",
            maxBytes=2_000_000,
            backupCount=3,
            encoding="utf-8",
        )

        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)

    return logger
