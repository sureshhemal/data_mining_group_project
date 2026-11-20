"""IsolationForest: how quickly random cuts on single SNPs separate each variety from the rest."""

import pandas as pd
import pytest

from chile_pepper.anomaly.isolation_forest import IsolationForest

VARIETIES = [f'GBS{number:03d}' for number in range(1, 9)]


@pytest.fixture
def one_unlike_the_rest() -> pd.DataFrame:
    """Eight varieties at 10 SNPs: the first seven mostly 2, GBS008 all 0."""
    rows = []
    for snp in range(10):
        alike = [2 if (snp + variety) % 4 else 1 for variety in range(7)]
        rows.append([f'SNP{snp}', 'G/A', 1, 100 * snp, *alike, 0])

    return pd.DataFrame(rows, columns=['rs#', 'alleles', 'chrom', 'pos', *VARIETIES])


def test_the_variety_unlike_the_rest_scores_highest(one_unlike_the_rest):
    scores = IsolationForest().run(one_unlike_the_rest).get()['score']

    assert scores.idxmax() == 'GBS008'
    assert scores['GBS008'] > 0.6


def test_scores_are_between_0_and_1(one_unlike_the_rest):
    scores = IsolationForest().run(one_unlike_the_rest).get()['score']

    assert scores.between(0, 1).all()


def test_the_same_seed_gives_the_same_scores(one_unlike_the_rest):
    first = IsolationForest(seed=3).run(one_unlike_the_rest).get()
    second = IsolationForest(seed=3).run(one_unlike_the_rest).get()

    pd.testing.assert_frame_equal(first, second)


def test_another_seed_gives_other_scores(one_unlike_the_rest):
    first = IsolationForest(seed=0).run(one_unlike_the_rest).get()['score']
    second = IsolationForest(seed=1).run(one_unlike_the_rest).get()['score']

    assert not first.equals(second)


def test_one_row_per_variety_and_one_score_column(one_unlike_the_rest):
    scores = IsolationForest().run(one_unlike_the_rest).get()

    assert scores.index.name == 'GBS id'
    assert scores.index.tolist() == VARIETIES
    assert scores.columns.tolist() == ['score']


def test_input_not_modified(one_unlike_the_rest):
    original = one_unlike_the_rest.copy()

    IsolationForest().run(one_unlike_the_rest)

    pd.testing.assert_frame_equal(one_unlike_the_rest, original)
