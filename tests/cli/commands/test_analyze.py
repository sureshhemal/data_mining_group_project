"""The analyze command: runs the analysis on the converted files. For now, it loads them and preprocesses the genotypes."""

import pandas as pd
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


def test_analyze_saves_the_preprocessed_genotypes():
    runner.invoke(app, ["convert"])

    result = runner.invoke(app, ["analyze"])

    path = config.PROCESSED_DATA_DIR / "preprocessed_genotypes.csv"
    saved = pd.read_csv(path, encoding="utf-8-sig").set_index("rs#")
    assert result.exit_code == 0
    assert list(saved.columns) == ["alleles", "chrom", "pos", "GBS001", "GBS002", "GBS010", "GBS011"]
    assert "SCM002812.1_12419" not in saved.index  # GBS011 is NN there
    assert saved.loc["SCM002812.1_13303", ["GBS001", "GBS002", "GBS010", "GBS011"]].tolist() == [0, 2, 2, 1]
    assert f"preprocessed_genotypes.csv {len(saved):6d} SNPs × 8 columns" in result.output


def test_analyze_before_convert_says_to_convert_first():
    result = runner.invoke(app, ["analyze"])

    assert result.exit_code == 1
    assert f"phenotypes.csv not found in {config.PROCESSED_DATA_DIR}" in result.output
    assert "run `uv run chile-pepper convert`" in result.output
