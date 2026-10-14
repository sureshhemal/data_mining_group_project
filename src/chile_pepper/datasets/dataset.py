"""The files passed between the stages of the pipeline, named in one place."""

from enum import Enum


class Dataset(Enum):
    """Every converted file in PROCESSED_DATA_DIR, by its file name. What analyze writes is in Output."""

    PHENOTYPES = "phenotypes.csv"  # sheet S1: carotenoid content, one row per variety
    GENOTYPES = "genotypes.csv"  # sheet S2: SNP genotypes, one row per SNP

    def __str__(self) -> str:
        """The file name, e.g. `genotypes.csv`, for messages."""
        return self.value
