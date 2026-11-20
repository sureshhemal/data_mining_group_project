"""AnomalyMethod and VOTERS: the methods' names, and which of them vote."""

from chile_pepper.anomaly.anomaly_method import VOTERS, AnomalyMethod


def test_each_method_is_its_name():
    assert [str(method) for method in AnomalyMethod] == [
        'centroid distance',
        'k-NN distance',
        'LOF (5 neighbors)',
        'LOF (10 neighbors)',
        'isolation forest',
    ]


def test_each_method_votes_once_with_lof_at_10_neighbors():
    assert VOTERS == (
        AnomalyMethod.CENTROID_DISTANCE,
        AnomalyMethod.KNN_DISTANCE,
        AnomalyMethod.LOF_10_NEIGHBORS,
        AnomalyMethod.ISOLATION_FOREST,
    )
