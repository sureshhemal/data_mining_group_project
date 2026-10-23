from abc import ABC

import pandas as pd
from sklearn.decomposition import PCA

from chile_pepper.calculation import Calculation
from chile_pepper.datasets.savable import Savable
from chile_pepper.datasets.snp_columns import SNP_COLUMNS


class PrincipalComponents(Calculation, Savable, ABC):
    components = 10

    def _fit(self, genotypes: pd.DataFrame) -> tuple[PCA, pd.DataFrame]:
        points = genotypes.drop(columns=list(SNP_COLUMNS)).T.rename_axis('GBS id')
        pca = PCA(n_components=min(self.components, *points.shape), svd_solver='full')
        pca.fit(points)

        return pca, points

    @staticmethod
    def _names(pca: PCA) -> list[str]:
        return [f'PC{number}' for number in range(1, pca.n_components_ + 1)]
