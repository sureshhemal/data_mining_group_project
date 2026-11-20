"""AnomalyStability: each variety's votes when the settings change."""

import pandas as pd
import pytest

from chile_pepper import config
from chile_pepper.anomaly.anomaly_consensus import AnomalyConsensus
from chile_pepper.anomaly.anomaly_method import AnomalyMethod
from chile_pepper.anomaly.anomaly_stability import AnomalyStability
from chile_pepper.anomaly.isolation_forest import IsolationForest

VARIETIES = [f'GBS{number:03d}' for number in range(1, 13)]


@pytest.fixture
def genotypes() -> pd.DataFrame:
    rows = []
    for snp in range(6):
        alike = [2 if (snp + variety) % 3 else 1 for variety in range(11)]
        rows.append([f'SNP{snp}', 'G/A', 1, 100 * snp, *alike, 0])

    return pd.DataFrame(rows, columns=['rs#', 'alleles', 'chrom', 'pos', *VARIETIES])


@pytest.fixture
def scores(genotypes) -> pd.DataFrame:
    ranked = list(range(12, 0, -1))
    table = pd.DataFrame(
        {
            AnomalyMethod.CENTROID_DISTANCE: ranked,
            AnomalyMethod.KNN_DISTANCE: ranked,
            AnomalyMethod.LOF_5_NEIGHBORS: ranked[::-1],
            AnomalyMethod.LOF_10_NEIGHBORS: ranked,
        },
        index=pd.Index(VARIETIES, name='GBS id'),
    )

    return table.assign(**{AnomalyMethod.ISOLATION_FOREST: IsolationForest().run(genotypes).get()['score']})


@pytest.fixture
def ibs(ibs_on_a_line) -> pd.DataFrame:
    return ibs_on_a_line(*range(12))


def test_one_column_per_change_of_setting(scores, ibs, genotypes):
    stability = AnomalyStability().run(scores, ibs, genotypes).get()

    assert stability.columns.tolist() == [
        'as run',
        'top 10',
        'LOF (5 neighbors)',
        'forest seed 1',
        'forest seed 2',
        'forest seed 3',
        'forest seed 4',
    ]
    assert stability.index.tolist() == VARIETIES


def test_as_run_is_the_consensus_votes(scores, ibs, genotypes):
    stability = AnomalyStability().run(scores, ibs, genotypes).get()

    pd.testing.assert_series_equal(
        stability['as run'], AnomalyConsensus().run(scores, ibs).get()['votes'], check_names=False
    )


def test_a_wider_top_never_takes_a_vote_away(scores, ibs, genotypes):
    stability = AnomalyStability().run(scores, ibs, genotypes).get()

    assert (stability['top 10'] >= stability['as run']).all()


def test_lof_with_5_neighbors_votes_in_place_of_lof_with_10(scores, ibs, genotypes):
    stability = AnomalyStability().run(scores, ibs, genotypes).get()

    # LOF with 5 neighbors ranks the other way round, so GBS001's vote moves to GBS012
    assert stability.loc['GBS001', 'LOF (5 neighbors)'] == stability.loc['GBS001', 'as run'] - 1
    assert stability.loc['GBS012', 'LOF (5 neighbors)'] == stability.loc['GBS012', 'as run'] + 1


def test_input_not_modified(scores, ibs, genotypes):
    originals = scores.copy(), ibs.copy(), genotypes.copy()

    AnomalyStability().run(scores, ibs, genotypes)

    for given, original in zip((scores, ibs, genotypes), originals, strict=True):
        pd.testing.assert_frame_equal(given, original)


def test_saved_with_the_gbs_id_as_the_first_column(scores, ibs, genotypes):
    AnomalyStability().run(scores, ibs, genotypes).save()

    lines = (config.PROCESSED_DATA_DIR / 'anomaly_stability.csv').read_text(encoding='utf-8-sig').splitlines()
    assert lines[0].startswith('GBS id,as run,top 10,')
    assert len(lines) == 13
