# app/core/logger.py
import logging
import json
import os
from pathlib import Path
from logging.handlers import RotatingFileHandler
from contextvars import ContextVar
import time

# ---- config ----
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE_TEXT = LOG_DIR / "app.log"
LOG_FILE_JSON = LOG_DIR / "app.json"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# request-scoped context
log_context: ContextVar[dict] = ContextVar("log_context", default={})

_CONFIGURED = False

class ContextAwareJsonFormatter(logging.Formatter):
    def format(self, record):
        context = log_context.get()
        log_record = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(record.created)),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "process": record.process,
            "thread": record.threadName,
            "file": record.pathname,
            "line": record.lineno,
            **context
        }
        return json.dumps(log_record)

class ContextAwareTextFormatter(logging.Formatter):
    def format(self, record):
        context = log_context.get()
        context_str = " ".join(f"{k}={v}" for k, v in context.items())
        base = super().format(record)
        return f"{base} {context_str}".rstrip()

def configure_logging() -> None:
    """
    Configure the *root* app logger exactly once.
    Child loggers under 'app.*' will propagate to it and won't add their own handlers.
    This prevents duplicate lines.
    """
    global _CONFIGURED
    if _CONFIGURED:
        return

    root = logging.getLogger("app")
    root.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
    root.propagate = False  # do not bubble into uvicorn/root

    # handlers (text console + text file + json file)
    text_fmt = ContextAwareTextFormatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s | PID:%(process)d | Thread:%(threadName)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    json_fmt = ContextAwareJsonFormatter()

    console = logging.StreamHandler()
    console.setFormatter(text_fmt)

    file_text = RotatingFileHandler(LOG_FILE_TEXT, maxBytes=10_000_000, backupCount=10, encoding="utf-8")
    file_text.setFormatter(text_fmt)

    file_json = RotatingFileHandler(LOG_FILE_JSON, maxBytes=10_000_000, backupCount=10, encoding="utf-8")
    file_json.setFormatter(json_fmt)

    root.addHandler(console)
    root.addHandler(file_text)
    root.addHandler(file_json)

    # leave uvicorn loggers alone
    logging.getLogger("uvicorn").propagate = True
    logging.getLogger("uvicorn.error").propagate = True
    logging.getLogger("uvicorn.access").propagate = True

    _CONFIGURED = True

def get_logger(name: str = "app") -> logging.Logger:
    """
    Child loggers under 'app.*' do not attach handlers (so no duplicates).
    They propagate to 'app' logger configured above.
    """
    logger = logging.getLogger(name)
    # Do not add handlers here for children; rely on root 'app' logger
    return logger

def set_log_context(**kwargs):
    log_context.set(kwargs)

def clear_log_context():
    log_context.set({})
