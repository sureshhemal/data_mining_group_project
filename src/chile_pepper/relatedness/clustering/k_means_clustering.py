from typing import Self

import pandas as pd
from sklearn.cluster import KMeans

from chile_pepper.datasets.output import Output
from chile_pepper.datasets.snp_columns import SNP_COLUMNS
from chile_pepper.relatedness.clustering.clustering_method import ClusteringMethod


class KMeansClustering(ClusteringMethod):
    def output_file_name(self) -> str:
        return Output.K_MEANS_CLUSTERS.for_k(self.k)

    def run(self, genotypes: pd.DataFrame) -> Self:
        points = genotypes.drop(columns=list(SNP_COLUMNS)).T.rename_axis('GBS id')

        labels = KMeans(n_clusters=self.k, n_init=10, random_state=0).fit_predict(points)

        self._result = self._numbered_by_size(labels, points.index)

        return self
