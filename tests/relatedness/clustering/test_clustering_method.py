"""ClusteringMethod: one K per object, and whatever labels a method gives, cluster 1 is the largest."""

from typing import Self

import numpy as np
import pandas as pd

from chile_pepper.datasets.output import Output
from chile_pepper.relatedness.clustering.clustering_method import ClusteringMethod

VARIETIES = pd.Index(['GBS001', 'GBS002', 'GBS003', 'GBS004', 'GBS005', 'GBS006'], name='GBS id')


class FixedLabels(ClusteringMethod):
    def output_file_name(self) -> str:
        return Output.K_MEANS_CLUSTERS.for_k(self.k)

    def run(self, labels: list[int]) -> Self:
        self._result = self._numbered_by_size(np.array(labels), VARIETIES)

        return self


def test_keeps_its_k():
    assert FixedLabels(3).k == 3


def test_the_largest_cluster_is_1_and_the_smallest_is_k():
    clusters = FixedLabels(3).run([2, 0, 0, 1, 0, 1]).get()

    assert clusters['K=3'].tolist() == [3, 1, 1, 2, 1, 2]


def test_the_same_groups_get_the_same_numbers_whatever_the_labels():
    first = FixedLabels(3).run([0, 1, 1, 2, 1, 2]).get()
    second = FixedLabels(3).run([5, 7, 7, 3, 7, 3]).get()

    pd.testing.assert_frame_equal(first, second)


def test_one_row_per_variety_and_one_column_for_k():
    clusters = FixedLabels(2).run([0, 0, 0, 1, 1, 1]).get()

    assert clusters.index.equals(VARIETIES)
    assert clusters.index.name == 'GBS id'
    assert clusters.columns.tolist() == ['K=2']
