from typing import Self

import pandas as pd

from chile_pepper.datasets.output import Output
from chile_pepper.relatedness.pca.principal_components import PrincipalComponents


class PcaExplainedVariance(PrincipalComponents):
    def output_file_name(self) -> str:
        return Output.PCA_EXPLAINED_VARIANCE

    def run(self, genotypes: pd.DataFrame) -> Self:
        pca, _ = self._fit(genotypes)

        shares = pd.Index(self._names(pca), name='PC')
        self._result = pd.DataFrame({'explained variance': pca.explained_variance_ratio_}, index=shares)

        return self
