from abc import ABC, abstractmethod
from typing import Self

from pandas import DataFrame

from chile_pepper.datasets.output_saver import OutputSaver


class Savable(ABC):
    @abstractmethod
    def output_file_name(self) -> str: ...

    @abstractmethod
    def get(self) -> DataFrame: ...

    def save(self) -> Self:
        OutputSaver().save(self.output_file_name(), self.get(), keep_index=True)

        return self
