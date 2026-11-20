"""Fixtures shared by every test."""

import importlib
from pathlib import Path

import pandas as pd
import pytest

from chile_pepper import config

FIXTURES_DIR = Path(__file__).parent / 'fixtures'


@pytest.fixture(autouse=True)
def test_environment(monkeypatch, tmp_path):
    """Point every setting at test locations, so no test reads or writes the real storage/.

    Environment variables win over .env, so the real .env is never used here. After the
    test, the real settings are put back.
    """
    monkeypatch.setenv('RAW_DATA_FILE', str(FIXTURES_DIR / 'dataset.xlsx'))
    monkeypatch.setenv('PROCESSED_DATA_DIR', str(tmp_path / 'processed'))
    monkeypatch.setenv('FIGURES_DIR', str(tmp_path / 'figures'))
    importlib.reload(config)
    yield
    monkeypatch.undo()
    importlib.reload(config)


@pytest.fixture
def ibs_on_a_line():
    """Makes IBS for varieties placed on a line: the farther apart two are, the less similar."""

    def ibs(*positions: int) -> pd.DataFrame:
        varieties = [f'GBS{number:03d}' for number in range(1, len(positions) + 1)]
        distances = [[abs(first - second) / 20 for second in positions] for first in positions]

        return 1 - pd.DataFrame(distances, index=pd.Index(varieties, name='GBS id'), columns=varieties)

    return ibs
