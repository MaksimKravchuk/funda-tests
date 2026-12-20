"""Loguru logging setup."""

import sys

from loguru import logger


def configure_logging(level: str = "INFO") -> None:
    """Configure a single concise stderr sink for test execution logs."""
    logger.remove()
    logger.add(
        sys.stderr,
        level=level.upper(),
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level: <7}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan> - "
            "<level>{message}</level>"
        ),
    )
