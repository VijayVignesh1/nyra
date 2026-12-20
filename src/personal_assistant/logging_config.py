import logging
from pathlib import Path


def setup_logger() -> logging.Logger:
    DATA_DIR = Path.home() / ".local" / "share" / "diary.AI"
    logging.basicConfig(
        filename=DATA_DIR / "personal_assistant.log",
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        force=True
    )

    return logging.getLogger("personal_assistant")