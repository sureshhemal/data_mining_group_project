"""OutputSaver: writes an Output to its file and says what it saved."""

import pandas as pd

from chile_pepper import config
from chile_pepper.cli.output_saver import OutputSaver
from chile_pepper.datasets.output import Output


def test_saves_the_table_under_the_outputs_file_name(capsys):
    table = pd.DataFrame({'rs#': ['SNP1', 'SNP2'], 'GBS001': [2, 0]})

    OutputSaver(config.PROCESSED_DATA_DIR).save(Output.PREPROCESSED_GENOTYPES, table)

    path = config.PROCESSED_DATA_DIR / 'preprocessed_genotypes.csv'
    pd.testing.assert_frame_equal(pd.read_csv(path, encoding='utf-8-sig'), table)
    assert capsys.readouterr().out.splitlines() == [
        'preprocessed_genotypes.csv      2 rows × 2 columns'.rjust(52),
        f'  saved to {path}',
    ]


def test_keep_index_keeps_the_row_labels():
    table = pd.DataFrame({'GBS001': [1.0]}, index=pd.Index(['GBS001'], name='GBS id'))

    OutputSaver(config.PROCESSED_DATA_DIR).save(Output.IBS_SIMILARITY, table, keep_index=True)

    path = config.PROCESSED_DATA_DIR / 'ibs_similarity.csv'
    assert path.read_text(encoding='utf-8-sig').splitlines() == ['GBS id,GBS001', 'GBS001,1.0']
