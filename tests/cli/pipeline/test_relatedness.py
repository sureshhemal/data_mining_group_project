"""Relatedness: Objective 1, run on the preprocessed genotypes."""

import pandas as pd

from chile_pepper import config
from chile_pepper.cli.output_saver import OutputSaver
from chile_pepper.cli.pipeline.relatedness import Relatedness


def test_saves_the_ibs_similarity_matrix_labelled_by_variety(capsys):
    genotypes = pd.DataFrame(
        [
            ['SNP1', 'G/A', 1, 100, 2, 2],
            ['SNP2', 'C/T', 1, 200, 1, 2],
        ],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002'],
    )

    Relatedness(OutputSaver(config.PROCESSED_DATA_DIR)).run(genotypes)

    saved = pd.read_csv(config.PROCESSED_DATA_DIR / 'ibs_similarity.csv', index_col='GBS id', encoding='utf-8-sig')
    assert saved.loc['GBS001', 'GBS002'] == 1 - (abs(2 - 2) + abs(1 - 2)) / (2 * len(genotypes))  # 3/4
    assert 'calculating IBS similarity' in capsys.readouterr().out
