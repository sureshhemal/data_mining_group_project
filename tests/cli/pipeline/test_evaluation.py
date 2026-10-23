"""Evaluation: scores every method's clusters, for each K."""

import pandas as pd

from chile_pepper import config
from chile_pepper.cli.pipeline.evaluation import Evaluation
from chile_pepper.relatedness.clustering.clusters import Clusters
from chile_pepper.relatedness.ibs_similarity import IbsSimilarity


def test_saves_the_silhouette_scores(capsys):
    genotypes = pd.DataFrame(
        [['SNP1', 'G/A', 1, 100, 2, 2, 0, 0], ['SNP2', 'C/T', 1, 200, 2, 1, 0, 1]],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002', 'GBS003', 'GBS004'],
    )
    ibs_matrix = IbsSimilarity().run(genotypes).get()
    clusters = Clusters()
    clusters.add('method', 2, pd.DataFrame({'K=2': [1, 1, 2, 2]}, index=ibs_matrix.index))

    scores = Evaluation().run(ibs_matrix, clusters)

    assert scores.index.tolist() == [2]
    assert (config.PROCESSED_DATA_DIR / 'silhouette_scores.csv').is_file()
    assert 'scoring the clusters by silhouette' in capsys.readouterr().out
