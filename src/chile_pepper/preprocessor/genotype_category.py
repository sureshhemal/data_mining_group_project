from enum import Enum


class GenotypeCategory(Enum):
    BOTH_COMMON = 'both common'
    BOTH_RARE = 'both rare'
    MIXED = 'mixed'
    MISSING = 'missing'
    INVALID = 'invalid'

    def __str__(self) -> str:
        return self.value
