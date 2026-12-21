"""Loguru logging setup."""

import sys

from loguru import logger

from helpers.redact import redact_text


def configure_logging(level: str = "INFO") -> None:
    """Configure a single concise stderr sink for test execution logs."""
    stream = sys.stderr

    def write_redacted(message: str) -> None:
        stream.write(redact_text(message))

    logger.remove()
    logger.add(
        write_redacted,
        colorize=stream.isatty(),
        level=level.upper(),
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level: <7}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan> - "
            "<level>{message}</level>"
        ),
    )
