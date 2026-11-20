"""The analyze command: loads the converted files, preprocesses the genotypes, then every later step."""

import numpy as np
import pandas as pd
import pytest
from typer.testing import CliRunner

from chile_pepper import config
from chile_pepper.cli.main import app

runner = CliRunner()


@pytest.fixture(autouse=True)
def cluster_counts_for_four_varieties(monkeypatch):
    monkeypatch.setattr('chile_pepper.cli.pipeline.clustering.CLUSTER_COUNTS', range(2, 4))


def processed_files() -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in config.PROCESSED_DATA_DIR.glob('*.csv')}


def test_analyze_loads_every_dataset():
    runner.invoke(app, ['convert'])

    result = runner.invoke(app, ['analyze'])

    assert result.exit_code == 0

    lines = result.output.splitlines()

    assert any('phenotypes.csv' in line and '4 rows × 5 columns' in line for line in lines)

    assert any('genotypes.csv' in line and '4 rows × 15 columns' in line for line in lines)


def test_analyze_creates_similarity_matrix():
    """Verify that analyze generates and saves the IBS matrix."""
    runner.invoke(app, ['convert'])

    result = runner.invoke(app, ['analyze'])

    assert result.exit_code == 0
    assert 'calculating IBS similarity' in result.output

    # Check that the CSV was created
    output = config.PROCESSED_DATA_DIR / 'ibs_similarity.csv'
    assert output.is_file()

    # Load the saved similarity matrix
    similarity = pd.read_csv(output, index_col=0)

    # The test dataset has four varieties
    assert similarity.shape == (4, 4)

    # Row and column labels must match
    assert similarity.index.tolist() == similarity.columns.tolist()

    matrix = similarity.to_numpy()

    # Verify mathematical properties
    assert np.allclose(matrix, matrix.T)
    assert np.allclose(np.diag(matrix), 1.0)
    assert np.all((matrix >= 0) & (matrix <= 1))


def test_analyze_saves_the_preprocessed_genotypes():
    runner.invoke(app, ['convert'])

    result = runner.invoke(app, ['analyze'])

    path = config.PROCESSED_DATA_DIR / 'preprocessed_genotypes.csv'
    saved = pd.read_csv(path, encoding='utf-8-sig').set_index('rs#')
    assert result.exit_code == 0
    assert list(saved.columns) == ['alleles', 'chrom', 'pos', 'GBS001', 'GBS002', 'GBS010', 'GBS011']
    assert 'SCM002812.1_12419' not in saved.index  # GBS011 is NN there
    # C/T: CT, CC, CC, TT
    assert saved.loc['SCM002812.1_13303', ['GBS001', 'GBS002', 'GBS010', 'GBS011']].tolist() == [1, 2, 2, 0]
    assert f'preprocessed_genotypes.csv {len(saved):6d} rows × 8 columns' in result.output


def test_analyze_saves_the_clusters_of_each_method_for_each_k():
    runner.invoke(app, ['convert'])

    result = runner.invoke(app, ['analyze'])

    assert result.exit_code == 0
    assert 'clustering into 2 clusters' in result.output
    assert (config.PROCESSED_DATA_DIR / 'k_means_clusters_k2.csv').is_file()
    assert (config.PROCESSED_DATA_DIR / 'k_means_clusters_k3.csv').is_file()
    assert (config.PROCESSED_DATA_DIR / 'upgma_clusters_k2.csv').is_file()
    assert (config.PROCESSED_DATA_DIR / 'upgma_clusters_k3.csv').is_file()
    assert (config.PROCESSED_DATA_DIR / 'spectral_clusters_k2.csv').is_file()
    assert (config.PROCESSED_DATA_DIR / 'spectral_clusters_k3.csv').is_file()


def test_analyze_saves_the_silhouette_score_of_each_method_for_each_k():
    runner.invoke(app, ['convert'])

    result = runner.invoke(app, ['analyze'])

    assert result.exit_code == 0
    assert 'scoring the clusters by silhouette' in result.output
    assert (config.PROCESSED_DATA_DIR / 'pca_coordinates.csv').is_file()
    assert (config.PROCESSED_DATA_DIR / 'pca_explained_variance.csv').is_file()
    scores = pd.read_csv(config.PROCESSED_DATA_DIR / 'silhouette_scores.csv', index_col='K', encoding='utf-8-sig')
    assert scores.index.tolist() == [2, 3]
    assert scores.columns.tolist() == ['k-means', 'UPGMA', 'spectral']


def test_analyze_saves_the_anomaly_scores_votes_and_checks():
    runner.invoke(app, ['convert'])

    result = runner.invoke(app, ['analyze'])

    assert result.exit_code == 0
    assert 'scoring the varieties for anomalies' in result.output
    path = config.PROCESSED_DATA_DIR / 'anomaly_consensus.csv'
    consensus = pd.read_csv(path, index_col='GBS id', encoding='utf-8-sig')
    assert consensus.index.tolist() == ['GBS001', 'GBS002', 'GBS010', 'GBS011']
    for file_name in ('anomaly_scores.csv', 'anomaly_stability.csv', 'anomaly_silhouette.csv'):
        assert (config.PROCESSED_DATA_DIR / file_name).is_file()


def test_analyze_writes_the_same_files_every_run():
    runner.invoke(app, ['convert'])

    first_run = runner.invoke(app, ['analyze'])
    first_files = processed_files()
    second_run = runner.invoke(app, ['analyze'])

    assert first_run.exit_code == 0
    assert second_run.exit_code == 0
    assert processed_files() == first_files


def test_analyze_before_convert_says_to_convert_first():
    result = runner.invoke(app, ['analyze'])

    assert result.exit_code == 1
    assert f'phenotypes.csv not found in {config.PROCESSED_DATA_DIR}' in result.output
    assert 'run `uv run chile-pepper convert`' in result.output
