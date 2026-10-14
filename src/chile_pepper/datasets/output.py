"""The files analyze writes, named in one place."""

from enum import Enum


class Output(Enum):
    """Every file analyze writes to PROCESSED_DATA_DIR, by its file name."""

    PREPROCESSED_GENOTYPES = "preprocessed_genotypes.csv"  # one row per SNP, genotypes as 2, 1 or 0
    IBS_SIMILARITY = "ibs_similarity.csv"  # one row and one column per variety

    def __str__(self) -> str:
        """The file name, e.g. `ibs_similarity.csv`, for messages."""
        return self.value
