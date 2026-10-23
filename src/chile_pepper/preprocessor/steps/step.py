from abc import ABC, abstractmethod

import pandas as pd


class Step(ABC):
    name: str

    @abstractmethod
    def apply(self, table: pd.DataFrame) -> pd.DataFrame: ...
