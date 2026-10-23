"""Fixtures shared by the PCA tests."""

import pandas as pd
import pytest


@pytest.fixture
def two_groups() -> pd.DataFrame:
    """Four varieties: GBS001 and GBS002 mostly 2, GBS003 and GBS004 mostly 0."""
    return pd.DataFrame(
        [
            ['SNP1', 'G/A', 1, 100, 2, 2, 0, 0],
            ['SNP2', 'C/T', 1, 200, 2, 2, 0, 0],
            ['SNP3', 'A/G', 1, 300, 2, 1, 0, 1],
        ],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002', 'GBS003', 'GBS004'],
    )
