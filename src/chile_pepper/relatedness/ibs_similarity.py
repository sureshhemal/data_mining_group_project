from itertools import combinations
from typing import Self

import numpy as np
import pandas as pd

from chile_pepper.calculation import Calculation
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable import Savable
from chile_pepper.datasets.snp_columns import SNP_COLUMNS


class IbsSimilarity(Calculation, Savable):
    def output_file_name(self) -> str:
        return Output.IBS_SIMILARITY

    def run(self, genotypes: pd.DataFrame) -> Self:
        varieties = [col for col in genotypes.columns if col not in SNP_COLUMNS]

        number_of_snps = len(genotypes)

        similarity = pd.DataFrame(
            np.eye(len(varieties)),
            index=pd.Index(varieties, name='GBS id'),
            columns=varieties,
        )

        for first, second in combinations(varieties, 2):
            differences = (genotypes[first] - genotypes[second]).abs().sum()

            score = 1 - differences / (2 * number_of_snps)

            similarity.at[first, second] = score
            similarity.at[second, first] = score

        self._result = similarity

        return self
