"""Step 1: dropping the genotype columns that carry no information."""

import pandas as pd

from chile_pepper.preprocessor.steps.step import Step

# HapMap fields that are the same in every row: `strand` is always `+`, the rest always `NA`
UNUSED_COLUMNS = ('strand', 'assembly#', 'center', 'protLSID', 'assayLSID', 'panelLSID', 'QCcode')


class DropUnusedColumns(Step):
    """Drops the unused HapMap fields, keeping `rs#`, `alleles`, `chrom`, `pos` and every variety.

    A listed column that is not there is skipped: it is already gone.
    """

    name = 'unused columns'

    def apply(self, table: pd.DataFrame) -> pd.DataFrame:
        return table.drop(columns=list(UNUSED_COLUMNS), errors='ignore')
