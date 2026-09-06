import logging
import sys
import os

# Ensure the logs directory exists at the root of the project
os.makedirs("logs", exist_ok=True)

# Create a centralized logger for the application
logger = logging.getLogger("id_generator")
logger.setLevel(logging.DEBUG)

# Define a professional log format including timestamps
formatter = logging.Formatter(
    fmt="%(asctime)s | %(levelname)-8s | %(module)s:%(lineno)d | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# 1. Console Handler: Prints INFO, WARNING, ERROR, CRITICAL to the terminal
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# 2. File Handler: Saves DEBUG and above to a persistent log file
file_handler = logging.FileHandler("logs/server.log", encoding="utf-8")
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

# Prevent adding multiple handlers if the module is re-imported
if not logger.handlers:
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
