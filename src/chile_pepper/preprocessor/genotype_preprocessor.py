"""The genotypes table → the table the analysis uses."""

import pandas as pd

from chile_pepper.preprocessor.genotype_category import GenotypeCategory
from chile_pepper.preprocessor.steps.categorize_genotypes import CategorizeGenotypes
from chile_pepper.preprocessor.steps.drop_unusable_snps import DropUnusableSnps
from chile_pepper.preprocessor.steps.drop_unused_columns import DropUnusedColumns
from chile_pepper.preprocessor.steps.encode_genotypes import EncodeGenotypes
from chile_pepper.preprocessor.steps.step import Step


class GenotypePreprocessor:
    """Runs each preprocessing step in order, each one on the table the one before it returned.

    Nothing is saved: the result is returned. The table it is given is never changed.
    """

    steps: tuple[Step, ...] = (
        DropUnusedColumns(),
        CategorizeGenotypes(),
        DropUnusableSnps(),
        # Count copies of the common allele for each SNP.
        # This encoding supports IBS similarity and genetic distance calculations.
        # See docs/genotype-encoding.md.
        EncodeGenotypes({
            GenotypeCategory.BOTH_COMMON: 2,
            GenotypeCategory.BOTH_RARE: 0,
            GenotypeCategory.MIXED: 1,
        }),
    )

    def run(self, genotypes: pd.DataFrame) -> pd.DataFrame:
        table = genotypes
        for step in self.steps:
            table = step.apply(table)

        return table
