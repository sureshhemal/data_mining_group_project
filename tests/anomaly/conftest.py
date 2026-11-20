"""Fixtures shared by the anomaly tests."""

import pandas as pd
import pytest


@pytest.fixture
def distances_on_a_line(ibs_on_a_line):
    """Makes the distances 1 - IBS for varieties placed on a line."""

    def distances(*positions: int) -> pd.DataFrame:
        return 1 - ibs_on_a_line(*positions)

    return distances


@pytest.fixture
def points():
    """Makes PCA coordinates: one row per variety, its position on PC1 and PC2."""

    def coordinates(*positions: tuple[float, float]) -> pd.DataFrame:
        varieties = pd.Index([f'GBS{number:03d}' for number in range(1, len(positions) + 1)], name='GBS id')

        return pd.DataFrame(positions, index=varieties, columns=['PC1', 'PC2'])

    return coordinates
