from collections.abc import Mapping
from types import MappingProxyType

import pandas as pd

from chile_pepper.datasets.snp_columns import SNP_COLUMNS
from chile_pepper.preprocessor.genotype_category import GenotypeCategory
from chile_pepper.preprocessor.steps.step import Step

ENCODED = (GenotypeCategory.BOTH_COMMON, GenotypeCategory.BOTH_RARE, GenotypeCategory.MIXED)


class EncodeGenotypes(Step):
    name = 'encode'

    def __init__(self, numbers: Mapping[GenotypeCategory, int]):
        missing = [str(category) for category in ENCODED if category not in numbers]
        extra = [str(category) for category in numbers if category not in ENCODED]
        if missing:
            raise ValueError(f'the encoding must give a number for: {", ".join(missing)}')
        if extra:
            raise ValueError(f'the encoding cannot give a number for: {", ".join(extra)}')

        self.numbers = MappingProxyType(dict(numbers))

    def apply(self, table: pd.DataFrame) -> pd.DataFrame:
        genotypes = table.drop(columns=list(SNP_COLUMNS))
        numbers = genotypes.apply(lambda column: column.map(self.numbers)).astype('int8')
        return table.assign(**numbers)
