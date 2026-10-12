"""The terminal app: which commands it has, and what each one is given."""

import typer

from chile_pepper import config
from chile_pepper.cli.commands.analyze import Analyze
from chile_pepper.cli.commands.convert import Convert
from chile_pepper.cli.settings import the_workbook

app = typer.Typer(help="Genetic relatedness and carotene prediction in chile peppers.")


@app.callback()
def main():
    """Keeps the commands as subcommands, so `chile-pepper convert` works."""


@app.command()
def convert(force: bool = typer.Option(False, "--force", "-f",
                                       help="Replace the files without asking first.")):
    """Copy each sheet of the workbook into its own CSV file, exactly as stored."""
    Convert(the_workbook(), config.PROCESSED_DATA_DIR, force).run()


@app.command()
def analyze():
    """Run the analysis on the converted CSV files. For now: load them and save the preprocessed genotypes."""
    Analyze(config.PROCESSED_DATA_DIR).run()


if __name__ == "__main__":
    app()
