from pathlib import Path

import typer

from chile_pepper import config


# a missing workbook gets a plain message instead of a traceback
def the_workbook() -> Path:
    if not config.RAW_DATA_FILE.is_file():
        typer.echo(f'No workbook at {config.RAW_DATA_FILE}\nPut it there, or set RAW_DATA_FILE in .env to where it is.')
        raise typer.Exit(code=1)

    return config.RAW_DATA_FILE
