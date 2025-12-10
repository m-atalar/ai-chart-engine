"""
AI Chart Engine - Configuration Settings
"""

import os
from pathlib import Path

# Base Directories
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
CHARTS_DIR = OUTPUT_DIR / "charts"
TEMP_DATA_DIR = OUTPUT_DIR / "temp_data"
R_SCRIPTS_DIR = OUTPUT_DIR / "r_scripts"

# Create directories if they don't exist
for directory in [OUTPUT_DIR, CHARTS_DIR, TEMP_DATA_DIR, R_SCRIPTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# R Configuration
R_EXECUTABLE = "Rscript"  # Default, will be auto-detected
R_TIMEOUT = 60  # seconds

# R Common Locations (for auto-detection on Windows)
R_COMMON_PATHS_WINDOWS = [
    r"C:\Program Files\R\R-*\bin\Rscript.exe",
    r"C:\Program Files (x86)\R\R-*\bin\Rscript.exe",
]

# Data Limits (User Preferences)
MAX_ROWS_FOR_PROCESSING = 10000  # User preference: limit large datasets
MAX_CHARTS_TO_GENERATE = 10      # User preference: maximum charts to display

# Chart Configuration
DEFAULT_WIDTH = 10
DEFAULT_HEIGHT = 6
DEFAULT_DPI = 150

# Chart Color Palette
MAIN_COLOR = "#69b3a2"
SECONDARY_COLOR = "#404080"

# Supported File Types
SUPPORTED_FILE_TYPES = ["csv", "xlsx", "xls"]

# Encoding options for CSV files
CSV_ENCODINGS = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-9']
