from typing import Self

import pandas as pd
from sklearn.cluster import AgglomerativeClustering

from chile_pepper.datasets.output import Output
from chile_pepper.relatedness.clustering.clustering_method import ClusteringMethod


class UpgmaClustering(ClusteringMethod):
    def output_file_name(self) -> str:
        return Output.UPGMA_CLUSTERS.for_k(self.k)

    def run(self, ibs_matrix: pd.DataFrame) -> Self:
        distances = 1 - ibs_matrix

        upgma = AgglomerativeClustering(n_clusters=self.k, metric='precomputed', linkage='average')
        labels = upgma.fit_predict(distances)

        self._result = self._numbered_by_size(labels, distances.index)

        return self
