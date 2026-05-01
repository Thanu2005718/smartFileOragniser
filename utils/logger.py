# utils/logger.py
import sys
from pathlib import Path
from loguru import logger

def setup_logger(log_file: str = "organizer.log", level: str = "INFO"):
    """Setup loguru logger with file and console output."""
    
    # Remove default logger
    logger.remove()

    # Console logger - colored output
    logger.add(
        sys.stdout,
        colorize=True,
        level=level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
               "<level>{level: <8}</level> | "
               "<cyan>{name}</cyan>:<cyan>{line}</cyan> | "
               "<level>{message}</level>"
    )

    # File logger - detailed logs
    logger.add(
        log_file,
        rotation="10 MB",      # New file when size exceeds 10MB
        retention="30 days",   # Keep logs for 30 days
        compression="zip",     # Compress old logs
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | "
               "{level: <8} | "
               "{name}:{line} | "
               "{message}"
    )

    logger.info("Logger initialized successfully!")
    return logger

def get_logger():
    """Get the configured logger instance."""
    return logger