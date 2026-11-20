"""RelativeCentroidDistance: each variety's distance to its cluster's centroid, over the cluster's median distance."""

import pandas as pd
import pytest

from chile_pepper.anomaly.relative_centroid_distance import RelativeCentroidDistance


def clusters_of(*numbers: int) -> pd.Series:
    varieties = pd.Index([f'GBS{number:03d}' for number in range(1, len(numbers) + 1)], name='GBS id')

    return pd.Series(numbers, index=varieties)


def test_the_distance_to_the_centroid_over_the_clusters_median(points):
    coordinates = points((0, 0), (1, 0), (2, 0), (9, 0))

    scores = RelativeCentroidDistance(clusters_of(1, 1, 1, 1)).run(coordinates).get()

    # the centroid is at 3; distances 3, 2, 1 and 6, with a median of 2.5
    assert scores['score'].tolist() == pytest.approx([1.2, 0.8, 0.4, 2.4])


def test_each_variety_is_measured_against_its_own_cluster(points):
    coordinates = points((0, 0), (2, 0), (100, 0), (104, 0), (100, 5))

    scores = RelativeCentroidDistance(clusters_of(1, 1, 2, 2, 2)).run(coordinates).get()

    assert scores.loc[['GBS001', 'GBS002'], 'score'].tolist() == pytest.approx([1, 1])
    assert scores.loc['GBS005', 'score'] > 1


def test_a_loose_cluster_scores_the_same_as_a_tight_one_of_the_same_shape(points):
    tight = [(0, 0), (1, 0), (2, 0), (9, 0)]
    loose = [(100 + 10 * x, 10 * y) for x, y in tight]

    scores = RelativeCentroidDistance(clusters_of(1, 1, 1, 1, 2, 2, 2, 2)).run(points(*tight, *loose)).get()

    assert scores['score'].iloc[:4].tolist() == pytest.approx(scores['score'].iloc[4:].tolist())


def test_a_cluster_of_one_variety_scores_0(points):
    scores = RelativeCentroidDistance(clusters_of(1, 1, 2)).run(points((0, 0), (2, 0), (50, 50))).get()

    assert scores.loc['GBS003', 'score'] == 0


def test_clusters_are_matched_to_the_points_by_gbs_id(points):
    coordinates = points((0, 0), (1, 0), (50, 0), (52, 0))
    clusters = clusters_of(1, 1, 2, 2)

    in_order = RelativeCentroidDistance(clusters).run(coordinates).get()
    reversed_clusters = RelativeCentroidDistance(clusters.iloc[::-1]).run(coordinates).get()

    pd.testing.assert_frame_equal(in_order, reversed_clusters)


def test_one_row_per_variety_and_one_score_column(points):
    scores = RelativeCentroidDistance(clusters_of(1, 1, 2)).run(points((0, 0), (1, 0), (5, 5))).get()

    assert scores.index.name == 'GBS id'
    assert scores.index.tolist() == ['GBS001', 'GBS002', 'GBS003']
    assert scores.columns.tolist() == ['score']


def test_input_not_modified(points):
    coordinates = points((0, 0), (1, 0), (2, 0), (9, 0))
    clusters = clusters_of(1, 1, 1, 1)
    original_coordinates, original_clusters = coordinates.copy(), clusters.copy()

    RelativeCentroidDistance(clusters).run(coordinates)

    pd.testing.assert_frame_equal(coordinates, original_coordinates)
    pd.testing.assert_series_equal(clusters, original_clusters)
