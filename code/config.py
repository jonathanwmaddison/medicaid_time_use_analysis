"""
Configuration file for Medicaid time-use analysis
Replicating AEI study with Trump county stratification
"""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
OUTPUT_DIR = PROJECT_ROOT / "output"
TABLES_DIR = OUTPUT_DIR / "tables"
FIGURES_DIR = OUTPUT_DIR / "figures"
LOGS_DIR = PROJECT_ROOT / "logs"

# Ensure directories exist
for dir_path in [RAW_DATA_DIR, PROCESSED_DATA_DIR, TABLES_DIR, FIGURES_DIR, LOGS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Analysis parameters
ANALYSIS_YEARS = [2019, 2021, 2022, 2023]  # Years to pool (per AEI methodology)
AGE_MIN = 19
AGE_MAX = 64
TRUMP_THRESHOLD = 50.0  # Percent of two-party vote to classify as "Pro-Trump"

# Alternative thresholds for sensitivity analysis
TRUMP_THRESHOLDS_SENSITIVITY = [50.0, 52.5, 55.0, 60.0]

# Data URLs
ELECTION_DATA_URL = "https://raw.githubusercontent.com/jaytimm/PresElectionResults/master/data-raw/countypres_2000-2020.csv"

# ATUS activity codes (simplified mapping for key categories)
# Based on BLS ATUS activity coding: https://www.bls.gov/tus/lexiconwex2023.pdf
ACTIVITY_CODES = {
    'tv_movies': range(120303, 120304),  # Watching TV/movies
    'video_games': [120307, 120308],      # Playing games (computer/video)
    'job_search': range(50403, 50405),    # Job search and interviewing
    'housework': list(range(20101, 20200)) + list(range(80701, 80800)),  # Household activities
    'shopping': range(70101, 70200),      # Consumer purchases
    'care_hh': range(30101, 30600),       # Caring for household members
    'care_nonhh': range(30201, 30300),    # Caring for non-household members
}

# Time use variable names
TIME_USE_VARS = {
    'tv_games': 'TV and video games',
    'leisure_all': 'All socializing/relaxing/leisure',
    'job_search': 'Job search',
    'housework_errands': 'Housework and errands',
    'care_others': 'Caring for others',
}

# Expected AEI replication targets (for validation)
AEI_TARGETS = {
    'not_working': {
        'tv_games_hours': 4.2,
        'leisure_all_hours': 6.1,
        'job_search_minutes': 22,
        'care_others_minutes': 28,
        'housework_errands_hours': 4.0,
    },
    'working': {
        'tv_games_hours': 2.7,
        'work_hours': 4.2,
    }
}

# Logging configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
    },
    'handlers': {
        'file': {
            'class': 'logging.FileHandler',
            'filename': str(LOGS_DIR / 'analysis.log'),
            'formatter': 'standard',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
        },
    },
    'root': {
        'handlers': ['file', 'console'],
        'level': 'INFO',
    }
}
