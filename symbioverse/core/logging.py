import logging
import re
from typing import Pattern

from symbioverse.core.config import Settings


class RedactingFilter(logging.Filter):
    """Best-effort redaction for high-risk patterns in logs."""

    def __init__(self) -> None:
        super().__init__()
        self.patterns: list[Pattern[str]] = [
            re.compile(r"[\w\.-]+@[\w\.-]+\.\w+"),
            re.compile(r"\b\d{8,}\b"),
            re.compile(r"(?:token|password|secret)\s*[:=]\s*\S+", re.IGNORECASE),
        ]

    def filter(self, record: logging.LogRecord) -> bool:
        msg = str(record.getMessage())
        for pattern in self.patterns:
            msg = pattern.sub("[REDACTED]", msg)
        record.msg = msg
        record.args = ()
        return True


def setup_logging(settings: Settings) -> logging.Logger:
    logger = logging.getLogger("symbioverse")
    logger.setLevel(settings.log_level.upper())

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        if settings.redact_logs:
            handler.addFilter(RedactingFilter())
        logger.addHandler(handler)

    return logger
