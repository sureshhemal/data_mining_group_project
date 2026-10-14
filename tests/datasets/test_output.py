"""Output: the file names analyze writes."""

from chile_pepper.datasets.output import Output


def test_each_output_is_its_csv_file_name():
    assert {output.name: output.value for output in Output} == {
        'PREPROCESSED_GENOTYPES': 'preprocessed_genotypes.csv',
        'IBS_SIMILARITY': 'ibs_similarity.csv',
    }


def test_an_output_prints_as_its_file_name():
    assert str(Output.IBS_SIMILARITY) == 'ibs_similarity.csv'
