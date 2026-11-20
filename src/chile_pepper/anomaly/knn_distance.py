from typing import Self

import pandas as pd
from sklearn.neighbors import NearestNeighbors

from chile_pepper.anomaly.anomaly_detector import NeighborDetector


class KnnDistance(NeighborDetector):
    def run(self, distances: pd.DataFrame) -> Self:
        knn = NearestNeighbors(n_neighbors=self._neighbors_among(len(distances)), metric='precomputed')
        nearest, _ = knn.fit(distances.to_numpy()).kneighbors()

        self._result = self._scored(nearest[:, -1], distances.index)

        return self
