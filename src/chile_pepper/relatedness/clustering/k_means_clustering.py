from typing import Self

import pandas as pd
from sklearn.cluster import KMeans

from chile_pepper.calculation import Calculation
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable_by_cluster import SavableByCluster
from chile_pepper.datasets.snp_columns import SNP_COLUMNS


class KMeansClustering(Calculation, SavableByCluster):
    def __init__(self, k: int):
        self.k = k

    def output_file_name(self) -> str:
        return Output.K_MEANS_CLUSTERS.for_k(self.k)

    def run(self, genotypes: pd.DataFrame) -> Self:
        points = genotypes.drop(columns=list(SNP_COLUMNS)).T.rename_axis('GBS id')

        labels = KMeans(n_clusters=self.k, n_init=10, random_state=0).fit_predict(points)
        clusters = pd.Series(labels, index=points.index)

        largest_first = clusters.value_counts().index
        number_by_size = {label: number for number, label in enumerate(largest_first, start=1)}

        self._result = clusters.map(number_by_size).to_frame(f'K={self.k}')

        return self
