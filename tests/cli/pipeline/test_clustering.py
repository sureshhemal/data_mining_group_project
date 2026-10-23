"""Clustering: each clustering method, run once for each K."""

import pandas as pd

from chile_pepper import config
from chile_pepper.cli.pipeline.clustering import Clustering


def test_saves_the_k_means_clusters_for_each_k(monkeypatch, capsys):
    monkeypatch.setattr('chile_pepper.cli.pipeline.clustering.CLUSTER_COUNTS', range(2, 4))
    genotypes = pd.DataFrame(
        [['SNP1', 'G/A', 1, 100, 1, 2, 3, 8, 9, 10]],
        columns=['rs#', 'alleles', 'chrom', 'pos', 'GBS001', 'GBS002', 'GBS003', 'GBS004', 'GBS005', 'GBS006'],
    )

    clusters = Clustering().run(genotypes, ibs_matrix=pd.DataFrame())

    assert list(clusters) == [2, 3]
    assert list(clusters[2]) == ['k-means']
    assert clusters[2]['k-means']['K=2'].tolist() in ([1, 1, 1, 2, 2, 2], [2, 2, 2, 1, 1, 1])

    assert (config.PROCESSED_DATA_DIR / 'k_means_clusters_k2.csv').is_file()
    assert (config.PROCESSED_DATA_DIR / 'k_means_clusters_k3.csv').is_file()
    assert not (config.PROCESSED_DATA_DIR / 'k_means_clusters_k4.csv').exists()
    output = capsys.readouterr().out
    assert 'clustering into 2 clusters' in output
    assert 'clustering into 3 clusters' in output
