"""EncodeGenotypes: every category becomes the number it is given; nothing else changes."""

import pandas as pd
import pytest

from chile_pepper.preprocessor.genotype_category import GenotypeCategory
from chile_pepper.preprocessor.steps.encode_genotypes import EncodeGenotypes

BOTH_COMMON, BOTH_RARE, MIXED, MISSING = (
    GenotypeCategory.BOTH_COMMON,
    GenotypeCategory.BOTH_RARE,
    GenotypeCategory.MIXED,
    GenotypeCategory.MISSING,
)
GROUP = {BOTH_COMMON: 2, BOTH_RARE: 1, MIXED: 0}


def categorized():
    """A genotype table after step 3: two SNPs, three varieties, every category usable."""
    return pd.DataFrame(
        {
            'rs#': ['S_1', 'S_2'],
            'alleles': ['G/A', 'C/T'],
            'chrom': ['1', '1'],
            'pos': ['1', '2'],
            'GBS001': [BOTH_COMMON, BOTH_RARE],
            'GBS002': [MIXED, BOTH_COMMON],
            'GBS003': [BOTH_RARE, MIXED],
        }
    )


def encoded(numbers):
    return EncodeGenotypes(numbers).apply(categorized())[['GBS001', 'GBS002', 'GBS003']].to_numpy().tolist()


def test_each_category_becomes_its_number():
    assert encoded(GROUP) == [[2, 0, 1], [1, 2, 0]]


def test_the_counting_encoding_works_too():
    assert encoded({BOTH_COMMON: 2, BOTH_RARE: 0, MIXED: 1}) == [[2, 1, 0], [0, 2, 1]]


def test_any_numbers_can_be_used():
    assert encoded({BOTH_COMMON: 10, BOTH_RARE: 20, MIXED: 30}) == [[10, 30, 20], [20, 10, 30]]


def test_the_numbers_are_small_whole_numbers():
    result = EncodeGenotypes(GROUP).apply(categorized())

    assert result[['GBS001', 'GBS002', 'GBS003']].dtypes.tolist() == ['int8'] * 3


def test_a_category_without_a_number_stops_at_the_start():
    with pytest.raises(ValueError, match='the encoding must give a number for: mixed'):
        EncodeGenotypes({BOTH_COMMON: 2, BOTH_RARE: 1})


def test_a_category_that_cannot_be_encoded_stops_at_the_start():
    with pytest.raises(ValueError, match='the encoding cannot give a number for: missing'):
        EncodeGenotypes({**GROUP, MISSING: -1})


def test_the_numbers_cannot_be_changed_once_given():
    step = EncodeGenotypes(GROUP)

    with pytest.raises(TypeError):
        step.numbers[MIXED] = 5


def test_changing_the_dictionary_afterwards_does_not_change_the_step():
    numbers = dict(GROUP)
    step = EncodeGenotypes(numbers)

    numbers[MIXED] = 5

    assert step.numbers[MIXED] == 0


def test_the_snp_columns_and_rows_are_unchanged():
    table = categorized()

    result = EncodeGenotypes(GROUP).apply(table)

    pd.testing.assert_frame_equal(result[['rs#', 'alleles', 'chrom', 'pos']], table[['rs#', 'alleles', 'chrom', 'pos']])


def test_the_table_it_is_given_is_not_changed():
    table = categorized()
    before = table.copy()

    EncodeGenotypes(GROUP).apply(table)

    pd.testing.assert_frame_equal(table, before)
