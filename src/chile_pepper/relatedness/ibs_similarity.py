"""Calculate pairwise IBS similarity between chile pepper varieties."""

from itertools import combinations
from typing import Self

import numpy as np
import pandas as pd

from chile_pepper.calculation import Calculation
from chile_pepper.datasets.output import Output
from chile_pepper.datasets.savable import Savable
from chile_pepper.datasets.snp_columns import SNP_COLUMNS


class IbsSimilarity(Calculation, Savable):
    """IBS (identity-by-state) similarity between every pair of varieties.

        IBS(A, B) = 1 - sum(|A_k - B_k|) / (2 * m)

    - A_k, B_k: the genotypes of varieties A and B at SNP k, as copies of the common allele
      (2, 1 or 0)
    - |A_k - B_k|: how many of the two copies differ at SNP k (0, 1 or 2)
    - m: the number of SNPs
    - 2 * m: the most copies that could differ

    1 means the same genotype at every SNP; 0 means opposite at every SNP (GG vs AA).
    Expects the GenotypePreprocessor's output: at least one SNP, every genotype 0, 1 or 2.
    Returns a square matrix, one row and one column per variety, rows labeled `GBS id`.
    See docs/objective-1-relatedness.md for a worked example.
    """

    output = Output.IBS_SIMILARITY

    def run(self, genotypes: pd.DataFrame) -> Self:
        varieties = [col for col in genotypes.columns if col not in SNP_COLUMNS]

        number_of_snps = len(genotypes)

        # Each variety is identical to itself, so start from an identity matrix
        # (1 on the diagonal) and fill in each pair below
        similarity = pd.DataFrame(
            np.eye(len(varieties)),
            index=pd.Index(varieties, name='GBS id'),
            columns=varieties,
        )

        # Compare each pair of varieties
        for first, second in combinations(varieties, 2):
            differences = (genotypes[first] - genotypes[second]).abs().sum()

            score = 1 - differences / (2 * number_of_snps)

            similarity.at[first, second] = score
            similarity.at[second, first] = score

        self._result = similarity

        return self
