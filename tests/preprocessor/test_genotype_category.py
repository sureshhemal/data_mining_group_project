"""GenotypeCategory: the categories a genotype can fall into."""

import pandas as pd

from chile_pepper.preprocessor.genotype_category import GenotypeCategory


def test_each_category_prints_as_its_short_name():
    assert [str(category) for category in GenotypeCategory] == [
        'both common',
        'both rare',
        'mixed',
        'missing',
        'invalid',
    ]


def test_a_category_in_a_message_uses_its_short_name():
    assert f'{GenotypeCategory.MIXED} genotype' == 'mixed genotype'


def test_a_printed_table_shows_the_short_names():
    table = pd.DataFrame({'GBS001': [GenotypeCategory.BOTH_COMMON, GenotypeCategory.MISSING]})

    assert table.to_string() == '        GBS001\n0  both common\n1      missing'
