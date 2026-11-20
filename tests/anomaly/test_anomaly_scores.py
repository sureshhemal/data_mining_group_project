"""AnomalyScores: every method's scores in one table."""

import pandas as pd

from chile_pepper import config
from chile_pepper.anomaly.anomaly_scores import AnomalyScores

VARIETIES = pd.Index(['GBS001', 'GBS002', 'GBS003'], name='GBS id')


def scored(*scores: float) -> pd.DataFrame:
    return pd.DataFrame({'score': scores}, index=VARIETIES)


def test_one_row_per_variety_and_one_column_per_method():
    scores = AnomalyScores().run({'first': scored(1, 2, 3), 'second': scored(0.5, 0.4, 0.9)}).get()

    assert scores.index.name == 'GBS id'
    assert scores.index.tolist() == ['GBS001', 'GBS002', 'GBS003']
    assert scores.to_dict() == {
        'first': {'GBS001': 1, 'GBS002': 2, 'GBS003': 3},
        'second': {'GBS001': 0.5, 'GBS002': 0.4, 'GBS003': 0.9},
    }


def test_scores_are_matched_by_gbs_id():
    scores = AnomalyScores().run({'first': scored(1, 2, 3), 'second': scored(1, 2, 3).iloc[::-1]}).get()

    assert scores['first'].tolist() == scores['second'].tolist()


def test_saved_with_the_gbs_id_as_the_first_column():
    AnomalyScores().run({'first': scored(1, 2, 3)}).save()

    lines = (config.PROCESSED_DATA_DIR / 'anomaly_scores.csv').read_text(encoding='utf-8-sig').splitlines()
    assert lines[:2] == ['GBS id,first', 'GBS001,1']
