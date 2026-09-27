"""The shape every preprocessing step shares."""

from abc import ABC, abstractmethod

import pandas as pd


class Step(ABC):
    """One preprocessing step: a table in, a new table out. The table it is given is never changed."""

    name: str  # a short label for the report, e.g. "unused columns"

    @abstractmethod
    def apply(self, table: pd.DataFrame) -> pd.DataFrame:
        """The table after this step."""
