import pandas as pd

from chile_pepper.preprocessor.steps.step import Step

UNUSED_COLUMNS = ('strand', 'assembly#', 'center', 'protLSID', 'assayLSID', 'panelLSID', 'QCcode')


class DropUnusedColumns(Step):
    name = 'unused columns'

    def apply(self, table: pd.DataFrame) -> pd.DataFrame:
        return table.drop(columns=list(UNUSED_COLUMNS), errors='ignore')
