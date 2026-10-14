"""CategorizeGenotypes: every genotype becomes a GenotypeCategory, judged by its SNP's alleles."""

import pandas as pd
import pytest

from chile_pepper.preprocessor.genotype_category import GenotypeCategory
from chile_pepper.preprocessor.steps.categorize_genotypes import CategorizeGenotypes

BOTH_COMMON, BOTH_RARE, MIXED, MISSING, INVALID = (
    GenotypeCategory.BOTH_COMMON,
    GenotypeCategory.BOTH_RARE,
    GenotypeCategory.MIXED,
    GenotypeCategory.MISSING,
    GenotypeCategory.INVALID,
)


def genotypes(rows):
    """A genotype table after step 1, one (rs#, alleles, genotypes...) tuple per SNP."""
    varieties = [f'GBS00{number}' for number in range(1, len(rows[0]) - 1)]
    return pd.DataFrame(
        [
            {
                'rs#': rs,
                'alleles': alleles,
                'chrom': '1',
                'pos': rs.split('_')[1],
                **dict(zip(varieties, cells, strict=True)),
            }
            for rs, alleles, *cells in rows
        ]
    )


def categorize(rows):
    result = CategorizeGenotypes().apply(genotypes(rows))
    return result.drop(columns=['rs#', 'alleles', 'chrom', 'pos']).to_numpy().tolist()


def test_each_genotype_gets_its_category():
    assert categorize([('S_1', 'G/A', 'GG', 'AA', 'AG', 'NN')]) == [[BOTH_COMMON, BOTH_RARE, MIXED, MISSING]]


def test_letter_order_does_not_matter_for_mixed():
    assert categorize([('S_1', 'G/A', 'AG', 'GA')]) == [[MIXED, MIXED]]


def test_the_same_letters_depend_on_which_allele_is_common():
    assert categorize([('S_1', 'G/A', 'GG', 'AA'), ('S_2', 'A/G', 'GG', 'AA')]) == [
        [BOTH_COMMON, BOTH_RARE],
        [BOTH_RARE, BOTH_COMMON],
    ]


def test_c_with_g_written_gc_is_mixed():
    assert categorize([('S_1', 'C/G', 'GC', 'CC', 'GG')]) == [[MIXED, BOTH_COMMON, BOTH_RARE]]


def test_a_one_letter_allele_is_both_common():
    assert categorize([('S_1', 'G', 'GG', 'GG')]) == [[BOTH_COMMON, BOTH_COMMON]]


def test_every_cell_is_a_genotype_category():
    cells = categorize([('S_1', 'G/A', 'GG', 'AA', 'AG', 'NN')])[0]

    assert all(isinstance(cell, GenotypeCategory) for cell in cells)


def test_the_snp_columns_are_unchanged():
    table = genotypes([('SCM002812.1_12419', 'G/A', 'GG', 'AG')])

    result = CategorizeGenotypes().apply(table)

    pd.testing.assert_frame_equal(result[['rs#', 'alleles', 'chrom', 'pos']], table[['rs#', 'alleles', 'chrom', 'pos']])


def test_the_table_it_is_given_is_not_changed():
    table = genotypes([('S_1', 'G/A', 'GG', 'AG')])
    before = table.copy()

    CategorizeGenotypes().apply(table)

    pd.testing.assert_frame_equal(table, before)


@pytest.mark.parametrize('cell', ['TT', 'GT', 'G', 'GGA', '', 'gg', 'AN'])
def test_an_invalid_genotype_is_marked_invalid_and_the_rest_still_categorized(cell):
    assert categorize([('S_1', 'G/A', 'GG', cell, 'AG')]) == [[BOTH_COMMON, INVALID, MIXED]]


def test_a_one_letter_allele_allows_only_its_own_letter():
    assert categorize([('S_1', 'G', 'GG', 'AA', 'GA', '')]) == [[BOTH_COMMON, INVALID, INVALID, INVALID]]


@pytest.mark.parametrize('alleles', ['', 'G/G', 'G/A/T', 'GA', 'g/a', 'X/A'])
def test_every_genotype_of_a_snp_with_invalid_alleles_is_invalid(alleles):
    assert categorize([('S_1', alleles, 'GG', 'AG', 'NN'), ('S_2', 'G/A', 'GG', 'AG', 'NN')]) == [
        [INVALID, INVALID, INVALID],
        [BOTH_COMMON, MIXED, MISSING],
    ]


def test_invalid_values_do_not_stop_the_run():
    result = CategorizeGenotypes().apply(genotypes([('S_1', 'X/A', 'TT', '??'), ('S_2', 'G/A', 'GG', 'AA')]))

    assert len(result) == 2
