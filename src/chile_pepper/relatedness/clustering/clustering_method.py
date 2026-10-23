from abc import ABC

import numpy as np
import pandas as pd

from chile_pepper.calculation import Calculation
from chile_pepper.datasets.savable_by_cluster import SavableByCluster


class ClusteringMethod(Calculation, SavableByCluster, ABC):
    def __init__(self, k: int):
        self.k = k

    def _numbered_by_size(self, labels: np.ndarray, varieties: pd.Index) -> pd.DataFrame:
        clusters = pd.Series(labels, index=varieties)

        largest_first = clusters.value_counts().index
        number_by_size = {label: number for number, label in enumerate(largest_first, start=1)}

        return clusters.map(number_by_size).to_frame(f'K={self.k}')
