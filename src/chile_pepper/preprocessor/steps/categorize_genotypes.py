"""Step 2: sorting every genotype into a category, using its SNP's alleles."""

import pandas as pd
from pandas import Series

from chile_pepper.datasets.snp_columns import SNP_COLUMNS
from chile_pepper.preprocessor.genotype_category import GenotypeCategory
from chile_pepper.preprocessor.steps.step import Step


class CategorizeGenotypes(Step):
    """Replaces every genotype with its GenotypeCategory, using the row's `alleles`.

    `alleles` must be two different letters (`G/A`, most common first) or, for a SNP where
    every variety is the same, one letter (`G`). A genotype must be two of the row's letters
    in either order, or `NN`. Anything else is marked INVALID rather than stopping the run,
    and so is every genotype of a SNP whose `alleles` is not valid.
    """

    name = 'categorize'

    def apply(self, table: pd.DataFrame) -> pd.DataFrame:
        chile_sample_column_names = [column for column in table.columns if column not in SNP_COLUMNS]
        chile_sample_columns_as_table = table[chile_sample_column_names]

        alleles = table['alleles']

        common = alleles.str[0]  # one letter per SNP
        rare = alleles.str[2:]  # everything after "X/", "" when there is one letter

        # split each column into two parts
        first = chile_sample_columns_as_table.apply(lambda column: column.str[0:1])
        second = chile_sample_columns_as_table.apply(lambda column: column.str[1:2])

        # compare each column with matching most common and second common(rare) genome
        is_first_letter_is_common_letter = first.eq(common, axis=0)
        is_first_letter_is_rare_letter = first.eq(rare, axis=0)

        is_second_letter_is_common_letter = second.eq(common, axis=0)
        is_second_letter_is_rare_letter = second.eq(rare, axis=0)

        valid_alleles = self.is_valid_single_allele(alleles) | self.is_valid_allele_pair(alleles)

        is_in_sensible_category = chile_sample_columns_as_table.apply(
            lambda column: (column.str.len() == 2) & valid_alleles
        )

        categories = (
            pd.DataFrame(
                data=GenotypeCategory.INVALID,
                index=chile_sample_columns_as_table.index,
                columns=chile_sample_column_names,
                dtype=object,
            )
            .mask(first.eq('N') & second.eq('N'), GenotypeCategory.MISSING)
            .mask(is_first_letter_is_common_letter & is_second_letter_is_common_letter, GenotypeCategory.BOTH_COMMON)
            .mask(is_first_letter_is_rare_letter & is_second_letter_is_rare_letter, GenotypeCategory.BOTH_RARE)
            .mask(
                (is_first_letter_is_common_letter & is_second_letter_is_rare_letter)
                | (is_first_letter_is_rare_letter & is_second_letter_is_common_letter),
                GenotypeCategory.MIXED,
            )
            .where(is_in_sensible_category, GenotypeCategory.INVALID)
        )

        return table.assign(**categories)

    @staticmethod
    def is_valid_allele_pair(alleles: Series) -> Series:
        """True where `alleles` is two different DNA letters, most common first, e.g. `G/A`."""
        return alleles.str.fullmatch(r'[ACGT]/[ACGT]') & (alleles.str[0] != alleles.str[2:])

    @staticmethod
    def is_valid_single_allele(alleles: Series) -> Series:
        """True where `alleles` is one DNA letter: a SNP where every variety is the same, e.g. `G`."""
        return alleles.str.fullmatch(r'[ACGT]')
