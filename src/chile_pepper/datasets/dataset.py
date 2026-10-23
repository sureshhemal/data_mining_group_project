from enum import Enum


class Dataset(Enum):
    PHENOTYPES = 'phenotypes.csv'
    GENOTYPES = 'genotypes.csv'

    def __str__(self) -> str:
        return self.value
