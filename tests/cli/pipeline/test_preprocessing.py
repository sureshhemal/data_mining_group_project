"""Preprocessing: the loaded genotypes as numbers, saved and returned."""

import pandas as pd

from chile_pepper import config
from chile_pepper.cli.output_saver import OutputSaver
from chile_pepper.cli.pipeline.preprocessing import Preprocessing


def test_saves_and_returns_the_genotypes_as_numbers(capsys):
    genotypes = pd.DataFrame(
        [
            ['SNP1', 'G/A', '1', '100', 'GG', 'AG'],
            ['SNP2', 'C/T', '1', '200', 'CC', 'NN'],
        ],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002'],
    )

    preprocessed = Preprocessing(OutputSaver(config.PROCESSED_DATA_DIR)).run(genotypes)

    saved = pd.read_csv(config.PROCESSED_DATA_DIR / 'preprocessed_genotypes.csv', encoding='utf-8-sig')
    assert preprocessed[['rs#', 'GBS001', 'GBS002']].values.tolist() == [['SNP1', 2, 1]]  # SNP2 has a missing genotype
    assert saved[['rs#', 'GBS001', 'GBS002']].values.tolist() == [['SNP1', 2, 1]]
    assert 'preprocessing genotypes' in capsys.readouterr().out
