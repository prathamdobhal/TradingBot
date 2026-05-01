import logging
import os
from datetime import datetime

def setup_logger(name: str) -> logging.Logger:
    """
    Creates and returns a logger that writes to BOTH:
      1. A log file inside the /logs folder
      2. The terminal (console)
    
    Args:
        name: The name of the logger (usually __name__ from the calling file)
    
    Returns:
        A configured Logger object
    """

    # ── Creating the logs/ directory if it doesn't exist yet ──────────────────
    os.makedirs("logs", exist_ok=True)

    # ── Create a log filename with today's date, e.g. "trading_2025-01-15.log" ──
    log_filename = f"logs/trading_{datetime.now().strftime('%Y-%m-%d')}.log"

    # ── Getting (or creating) a logger with the given name ─────────────────────────
    logger = logging.getLogger(name)

    # Setting the minimum level of messages to capture (DEBUG captures everything)
    logger.setLevel(logging.DEBUG)

    # ── Avoid adding duplicate handlers if this function is called multiple times ──
    if logger.handlers:
        return logger

    # ── Define the format for log messages ───────────────────────────────────
    # Example output: 2025-01-15 10:23:45 | INFO     | client.py | Connected to Binance
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(filename)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # ── FILE HANDLER: writes log messages to the log file ────────────────────
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(logging.DEBUG)          # capture everything in file
    file_handler.setFormatter(formatter)

    # ── CONSOLE HANDLER: prints log messages to the terminal ─────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)         # only show INFO+ in terminal
    console_handler.setFormatter(formatter)

    # ── Attach both handlers to the logger ───────────────────────────────────
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger