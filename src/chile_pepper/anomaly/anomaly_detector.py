from abc import ABC

import numpy as np
import pandas as pd

from chile_pepper.calculation import Calculation


class AnomalyDetector(Calculation, ABC):
    @staticmethod
    def _scored(scores, varieties: pd.Index) -> pd.DataFrame:
        return pd.DataFrame({'score': np.asarray(scores, dtype=float)}, index=varieties.rename('GBS id'))


class NeighborDetector(AnomalyDetector, ABC):
    def __init__(self, neighbors: int):
        self.neighbors = neighbors

    def _neighbors_among(self, varieties: int) -> int:
        return min(self.neighbors, varieties - 1)
