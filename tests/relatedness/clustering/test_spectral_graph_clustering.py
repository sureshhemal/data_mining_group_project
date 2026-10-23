"""Spectral clustering of the varieties, from their IBS similarity, for one K."""

import pandas as pd

from chile_pepper.relatedness.clustering.spectral_graph_clustering import SpectralGraphClustering


def test_similar_varieties_end_up_in_the_same_cluster(ibs_on_a_line):
    clusters = SpectralGraphClustering(2).run(ibs_on_a_line(1, 2, 3, 8, 9, 10)).get()

    assert clusters['K=2'].tolist() in ([1, 1, 1, 2, 2, 2], [2, 2, 2, 1, 1, 1])


def test_clusters_are_numbered_from_the_largest(ibs_on_a_line):
    clusters = SpectralGraphClustering(2).run(ibs_on_a_line(9, 1, 2, 3, 10, 4)).get()

    assert clusters['K=2'].tolist() == [2, 1, 1, 1, 2, 1]


def test_the_same_ibs_always_gives_the_same_clusters(ibs_on_a_line):
    ibs = ibs_on_a_line(1, 2, 5, 6, 9, 10)

    pd.testing.assert_frame_equal(SpectralGraphClustering(3).run(ibs).get(), SpectralGraphClustering(3).run(ibs).get())


def test_one_row_per_variety_and_one_column_for_k(ibs_on_a_line):
    clusters = SpectralGraphClustering(3).run(ibs_on_a_line(1, 2, 5, 6, 9, 10)).get()

    assert clusters.index.name == 'GBS id'
    assert clusters.index.tolist() == ['GBS001', 'GBS002', 'GBS003', 'GBS004', 'GBS005', 'GBS006']
    assert clusters.columns.tolist() == ['K=3']


def test_input_not_modified(ibs_on_a_line):
    ibs = ibs_on_a_line(1, 2, 3, 8, 9, 10)
    original = ibs.copy()

    SpectralGraphClustering(2).run(ibs)

    pd.testing.assert_frame_equal(ibs, original)


def test_saved_to_a_file_for_its_k():
    assert SpectralGraphClustering(3).output_file_name() == 'spectral_clusters_k3.csv'
