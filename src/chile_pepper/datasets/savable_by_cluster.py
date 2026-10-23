from abc import ABC
from typing import Self

from pandas import DataFrame, Series

from chile_pepper.datasets.output_saver import OutputSaver
from chile_pepper.datasets.savable import Savable


class SavableByCluster(Savable, ABC):
    def save(self) -> Self:
        OutputSaver().save(self.output_file_name(), self._grouped(), keep_index=False)

        return self

    def _grouped(self) -> DataFrame:
        clusters = self.get().iloc[:, 0]
        groups = clusters.groupby(clusters).groups

        return DataFrame({cluster: Series(ids) for cluster, ids in groups.items()})
