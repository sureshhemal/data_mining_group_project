"""Tests for the IBS similarity calculation."""

import pandas as pd
import pytest

from chile_pepper import config
from chile_pepper.relatedness.ibs_similarity import IbsSimilarity


def test_similarity_of_each_pair():
    genotypes = pd.DataFrame(
        [
            ['SNP1', 'G/A', 1, 100, 2, 2, 0],
            ['SNP2', 'C/T', 1, 200, 1, 1, 0],
            ['SNP3', 'A/G', 1, 300, 2, 1, 2],
        ],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002', 'GBS003'],
    )

    similarity = IbsSimilarity().run(genotypes).get()

    expected = {
        ('GBS001', 'GBS001'): 1 - (abs(2 - 2) + abs(1 - 1) + abs(2 - 2)) / (2 * len(genotypes)),  # 1
        ('GBS001', 'GBS002'): 1 - (abs(2 - 2) + abs(1 - 1) + abs(2 - 1)) / (2 * len(genotypes)),  # 5/6
        ('GBS001', 'GBS003'): 1 - (abs(2 - 0) + abs(1 - 0) + abs(2 - 2)) / (2 * len(genotypes)),  # 1/2
        ('GBS002', 'GBS001'): 1 - (abs(2 - 2) + abs(1 - 1) + abs(1 - 2)) / (2 * len(genotypes)),  # 5/6
        ('GBS002', 'GBS002'): 1 - (abs(2 - 2) + abs(1 - 1) + abs(1 - 1)) / (2 * len(genotypes)),  # 1
        ('GBS002', 'GBS003'): 1 - (abs(2 - 0) + abs(1 - 0) + abs(1 - 2)) / (2 * len(genotypes)),  # 1/3
        ('GBS003', 'GBS001'): 1 - (abs(0 - 2) + abs(0 - 1) + abs(2 - 2)) / (2 * len(genotypes)),  # 1/2
        ('GBS003', 'GBS002'): 1 - (abs(0 - 2) + abs(0 - 1) + abs(2 - 1)) / (2 * len(genotypes)),  # 1/3
        ('GBS003', 'GBS003'): 1 - (abs(0 - 0) + abs(0 - 0) + abs(2 - 2)) / (2 * len(genotypes)),  # 1
    }
    assert similarity.shape == (3, 3)
    assert {pair: similarity.loc[pair] for pair in expected} == pytest.approx(expected)


def test_input_not_modified():
    genotypes = pd.DataFrame(
        [
            ['SNP1', 'G/A', 1, 100, 2, 2, 0],
            ['SNP2', 'C/T', 1, 200, 1, 1, 0],
            ['SNP3', 'A/G', 1, 300, 2, 1, 2],
        ],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002', 'GBS003'],
    )
    original = genotypes.copy(deep=True)

    IbsSimilarity().run(genotypes)

    pd.testing.assert_frame_equal(genotypes, original)


def test_saves_the_matrix_labeled_by_variety():
    genotypes = pd.DataFrame(
        [
            ['SNP1', 'G/A', 1, 100, 2, 2],
            ['SNP2', 'C/T', 1, 200, 1, 2],
        ],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002'],
    )

    similarity = IbsSimilarity().run(genotypes).save().get()

    path = config.PROCESSED_DATA_DIR / 'ibs_similarity.csv'
    assert path.read_text(encoding='utf-8-sig').splitlines() == [
        'GBS id,GBS001,GBS002',
        'GBS001,1.0,0.75',  # 1 - (|2 - 2| + |1 - 2|) / (2 * 2)
        'GBS002,0.75,1.0',
    ]
    assert similarity.loc['GBS001', 'GBS002'] == 0.75
