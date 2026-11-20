from collections.abc import Sequence
from typing import Self

import numpy as np
import pandas as pd

from chile_pepper.anomaly.anomaly_method import VOTERS
from chile_pepper.calculation import Calculation
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable import Savable

ANOMALOUS = ('strong', 'moderate')

# about 5% of the 126 varieties
TOP = 6


class AnomalyConsensus(Calculation, Savable):
    def __init__(self, voters: Sequence[str] = VOTERS, top: int = TOP):
        self.voters = list(voters)
        self.top = top

    def output_file_name(self) -> str:
        return Output.ANOMALY_CONSENSUS

    def run(self, scores: pd.DataFrame, ibs_matrix: pd.DataFrame) -> Self:
        flags = pd.DataFrame({method: self._flagged(scores[method]) for method in self.voters})
        votes = flags.sum(axis=1)

        others = ibs_matrix.where(~np.eye(len(ibs_matrix), dtype=bool))

        self._result = flags.assign(
            votes=votes,
            status=votes.map(self._status),
            **{'nearest relative': others.idxmax(axis=1), 'IBS with nearest relative': others.max(axis=1)},
        )

        return self

    def _flagged(self, scores: pd.Series) -> pd.Series:
        return pd.Series(scores.index.isin(scores.nlargest(self.top).index), index=scores.index)

    def _status(self, votes: int) -> str:
        if votes == len(self.voters):
            return 'strong'
        if votes >= 2:
            return 'moderate'
        if votes == 1:
            return 'weak'
        return 'normal'
