"""Fixtures shared by the clustering tests."""

import pandas as pd
import pytest


@pytest.fixture
def ibs_on_a_line():
    """Makes IBS for varieties placed on a line: the farther apart two are, the less similar."""

    def ibs(*positions: int) -> pd.DataFrame:
        varieties = [f'GBS{number:03d}' for number in range(1, len(positions) + 1)]
        distances = [[abs(first - second) / 20 for second in positions] for first in positions]

        return 1 - pd.DataFrame(distances, index=pd.Index(varieties, name='GBS id'), columns=varieties)

    return ibs
