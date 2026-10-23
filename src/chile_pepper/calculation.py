"""The shape every calculation shares: run it, then get its result."""

from abc import ABC, abstractmethod
from typing import Self

from pandas import DataFrame


class Calculation(ABC):
    """A calculation, written as one chain:

        similarity = IbsSimilarity().run(genotypes).get()

    `run()` calculates, keeps the result in `self._result` and returns the calculation itself, so the next call
    can follow. `get()` returns the result. Each subclass gives its `run()`.
    """

    _result: DataFrame | None = None

    @abstractmethod
    def run(self, *args, **kwargs) -> Self:
        """Calculate, keep the result in `self._result`, and return self."""

    def get(self) -> DataFrame:
        if self._result is None:
            raise RuntimeError(f'{type(self).__name__} has no result yet: call run() first')

        return self._result
