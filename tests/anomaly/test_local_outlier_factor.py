"""LocalOutlierFactor: how much sparser each variety's neighborhood is than its neighbors' neighborhoods."""

import pandas as pd
import pytest

from chile_pepper.anomaly.knn_distance import KnnDistance
from chile_pepper.anomaly.local_outlier_factor import LocalOutlierFactor


def test_varieties_evenly_spread_score_about_1(distances_on_a_line):
    scores = LocalOutlierFactor(neighbors=2).run(distances_on_a_line(0, 1, 2, 3, 4, 5)).get()

    assert scores['score'].tolist() == pytest.approx([1] * 6, abs=0.25)


def test_a_variety_far_from_the_rest_scores_well_above_1(distances_on_a_line):
    scores = LocalOutlierFactor(neighbors=2).run(distances_on_a_line(0, 1, 2, 3, 12)).get()['score']

    assert scores['GBS005'] > 3
    assert scores.idxmax() == 'GBS005'


def test_it_compares_a_variety_with_its_own_neighborhood(distances_on_a_line):
    distances = distances_on_a_line(0, 1, 2, 3, 8, 40, 50, 60, 70)

    lof = LocalOutlierFactor(neighbors=3).run(distances).get()['score']
    knn = KnnDistance(neighbors=3).run(distances).get()['score']

    # 8 is closer to its neighbors than the loose group's varieties are, but sparser than its tight neighbors
    loose = ['GBS006', 'GBS007', 'GBS008', 'GBS009']
    assert knn['GBS005'] < knn[loose].min()
    assert lof['GBS005'] > lof[loose].max()


def test_with_fewer_varieties_than_neighbors_every_other_is_a_neighbor(distances_on_a_line):
    distances = distances_on_a_line(0, 1, 2, 12)

    too_many = LocalOutlierFactor(neighbors=10).run(distances).get()
    all_others = LocalOutlierFactor(neighbors=3).run(distances).get()

    pd.testing.assert_frame_equal(too_many, all_others)


def test_one_row_per_variety_and_one_score_column(distances_on_a_line):
    scores = LocalOutlierFactor(neighbors=2).run(distances_on_a_line(0, 1, 2, 9)).get()

    assert scores.index.name == 'GBS id'
    assert scores.index.tolist() == ['GBS001', 'GBS002', 'GBS003', 'GBS004']
    assert scores.columns.tolist() == ['score']


def test_input_not_modified(distances_on_a_line):
    distances = distances_on_a_line(0, 1, 2, 9)
    original = distances.copy()

    LocalOutlierFactor(neighbors=2).run(distances)

    pd.testing.assert_frame_equal(distances, original)
