import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import sys

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
LOG_LEVEL = logging.INFO
LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "performance_test.log"
MAX_BYTES = 5 * 1024 * 1024  # 5 MB
BACKUP_COUNT = 3

# Keep track of configured loggers
_configured_loggers = set()


class LoggerFactory:
    """Factory for creating and configuring loggers."""

    LOG_FORMAT = LOG_FORMAT
    LOG_LEVEL = LOG_LEVEL
    LOG_DIR = LOG_DIR
    LOG_FILE = LOG_FILE
    MAX_BYTES = MAX_BYTES
    BACKUP_COUNT = BACKUP_COUNT

    @classmethod
    def get_logger(cls, name: str | None = None) -> logging.Logger:
        logger = logging.getLogger(name)
        logger_id = name or "root"

        if logger_id not in _configured_loggers:
            cls.LOG_DIR.mkdir(parents=True, exist_ok=True)
            file_handler = RotatingFileHandler(
                str(cls.LOG_FILE), maxBytes=cls.MAX_BYTES, backupCount=cls.BACKUP_COUNT
            )
            file_handler.setFormatter(logging.Formatter(cls.LOG_FORMAT))
            file_handler.setLevel(cls.LOG_LEVEL)
            logger.addHandler(file_handler)

            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(logging.Formatter(cls.LOG_FORMAT))
            console_handler.setLevel(logging.ERROR)
            logger.addHandler(console_handler)

            logger.setLevel(cls.LOG_LEVEL)
            logger.propagate = False
            _configured_loggers.add(logger_id)
        return logger
