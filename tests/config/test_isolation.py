"""Tests never use the real settings: every path points at a test location."""

from pathlib import Path

from chile_pepper import config


def test_every_setting_points_at_a_test_location(tmp_path_factory):
    test_locations = [config.PROJECT_DIR / 'tests', tmp_path_factory.getbasetemp()]
    settings = {
        name: value
        for name, value in vars(config).items()
        if name.isupper() and isinstance(value, Path) and name != 'PROJECT_DIR'
    }

    outside = {
        name: path
        for name, path in settings.items()
        if not any(path.is_relative_to(location) for location in test_locations)
    }

    assert settings, 'no settings found in config'
    assert not outside, f'set these in tests/conftest.py, test_environment: {outside}'
