import sys
import logging
from loguru import logger

# Intercept standard logging messages toward your Loguru sinks
class InterceptHandler(logging.Handler):
    def emit(self, record):
        # Get corresponding Loguru level if it exists
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        # Find caller from where originated the logged message
        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())

def setup_logger(log_file="app.log"):
    # Remove default loguru handler
    logger.remove()
    
    # Add new handlers
    logger.add(sys.stderr, level="INFO")
    logger.add(log_file, rotation="10 MB", level="DEBUG", compression="zip")

    # Configure standard logging to use Loguru
    # This is critical because concurrent.futures (used by asyncio on Windows) uses standard logging
    # And if standard logging is messed up or conflicts, it might cause issues.
    # But the error "AttributeError: module 'logging' has no attribute 'getLogger'" suggests
    # that the 'logging' symbol in some scope is NOT the standard logging module but something else.
    # This often happens if a file is named "logging.py" in the path.
    # Let's check if we have a "logging" package or file that shadows standard library.
    # We have "src/logging/" package. This might be the culprit if we import it as "logging".
    # But here we are inside "src/logging/logger.py".
    pass

def get_logger():
    return logger
