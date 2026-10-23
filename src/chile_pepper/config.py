"""Settings, read once from the environment (and from .env if there is one)."""

import os
from pathlib import Path

from dotenv import load_dotenv

# the chile_pepper folder, wherever the code is run from (notebooks run from notebooks/)
PROJECT_DIR = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_DIR / '.env')


def _path(name: str, default: str) -> Path:
    """A path setting, with ~ expanded and a relative path taken from the project folder."""
    value = os.getenv(name, '').strip() or default
    path = Path(value).expanduser()
    return path if path.is_absolute() else PROJECT_DIR / path


# the NMSU dataset
RAW_DATA_FILE = _path('RAW_DATA_FILE', 'storage/data/raw/Supplementary_file_Revised.xlsx')

# where the cleaned data files are written
PROCESSED_DATA_DIR = _path('PROCESSED_DATA_DIR', 'storage/data/processed')

# where the notebooks save their charts
FIGURES_DIR = _path('FIGURES_DIR', 'storage/output/figures')
