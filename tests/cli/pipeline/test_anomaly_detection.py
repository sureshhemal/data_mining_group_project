"""AnomalyDetection: scores every variety by each method, counts the votes, and checks the result."""

import pandas as pd

from chile_pepper import config
from chile_pepper.cli.pipeline.anomaly_detection import AnomalyDetection
from chile_pepper.relatedness.clustering.clusters import Clusters
from chile_pepper.relatedness.ibs_similarity import IbsSimilarity
from chile_pepper.relatedness.pca.pca_coordinates import PcaCoordinates

VARIETIES = [f'GBS{number:03d}' for number in range(1, 9)]


def test_saves_the_scores_the_votes_and_the_checks(capsys):
    rows = []
    for snp in range(6):
        alike = [2 if (snp + variety) % 3 else 1 for variety in range(7)]
        rows.append([f'SNP{snp}', 'G/A', 1, 100 * snp, *alike, 0])
    genotypes = pd.DataFrame(rows, columns=['rs#', 'alleles', 'chrom', 'pos', *VARIETIES])
    ibs_matrix = IbsSimilarity().run(genotypes).get()
    clusters = Clusters()
    clusters.add('UPGMA', 3, pd.DataFrame({'K=3': [1, 1, 1, 1, 2, 2, 2, 2]}, index=ibs_matrix.index))

    consensus = AnomalyDetection().run(genotypes, ibs_matrix, PcaCoordinates().run(genotypes).get(), clusters)

    assert consensus.index.tolist() == VARIETIES
    assert consensus.columns.tolist()[-4:] == ['votes', 'status', 'nearest relative', 'IBS with nearest relative']
    for file_name in ('anomaly_scores', 'anomaly_consensus', 'anomaly_stability', 'anomaly_silhouette'):
        assert (config.PROCESSED_DATA_DIR / f'{file_name}.csv').is_file()
    output = capsys.readouterr().out
    assert 'scoring the varieties for anomalies' in output
    assert 'counting the votes for each variety' in output
    assert 'checking the anomalies' in output
    assert 'isolation forest' in output
