"""The shape every class shares whose result analyze saves."""

from abc import ABC, abstractmethod
from typing import Self

from pandas import DataFrame

from chile_pepper.datasets.output import Output
from chile_pepper.datasets.output_saver import OutputSaver


class Savable(ABC):
    """Something whose result is saved to a file: `save()` writes `get()` to the file of `output`.

    It does not calculate anything itself. A calculation is made savable by listing both, Calculation first,
    so that Calculation's `get()` is the one used:

        class IbsSimilarity(Calculation, Savable):
            output = Output.IBS_SIMILARITY

        similarity = IbsSimilarity().run(genotypes).save().get()

    `save()` keeps the row labels (the index) and returns the object itself, so the next call can follow.
    """

    @property
    @abstractmethod
    def output(self) -> Output:
        """The file the result is saved to."""

    @abstractmethod
    def get(self) -> DataFrame:
        """The result to save."""

    def save(self) -> Self:
        OutputSaver().save(self.output, self.get(), keep_index=True)

        return self
