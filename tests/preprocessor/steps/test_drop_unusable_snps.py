"""DropUnusableSnps: a SNP with any missing or invalid genotype is dropped; the rest stay as they were."""

import re

import pandas as pd
import pytest

from chile_pepper.preprocessor.genotype_category import GenotypeCategory
from chile_pepper.preprocessor.steps.drop_unusable_snps import DropUnusableSnps

BOTH_COMMON, BOTH_RARE, MIXED, MISSING, INVALID = (
    GenotypeCategory.BOTH_COMMON,
    GenotypeCategory.BOTH_RARE,
    GenotypeCategory.MIXED,
    GenotypeCategory.MISSING,
    GenotypeCategory.INVALID,
)


def categorized(rows):
    """A genotype table after step 2, one (rs#, categories...) tuple per SNP."""
    return pd.DataFrame(
        [
            {'rs#': rs, 'alleles': 'G/A', 'chrom': '1', 'pos': rs.split('_')[1], 'GBS001': a, 'GBS002': b}
            for rs, a, b in rows
        ]
    )


def kept(rows):
    return DropUnusableSnps().apply(categorized(rows))['rs#'].tolist()


def test_a_snp_with_a_missing_genotype_is_dropped():
    assert kept([('S_1', BOTH_COMMON, MISSING), ('S_2', BOTH_COMMON, MIXED)]) == ['S_2']


def test_a_snp_with_an_invalid_genotype_is_dropped():
    assert kept([('S_1', INVALID, BOTH_RARE), ('S_2', BOTH_RARE, BOTH_RARE)]) == ['S_2']


def test_snps_where_every_genotype_is_usable_are_kept():
    assert kept([('S_1', BOTH_COMMON, BOTH_RARE), ('S_2', MIXED, BOTH_COMMON)]) == ['S_1', 'S_2']


def test_the_kept_rows_are_unchanged():
    table = categorized([('S_1', MISSING, MIXED), ('S_2', BOTH_COMMON, BOTH_RARE)])

    result = DropUnusableSnps().apply(table)

    pd.testing.assert_frame_equal(result, table.iloc[[1]])


def test_the_table_it_is_given_is_not_changed():
    table = categorized([('S_1', MISSING, MIXED), ('S_2', BOTH_COMMON, BOTH_RARE)])
    before = table.copy()

    DropUnusableSnps().apply(table)

    pd.testing.assert_frame_equal(table, before)


def test_no_snp_left_stops_the_run():
    message = 'no SNP is left: all 2 have a missing or invalid genotype; is this the right file?'

    with pytest.raises(ValueError, match=re.escape(message)):
        DropUnusableSnps().apply(categorized([('S_1', MISSING, MIXED), ('S_2', INVALID, BOTH_RARE)]))


def test_an_empty_table_stays_empty():
    empty = categorized([('S_1', BOTH_COMMON, BOTH_COMMON)]).iloc[0:0]

    assert DropUnusableSnps().apply(empty).empty
