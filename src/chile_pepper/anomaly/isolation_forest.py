from typing import Self

import pandas as pd
from sklearn.ensemble import IsolationForest as SklearnIsolationForest

from chile_pepper.anomaly.anomaly_detector import AnomalyDetector
from chile_pepper.datasets.snp_columns import SNP_COLUMNS


class IsolationForest(AnomalyDetector):
    trees = 100

    def __init__(self, seed: int = 0):
        self.seed = seed

    def run(self, genotypes: pd.DataFrame) -> Self:
        points = genotypes.drop(columns=list(SNP_COLUMNS)).T.rename_axis('GBS id')

        forest = SklearnIsolationForest(n_estimators=self.trees, random_state=self.seed).fit(points)

        self._result = self._scored(-forest.score_samples(points), points.index)

        return self
