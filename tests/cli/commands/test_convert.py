"""The convert command: one CSV file per sheet, asking before it replaces any."""

from typer.testing import CliRunner

from chile_pepper import config
from chile_pepper.cli.main import app

runner = CliRunner()


def convert(*arguments, input=None):
    return runner.invoke(app, ['convert', *arguments], input=input)


def test_convert_writes_one_csv_per_sheet():
    result = convert()

    assert result.exit_code == 0
    assert (config.PROCESSED_DATA_DIR / 'phenotypes.csv').is_file()
    assert (config.PROCESSED_DATA_DIR / 'genotypes.csv').is_file()


def test_convert_says_what_it_wrote():
    result = convert()

    assert 'converting dataset.xlsx' in result.output
    assert 'phenotypes.csv        4 rows' in result.output
    assert 'genotypes.csv         4 rows' in result.output


def test_convert_asks_before_replacing_files_that_are_there():
    convert()
    phenotypes = config.PROCESSED_DATA_DIR / 'phenotypes.csv'
    phenotypes.write_text('kept')

    result = convert(input='n\n')

    assert result.exit_code == 1
    assert 'This replaces 2 files' in result.output
    assert phenotypes.read_text() == 'kept'


def test_convert_replaces_the_files_when_told_to_continue():
    convert()
    phenotypes = config.PROCESSED_DATA_DIR / 'phenotypes.csv'
    phenotypes.write_text('old')

    result = convert(input='y\n')

    assert result.exit_code == 0
    assert phenotypes.read_text() != 'old'


def test_convert_does_not_ask_when_forced():
    convert()

    result = convert('--force')

    assert result.exit_code == 0
    assert 'This replaces' not in result.output


def test_a_missing_workbook_is_explained_not_thrown(monkeypatch, tmp_path):
    monkeypatch.setattr(config, 'RAW_DATA_FILE', tmp_path / 'missing.xlsx')

    result = convert()

    assert result.exit_code == 1
    assert f'No workbook at {tmp_path / "missing.xlsx"}' in result.output
    assert 'set RAW_DATA_FILE in .env' in result.output
    assert result.exception is None or isinstance(result.exception, SystemExit)
