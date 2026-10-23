"""SilhouetteScores: how well each method's clusters fit, for each K, on the distances 1 - IBS."""

import pandas as pd
import pytest

from chile_pepper import config
from chile_pepper.relatedness.clustering.clusters import Clusters
from chile_pepper.relatedness.clustering.silhouette_scores import SilhouetteScores

VARIETIES = pd.Index(['GBS001', 'GBS002', 'GBS003', 'GBS004'], name='GBS id')


def table(k: int, *numbers: int) -> pd.DataFrame:
    return pd.DataFrame({f'K={k}': list(numbers)}, index=VARIETIES)


def one(method: str, k: int, clusters: pd.DataFrame) -> Clusters:
    collection = Clusters()
    collection.add(method, k, clusters)

    return collection


def test_the_average_of_each_varietys_silhouette(ibs_on_a_line):
    ibs = ibs_on_a_line(1, 2, 8, 9)

    scores = SilhouetteScores().run(ibs, one('method', 2, table(2, 1, 1, 2, 2))).get()

    # distances 1 - IBS: 0.05 within each cluster; GBS001 is 0.35 and 0.40 from the other cluster
    each = {
        'GBS001': (0.375 - 0.05) / 0.375,
        'GBS002': (0.325 - 0.05) / 0.325,
        'GBS003': (0.325 - 0.05) / 0.325,
        'GBS004': (0.375 - 0.05) / 0.375,
    }
    assert scores.loc[2, 'method'] == pytest.approx(sum(each.values()) / 4)


def test_clusters_that_mix_far_varieties_score_lower(ibs_on_a_line):
    clusters = Clusters()
    clusters.add('close together', 2, table(2, 1, 1, 2, 2))
    clusters.add('far apart', 2, table(2, 1, 2, 1, 2))

    scores = SilhouetteScores().run(ibs_on_a_line(1, 2, 8, 9), clusters).get()

    assert scores.loc[2, 'close together'] > 0 > scores.loc[2, 'far apart']


def test_one_row_per_k_and_one_column_per_method(ibs_on_a_line):
    clusters = Clusters()
    for k in (2, 3):
        clusters.add('first', k, table(k, 1, 1, 2, k))
        clusters.add('second', k, table(k, 1, 2, 2, k))

    scores = SilhouetteScores().run(ibs_on_a_line(1, 2, 8, 9), clusters).get()

    assert scores.index.name == 'K'
    assert scores.index.tolist() == [2, 3]
    assert scores.columns.tolist() == ['first', 'second']


def test_clusters_are_matched_to_the_ibs_matrix_by_gbs_id(ibs_on_a_line):
    in_order = table(2, 1, 1, 2, 2)
    clusters = Clusters()
    clusters.add('in order', 2, in_order)
    clusters.add('reversed', 2, in_order.iloc[::-1])

    scores = SilhouetteScores().run(ibs_on_a_line(1, 2, 8, 9), clusters).get()

    assert scores.loc[2, 'in order'] == pytest.approx(scores.loc[2, 'reversed'])


def test_input_not_modified(ibs_on_a_line):
    ibs = ibs_on_a_line(1, 2, 8, 9)
    given = table(2, 1, 1, 2, 2)
    original_ibs, original_given = ibs.copy(), given.copy()

    SilhouetteScores().run(ibs, one('method', 2, given))

    pd.testing.assert_frame_equal(ibs, original_ibs)
    pd.testing.assert_frame_equal(given, original_given)


def test_saved_with_k_as_the_first_column(ibs_on_a_line):
    SilhouetteScores().run(ibs_on_a_line(1, 2, 8, 9), one('method', 2, table(2, 1, 1, 2, 2))).save()

    lines = (config.PROCESSED_DATA_DIR / 'silhouette_scores.csv').read_text(encoding='utf-8-sig').splitlines()
    assert lines[0] == 'K,method'
    assert lines[1].startswith('2,0.8')
