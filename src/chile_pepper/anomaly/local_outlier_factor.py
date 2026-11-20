from typing import Self

import pandas as pd
from sklearn.neighbors import LocalOutlierFactor as SklearnLocalOutlierFactor

from chile_pepper.anomaly.anomaly_detector import NeighborDetector


class LocalOutlierFactor(NeighborDetector):
    def run(self, distances: pd.DataFrame) -> Self:
        lof = SklearnLocalOutlierFactor(n_neighbors=self._neighbors_among(len(distances)), metric='precomputed')
        lof.fit(distances.to_numpy())

        self._result = self._scored(-lof.negative_outlier_factor_, distances.index)

        return self
