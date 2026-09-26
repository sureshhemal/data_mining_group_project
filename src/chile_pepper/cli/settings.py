"""Settings turned into values a command can use, or a plain message and a non-zero exit.

A missing file is the one kind of failure the terminal should explain rather than throw
a traceback at, so the commands ask for their settings here instead of reading config.
"""

from pathlib import Path

import typer

from chile_pepper import config


def the_workbook() -> Path:
    """The workbook to read, once it is known to exist."""
    if not config.RAW_DATA_FILE.is_file():
        typer.echo(f"No workbook at {config.RAW_DATA_FILE}\n"
                   "Put it there, or set RAW_DATA_FILE in .env to where it is.")
        raise typer.Exit(code=1)

    return config.RAW_DATA_FILE
