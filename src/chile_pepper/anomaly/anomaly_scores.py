from typing import Self

import pandas as pd

from chile_pepper.calculation import Calculation
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable import Savable


class AnomalyScores(Calculation, Savable):
    def output_file_name(self) -> str:
        return Output.ANOMALY_SCORES

    def run(self, scores_by_method: dict[str, pd.DataFrame]) -> Self:
        self._result = pd.DataFrame({method: scores['score'] for method, scores in scores_by_method.items()})

        return self
