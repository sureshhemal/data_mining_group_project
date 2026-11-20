"""AnomalyConsensus: each method flags its top n, and the flags are counted as votes."""

import pandas as pd
import pytest

from chile_pepper import config
from chile_pepper.anomaly.anomaly_consensus import AnomalyConsensus

VARIETIES = pd.Index(['GBS001', 'GBS002', 'GBS003', 'GBS004', 'GBS005'], name='GBS id')
VOTERS = ['first', 'second', 'third']


@pytest.fixture
def scores() -> pd.DataFrame:
    return pd.DataFrame(
        {
            'first': [9, 8, 1, 2, 3],
            'second': [9, 1, 8, 2, 3],
            'third': [9, 1, 2, 3, 8],
            'not voting': [1, 9, 9, 9, 9],
        },
        index=VARIETIES,
    )


def test_each_method_flags_its_top_n(scores, ibs_on_a_line):
    consensus = AnomalyConsensus(VOTERS, top=2).run(scores, ibs_on_a_line(0, 1, 5, 6, 12)).get()

    assert consensus['first'].tolist() == [True, True, False, False, False]
    assert consensus['second'].tolist() == [True, False, True, False, False]
    assert consensus['third'].tolist() == [True, False, False, False, True]


def test_only_the_voters_vote(scores, ibs_on_a_line):
    consensus = AnomalyConsensus(VOTERS, top=2).run(scores, ibs_on_a_line(0, 1, 5, 6, 12)).get()

    assert 'not voting' not in consensus.columns
    assert consensus['votes'].tolist() == [3, 1, 1, 0, 1]


def test_the_status_comes_from_the_votes(ibs_on_a_line):
    scores = pd.DataFrame(
        {
            'first': [9, 8, 7, 1, 0],
            'second': [9, 8, 1, 7, 0],
            'third': [9, 1, 8, 0, 7],
            'fourth': [9, 1, 1, 0, 8],
        },
        index=VARIETIES,
    )

    consensus = AnomalyConsensus(['first', 'second', 'third', 'fourth'], top=2).run(
        scores, ibs_on_a_line(0, 1, 5, 6, 12)
    )

    assert consensus.get()['votes'].tolist() == [4, 2, 1, 0, 1]
    assert consensus.get()['status'].tolist() == ['strong', 'moderate', 'weak', 'normal', 'weak']


def test_each_varietys_nearest_relative_and_their_ibs(scores, ibs_on_a_line):
    consensus = AnomalyConsensus(VOTERS, top=2).run(scores, ibs_on_a_line(0, 1, 5, 7, 12)).get()

    assert consensus['nearest relative'].tolist() == ['GBS002', 'GBS001', 'GBS004', 'GBS003', 'GBS004']
    assert consensus['IBS with nearest relative'].tolist() == pytest.approx([0.95, 0.95, 0.9, 0.9, 0.75])


def test_input_not_modified(scores, ibs_on_a_line):
    ibs = ibs_on_a_line(0, 1, 5, 6, 12)
    original_scores, original_ibs = scores.copy(), ibs.copy()

    AnomalyConsensus(VOTERS, top=2).run(scores, ibs)

    pd.testing.assert_frame_equal(scores, original_scores)
    pd.testing.assert_frame_equal(ibs, original_ibs)


def test_saved_with_the_gbs_id_as_the_first_column(scores, ibs_on_a_line):
    AnomalyConsensus(VOTERS, top=2).run(scores, ibs_on_a_line(0, 1, 5, 6, 12)).save()

    lines = (config.PROCESSED_DATA_DIR / 'anomaly_consensus.csv').read_text(encoding='utf-8-sig').splitlines()
    assert lines[0] == 'GBS id,first,second,third,votes,status,nearest relative,IBS with nearest relative'
    assert lines[1] == 'GBS001,True,True,True,3,strong,GBS002,0.95'
