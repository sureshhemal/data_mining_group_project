"""Step 3: dropping the SNPs that have a genotype the analysis cannot use."""

import pandas as pd

from chile_pepper.preprocessor.genotype_category import GenotypeCategory
from chile_pepper.preprocessor.snp_columns import SNP_COLUMNS
from chile_pepper.preprocessor.steps.step import Step

# a SNP with any of these in any variety is dropped (see docs/missing-values.md)
UNUSABLE = (GenotypeCategory.MISSING, GenotypeCategory.INVALID)


class DropUnusableSnps(Step):
    """Drops every SNP where at least one variety's genotype is MISSING or INVALID.

    If no SNP is left, the run stops: that means the wrong file, not a few bad genotypes.
    """

    name = "unusable SNPs"

    def apply(self, table: pd.DataFrame) -> pd.DataFrame:
        genotypes = table.drop(columns=list(SNP_COLUMNS))
        unusable = genotypes.isin(UNUSABLE).any(axis=1)
        usable = table[~unusable]

        if usable.empty and not table.empty:
            raise ValueError(
                f"no SNP is left: all {len(table)} have a missing or invalid genotype; is this the right file?"
            )

        return usable
