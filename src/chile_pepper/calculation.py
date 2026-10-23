from abc import ABC, abstractmethod
from typing import Self

from pandas import DataFrame


class Calculation(ABC):
    _result: DataFrame | None = None

    @abstractmethod
    def run(self, *args, **kwargs) -> Self: ...

    def get(self) -> DataFrame:
        if self._result is None:
            raise RuntimeError(f'{type(self).__name__} has no result yet: call run() first')

        return self._result
