"""Pca: the principal components of the preprocessed genotypes, saved for the charts."""

import pandas as pd

from chile_pepper import config
from chile_pepper.cli.pipeline.pca import Pca


def test_saves_the_coordinates_and_the_explained_variance(capsys):
    genotypes = pd.DataFrame(
        [
            ['SNP1', 'G/A', 1, 100, 2, 2, 0],
            ['SNP2', 'C/T', 1, 200, 1, 2, 0],
        ],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002', 'GBS003'],
    )

    coordinates = Pca().run(genotypes)

    folder = config.PROCESSED_DATA_DIR
    saved = pd.read_csv(folder / 'pca_coordinates.csv', index_col='GBS id', encoding='utf-8-sig')
    shares = pd.read_csv(folder / 'pca_explained_variance.csv', index_col='PC', encoding='utf-8-sig')
    pd.testing.assert_frame_equal(saved, coordinates, check_exact=False)
    assert shares.index.tolist() == coordinates.columns.tolist()
    assert 'calculating principal components' in capsys.readouterr().out
