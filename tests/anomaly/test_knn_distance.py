"""KnnDistance: each variety's distance to its k-th nearest neighbor."""

import pandas as pd
import pytest

from chile_pepper.anomaly.knn_distance import KnnDistance


def test_the_distance_to_the_kth_nearest_neighbor(distances_on_a_line):
    scores = KnnDistance(neighbors=2).run(distances_on_a_line(0, 1, 2, 10)).get()

    # 2nd nearest: 0 → 2, 1 → 1, 2 → 2, 10 → 2
    assert scores['score'].tolist() == pytest.approx([2 / 20, 1 / 20, 2 / 20, 9 / 20])


def test_a_variety_is_not_its_own_neighbor(distances_on_a_line):
    scores = KnnDistance(neighbors=1).run(distances_on_a_line(0, 3, 10)).get()

    assert scores['score'].tolist() == pytest.approx([3 / 20, 3 / 20, 7 / 20])


def test_a_distinct_pair_hides_with_1_neighbor_and_shows_with_2(distances_on_a_line):
    distances = distances_on_a_line(0, 1, 2, 3, 15, 16)

    one = KnnDistance(neighbors=1).run(distances).get()['score']
    two = KnnDistance(neighbors=2).run(distances).get()['score']

    assert one['GBS005'] == pytest.approx(one['GBS001'])
    assert two['GBS005'] > two.drop(['GBS005', 'GBS006']).max()


def test_with_fewer_varieties_than_neighbors_the_farthest_other_is_used(distances_on_a_line):
    scores = KnnDistance(neighbors=5).run(distances_on_a_line(0, 1, 4)).get()

    assert scores['score'].tolist() == pytest.approx([4 / 20, 3 / 20, 4 / 20])


def test_one_row_per_variety_and_one_score_column(distances_on_a_line):
    scores = KnnDistance(neighbors=1).run(distances_on_a_line(0, 1, 4)).get()

    assert scores.index.name == 'GBS id'
    assert scores.index.tolist() == ['GBS001', 'GBS002', 'GBS003']
    assert scores.columns.tolist() == ['score']


def test_input_not_modified(distances_on_a_line):
    distances = distances_on_a_line(0, 1, 2, 10)
    original = distances.copy()

    KnnDistance(neighbors=2).run(distances)

    pd.testing.assert_frame_equal(distances, original)
