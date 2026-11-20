from typing import Self

import pandas as pd

from chile_pepper.anomaly.anomaly_consensus import AnomalyConsensus
from chile_pepper.anomaly.anomaly_method import VOTERS, AnomalyMethod
from chile_pepper.anomaly.isolation_forest import IsolationForest
from chile_pepper.calculation import Calculation
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable import Savable


class AnomalyStability(Calculation, Savable):
    wider_top = 10
    other_seeds = (1, 2, 3, 4)

    def output_file_name(self) -> str:
        return Output.ANOMALY_STABILITY

    def run(self, scores: pd.DataFrame, ibs_matrix: pd.DataFrame, genotypes: pd.DataFrame) -> Self:
        with_lof_5 = [
            AnomalyMethod.LOF_5_NEIGHBORS if method == AnomalyMethod.LOF_10_NEIGHBORS else method for method in VOTERS
        ]

        votes = {
            'as run': self._votes(AnomalyConsensus(), scores, ibs_matrix),
            f'top {self.wider_top}': self._votes(AnomalyConsensus(top=self.wider_top), scores, ibs_matrix),
            AnomalyMethod.LOF_5_NEIGHBORS: self._votes(AnomalyConsensus(with_lof_5), scores, ibs_matrix),
        }
        for seed in self.other_seeds:
            forest = IsolationForest(seed).run(genotypes).get()['score']
            reseeded = scores.assign(**{AnomalyMethod.ISOLATION_FOREST: forest})
            votes[f'forest seed {seed}'] = self._votes(AnomalyConsensus(), reseeded, ibs_matrix)

        self._result = pd.DataFrame(votes)

        return self

    @staticmethod
    def _votes(consensus: AnomalyConsensus, scores: pd.DataFrame, ibs_matrix: pd.DataFrame) -> pd.Series:
        return consensus.run(scores, ibs_matrix).get()['votes']
