"""
Configuration file for AI-Powered Data Quality Monitor
"""
import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

# Great Expectations Configuration
GE_DATA_CONTEXT_ROOT_DIR = "great_expectations"

# Report Configuration
REPORT_OUTPUT_DIR = "reports"
REPORT_FILENAME = "data_quality_report.md"

# Data Quality Thresholds
MISSING_VALUE_THRESHOLD = 0.1  # 10% missing values is considered an issue
OUTLIER_Z_SCORE = 3.0  # Z-score threshold for outlier detection
DUPLICATE_THRESHOLD = 0.05  # 5% duplicates is considered an issue

# Visualization Configuration
FIGURE_SIZE = (12, 6)
DPI = 100

