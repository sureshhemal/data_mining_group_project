from typing import Self

import pandas as pd

from chile_pepper.datasets.output import Output
from chile_pepper.relatedness.pca.principal_components import PrincipalComponents


class PcaCoordinates(PrincipalComponents):
    def output_file_name(self) -> str:
        return Output.PCA_COORDINATES

    def run(self, genotypes: pd.DataFrame) -> Self:
        pca, points = self._fit(genotypes)

        self._result = pd.DataFrame(pca.transform(points), index=points.index, columns=self._names(pca))

        return self
