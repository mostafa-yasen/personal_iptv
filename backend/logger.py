import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Create logs directory if it doesn't exist
LOGS_DIR = Path(__file__).parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)

# Define log files
REQUEST_LOG_FILE = LOGS_DIR / "requests.log"
APP_LOG_FILE = LOGS_DIR / "app.log"

# Create formatters
detailed_formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

simple_formatter = logging.Formatter(
    '%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Request logger (for middleware)
request_logger = logging.getLogger("iptv.requests")
request_logger.setLevel(logging.INFO)
request_handler = RotatingFileHandler(
    REQUEST_LOG_FILE, 
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
request_handler.setFormatter(simple_formatter)
request_logger.addHandler(request_handler)

# Application logger (for general app logs)
app_logger = logging.getLogger("iptv.app")
app_logger.setLevel(logging.DEBUG)
app_handler = RotatingFileHandler(
    APP_LOG_FILE,
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
app_handler.setFormatter(detailed_formatter)
app_logger.addHandler(app_handler)

# Also log to console for development
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(detailed_formatter)
app_logger.addHandler(console_handler)

# Xtream API logger
xtream_logger = logging.getLogger("iptv.xtream")
xtream_logger.setLevel(logging.DEBUG)
xtream_handler = RotatingFileHandler(
    LOGS_DIR / "xtream.log",
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
xtream_handler.setFormatter(detailed_formatter)
xtream_logger.addHandler(xtream_handler)
xtream_logger.addHandler(console_handler)


def get_logger(name: str = "iptv.app") -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(name)
