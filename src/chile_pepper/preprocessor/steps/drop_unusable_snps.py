import pandas as pd

from chile_pepper.datasets.snp_columns import SNP_COLUMNS
from chile_pepper.preprocessor.genotype_category import GenotypeCategory
from chile_pepper.preprocessor.steps.step import Step

UNUSABLE = (GenotypeCategory.MISSING, GenotypeCategory.INVALID)


class DropUnusableSnps(Step):
    name = 'unusable SNPs'

    def apply(self, table: pd.DataFrame) -> pd.DataFrame:
        genotypes = table.drop(columns=list(SNP_COLUMNS))
        unusable = genotypes.isin(UNUSABLE).any(axis=1)
        usable = table[~unusable]

        if usable.empty and not table.empty:
            raise ValueError(
                f'no SNP is left: all {len(table)} have a missing or invalid genotype; is this the right file?'
            )

        return usable
