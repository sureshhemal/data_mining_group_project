from typing import Self

import numpy as np
import pandas as pd

from chile_pepper.anomaly.anomaly_detector import AnomalyDetector


class RelativeCentroidDistance(AnomalyDetector):
    def __init__(self, clusters: pd.Series):
        self.clusters = clusters

    def run(self, points: pd.DataFrame) -> Self:
        clusters = self.clusters.loc[points.index]

        centroids = points.groupby(clusters).transform('mean')
        distances = pd.Series(np.linalg.norm(points - centroids, axis=1), index=points.index)
        typical = distances.groupby(clusters).transform('median')

        # a cluster of one variety is its own centroid: 0 / 0
        self._result = self._scored((distances / typical).fillna(0), points.index)

        return self
