from typing import Self

import pandas as pd
from sklearn.cluster import SpectralClustering

from chile_pepper.datasets.output import Output
from chile_pepper.relatedness.clustering.clustering_method import ClusteringMethod


class SpectralGraphClustering(ClusteringMethod):
    def output_file_name(self) -> str:
        return Output.SPECTRAL_CLUSTERS.for_k(self.k)

    def run(self, ibs_matrix: pd.DataFrame) -> Self:
        spectral = SpectralClustering(n_clusters=self.k, affinity='precomputed', random_state=0)
        labels = spectral.fit_predict(ibs_matrix)

        self._result = self._numbered_by_size(labels, ibs_matrix.index)

        return self
