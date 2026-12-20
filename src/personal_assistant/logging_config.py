import logging
from pathlib import Path
import os


def setup_logger() -> logging.Logger:
    DATA_DIR = Path.home() / ".local" / "share" / "diary.AI"
    os.makedirs(DATA_DIR, exist_ok=True)
    logging.basicConfig(
        filename=DATA_DIR / "personal_assistant.log",
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        force=True
    )

    return logging.getLogger("personal_assistant")