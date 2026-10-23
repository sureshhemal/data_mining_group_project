from typing import Self

import pandas as pd
from sklearn.metrics import silhouette_score

from chile_pepper.calculation import Calculation
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable import Savable
from chile_pepper.relatedness.clustering.clusters import Clusters


class SilhouetteScores(Calculation, Savable):
    def output_file_name(self) -> str:
        return Output.SILHOUETTE_SCORES

    def run(self, ibs_matrix: pd.DataFrame, clusters: Clusters) -> Self:
        distances = 1 - ibs_matrix

        scores = {
            method: {k: self._silhouette(distances, clusters.of(method, k)) for k in clusters.ks}
            for method in clusters.methods
        }

        self._result = pd.DataFrame(scores).rename_axis('K')

        return self

    @staticmethod
    def _silhouette(distances: pd.DataFrame, clusters: pd.Series) -> float:
        return silhouette_score(distances, clusters.loc[distances.index], metric='precomputed')
