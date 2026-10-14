"""Dataset: the file names every stage agrees on."""

from chile_pepper.datasets.dataset import Dataset


def test_each_dataset_is_its_csv_file_name():
    assert {dataset.name: dataset.value for dataset in Dataset} == {
        'PHENOTYPES': 'phenotypes.csv',
        'GENOTYPES': 'genotypes.csv',
    }


def test_a_dataset_prints_as_its_file_name():
    assert str(Dataset.GENOTYPES) == 'genotypes.csv'
    assert f'{Dataset.PHENOTYPES} not found' == 'phenotypes.csv not found'
