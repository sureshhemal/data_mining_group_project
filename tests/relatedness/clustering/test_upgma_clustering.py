"""UPGMA clustering of the varieties, from their IBS similarity, for one K."""

import pandas as pd

from chile_pepper.relatedness.clustering.upgma_clustering import UpgmaClustering


def ibs_on_a_line(*positions: int) -> pd.DataFrame:
    """Varieties placed on a line: the farther apart two are, the less similar."""
    varieties = [f'GBS{number:03d}' for number in range(1, len(positions) + 1)]
    distances = [[abs(first - second) / 20 for second in positions] for first in positions]

    return 1 - pd.DataFrame(distances, index=pd.Index(varieties, name='GBS id'), columns=varieties)


def test_similar_varieties_end_up_in_the_same_cluster():
    clusters = UpgmaClustering(2).run(ibs_on_a_line(1, 2, 3, 8, 9, 10)).get()

    assert clusters['K=2'].tolist() in ([1, 1, 1, 2, 2, 2], [2, 2, 2, 1, 1, 1])


def test_clusters_are_numbered_from_the_largest():
    clusters = UpgmaClustering(2).run(ibs_on_a_line(9, 1, 2, 3, 10, 4)).get()

    assert clusters['K=2'].tolist() == [2, 1, 1, 1, 2, 1]


def test_one_more_cluster_splits_one_cluster_in_two():
    ibs = ibs_on_a_line(1, 2, 4, 11, 12, 20)

    assert UpgmaClustering(2).run(ibs).get()['K=2'].tolist() in ([1, 1, 1, 2, 2, 2], [2, 2, 2, 1, 1, 1])
    assert UpgmaClustering(3).run(ibs).get()['K=3'].tolist() == [1, 1, 1, 2, 2, 3]


def test_one_row_per_variety_and_one_column_for_k():
    clusters = UpgmaClustering(3).run(ibs_on_a_line(1, 2, 5, 6, 9, 10)).get()

    assert clusters.index.name == 'GBS id'
    assert clusters.index.tolist() == ['GBS001', 'GBS002', 'GBS003', 'GBS004', 'GBS005', 'GBS006']
    assert clusters.columns.tolist() == ['K=3']


def test_input_not_modified():
    ibs = ibs_on_a_line(1, 2, 3, 8, 9, 10)
    original = ibs.copy()

    UpgmaClustering(2).run(ibs)

    pd.testing.assert_frame_equal(ibs, original)


def test_saved_to_a_file_for_its_k():
    assert UpgmaClustering(3).output_file_name() == 'upgma_clusters_k3.csv'
