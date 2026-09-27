"""The analyze command: runs the analysis on the converted files. For now, it loads them."""

from typer.testing import CliRunner

from chile_pepper import config
from chile_pepper.cli.main import app

runner = CliRunner()


def test_analyze_loads_every_dataset():
    runner.invoke(app, ["convert"])

    result = runner.invoke(app, ["analyze"])

    assert result.exit_code == 0
    assert "phenotypes.csv        4 rows × 5 columns" in result.output
    assert "genotypes.csv         4 rows × 15 columns" in result.output


def test_analyze_before_convert_says_to_convert_first():
    result = runner.invoke(app, ["analyze"])

    assert result.exit_code == 1
    assert f"phenotypes.csv not found in {config.PROCESSED_DATA_DIR}" in result.output
    assert "run `uv run chile-pepper convert`" in result.output
