"""config: every setting is the absolute path of the path given in .env."""

import importlib
from pathlib import Path

import pytest

from chile_pepper import config


@pytest.mark.parametrize('name', ['RAW_DATA_FILE', 'PROCESSED_DATA_DIR', 'FIGURES_DIR'])
@pytest.mark.parametrize('given', ['storage/some/file', '~/some/file', '/tmp/some/file'])
def test_setting_is_the_absolute_path_of_the_given_path(monkeypatch, name, given):
    monkeypatch.setenv(name, given)
    importlib.reload(config)

    assert getattr(config, name) == config.PROJECT_DIR / Path(given).expanduser()
