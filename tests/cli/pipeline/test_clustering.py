"""Clustering: each clustering method, run once for each K."""

import pandas as pd

from chile_pepper import config
from chile_pepper.cli.pipeline.clustering import Clustering
from chile_pepper.relatedness.ibs_similarity import IbsSimilarity


def test_saves_the_clusters_of_each_method_for_each_k(monkeypatch, capsys):
    monkeypatch.setattr('chile_pepper.cli.pipeline.clustering.CLUSTER_COUNTS', range(2, 4))
    genotypes = pd.DataFrame(
        [['SNP1', 'G/A', 1, 100, 2, 2, 2, 0, 0, 0], ['SNP2', 'C/T', 1, 200, 2, 2, 1, 0, 0, 1]],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002', 'GBS003', 'GBS004', 'GBS005', 'GBS006'],
    )
    ibs_matrix = IbsSimilarity().run(genotypes).get()

    clusters = Clustering().run(genotypes, ibs_matrix)

    assert list(clusters) == [2, 3]
    assert list(clusters[2]) == ['k-means', 'UPGMA', 'spectral']
    for method in ('k-means', 'UPGMA', 'spectral'):
        assert clusters[2][method]['K=2'].tolist() in ([1, 1, 1, 2, 2, 2], [2, 2, 2, 1, 1, 1])

    for file_name in ('k_means_clusters', 'upgma_clusters', 'spectral_clusters'):
        assert (config.PROCESSED_DATA_DIR / f'{file_name}_k2.csv').is_file()
        assert (config.PROCESSED_DATA_DIR / f'{file_name}_k3.csv').is_file()
        assert not (config.PROCESSED_DATA_DIR / f'{file_name}_k4.csv').exists()
    output = capsys.readouterr().out
    assert 'clustering into 2 clusters' in output
    assert 'clustering into 3 clusters' in output
