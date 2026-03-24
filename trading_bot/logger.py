"""Logging configuration for the trading bot."""

import logging
import sys


def get_logger(name: str = "trading_bot") -> logging.Logger:
    """Return a consistently configured logger.

    Args:
        name: Logger name (defaults to "trading_bot").

    Returns:
        A :class:`logging.Logger` instance with a stdout handler.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger
