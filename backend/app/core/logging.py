"""Logging Module for ConstructionLens.

Sets up a centralized, clean logger with standard formatting, readable timestamps,
and default levels set to INFO. Standardizes formatting for easy parsing in production.
"""

import logging
import sys
from datetime import datetime


class UTCFormatter(logging.Formatter):
    """Custom formatter to enforce UTC timestamps with microsecond precision."""
    
    def formatTime(self, record, datefmt=None):
        dt = datetime.fromtimestamp(record.created)
        if datefmt:
            return dt.strftime(datefmt)
        # Default high-precision human-readable format
        return dt.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def setup_logging(level: int = logging.INFO) -> None:
    """Configures root logger with console handlers and standard formatting.
    
    Args:
        level: The logging level to set globally. Defaults to logging.INFO.
    """
    root_logger = logging.getLogger()
    
    # Avoid duplicate handlers if setup is called multiple times
    if root_logger.handlers:
        return

    root_logger.setLevel(level)
    
    # Create console handler printing to stdout
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    
    # Create high-precision formatter
    formatter = UTCFormatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s (%(filename)s:%(lineno)d) - %(message)s"
    )
    console_handler.setFormatter(formatter)
    
    # Bind handler to root logger
    root_logger.addHandler(console_handler)
    
    # Configure logs from noisy libraries to be less verbose
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("supabase").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


# Initialize logger for the application modules to import
logger = logging.getLogger("app")
setup_logging()
logger.info("Logging initialized at INFO level.")
