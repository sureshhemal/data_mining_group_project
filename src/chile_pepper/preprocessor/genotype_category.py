"""What a genotype is, relative to the two alleles of its SNP."""

from enum import Enum


class GenotypeCategory(Enum):
    """Each genotype, compared with its SNP's `alleles` (most common first), e.g. for G/A:"""

    BOTH_COMMON = "both common"  # GG: both copies carry the first allele
    BOTH_RARE = "both rare"  # AA: both copies carry the second allele
    MIXED = "mixed"  # AG or GA: one copy of each
    MISSING = "missing"  # NN: the genotype could not be read
    INVALID = "invalid"  # anything else, e.g. TT for a G/A SNP, or any genotype of a SNP with bad alleles

    def __str__(self) -> str:
        """The short name, e.g. `missing`, for printed tables and messages."""
        return self.value
