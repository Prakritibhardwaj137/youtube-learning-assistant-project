"""
Logging configuration for YouLearn AI.
Provides structured logging to console and file.
"""

import logging
import logging.handlers
from pathlib import Path
import config

def setup_logging() -> logging.Logger:
    """Configure logging for the application."""
    logger = logging.getLogger("youlearn_ai")
    logger.setLevel(getattr(logging, config.LOG_LEVEL))

    if logger.hasHandlers():
        return logger

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, config.LOG_LEVEL))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    file_handler = logging.handlers.RotatingFileHandler(
        config.LOG_FILE, maxBytes=5_000_000, backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger

logger = setup_logging()
