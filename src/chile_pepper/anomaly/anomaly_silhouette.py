from typing import Self

import numpy as np
import pandas as pd
from sklearn.metrics import silhouette_score

from chile_pepper.anomaly.anomaly_consensus import ANOMALOUS
from chile_pepper.calculation import Calculation
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable import Savable


class AnomalySilhouette(Calculation, Savable):
    def output_file_name(self) -> str:
        return Output.ANOMALY_SILHOUETTE

    def run(self, ibs_matrix: pd.DataFrame, clusters: pd.Series, consensus: pd.DataFrame) -> Self:
        distances = 1 - ibs_matrix
        kept = distances.index[~consensus.loc[distances.index, 'status'].isin(ANOMALOUS)]

        rows = {
            'all varieties': self._row(distances, clusters),
            'without the anomalies': self._row(distances.loc[kept, kept], clusters),
        }
        self._result = pd.DataFrame.from_dict(rows, orient='index').rename_axis('varieties scored')

        return self

    @staticmethod
    def _row(distances: pd.DataFrame, clusters: pd.Series) -> dict[str, float]:
        labels = clusters.loc[distances.index]

        # the silhouette needs from 2 to n - 1 clusters
        if not 2 <= labels.nunique() <= len(labels) - 1:
            return {'count': len(labels), 'silhouette': np.nan}

        return {'count': len(labels), 'silhouette': silhouette_score(distances, labels, metric='precomputed')}
