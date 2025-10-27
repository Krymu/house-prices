from pathlib import Path
from typing import Annotated

import typer

from . import __version__

app = typer.Typer(help="House Prices CLI", no_args_is_help=True)


def _project_root() -> Path:
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "pyproject.toml").exists():
            return p
    return Path.cwd()


@app.command()
def version():
    """Print the package version (useful for reproducibility)."""
    typer.echo(f"house-prices {__version__}")


@app.command()
def ingest(
    competition: Annotated[
        str, typer.Option(help="Kaggle competition slug")
    ] = "house-prices-advanced-regression-techniques",
    out_dir: Annotated[
        Path | None,
        typer.Option(help="Where to put downloaded files (defaults to <project>/data/raw)"),
    ] = None,
    unzip: bool = typer.Option(True, help="Unzip the downloaded archive"),
    force: bool = typer.Option(False, help="Re-download even if files exist"),
):
    """Downloads the house prices dataset from kaggle"""
    if out_dir is None:
        out_dir = _project_root() / "data" / "raw"

    from .data.ingest import download_kaggle_competition

    download_kaggle_competition(competition=competition, out_dir=out_dir, unzip=unzip, force=force)
    typer.echo(f"Files available in: {out_dir.resolve()}")


@app.command()
def validate(
    csv_path: Annotated[Path, typer.Argument(help="Path to a CSV to validate")],
    show_cols: Annotated[bool, typer.Option(help="Print all column names")] = False,
    show_missing: Annotated[bool, typer.Option(help="Show columns with missing values")] = True,
    require_cols: Annotated[
        str | None, typer.Option(help="Comma-separated list of columns that must exist")
    ] = None,
):
    """Quick sanity checks for a CSV (rows, cols, missing)"""
    from .data.validate import quick_summary

    summary = quick_summary(csv_path)
    typer.echo(f"File: {summary.path}")
    typer.echo(f"Rows: {summary.rows} Cols: {summary.cols}")

    if show_cols:
        typer.echo("Columns:")
        for c in summary.columns:
            typer.echo(f"   - {c}")

    if show_missing:
        missing = {k: v for k, v in summary.missing_by_col.items() if v > 0}
        if missing:
            typer.echo("Columns with missing values (top 10):")
            for col, n in sorted(missing.items(), key=lambda kv: kv[1], reverse=True)[:10]:
                typer.echo(f"   - {col}: {n}")
        else:
            typer.echo("No missing values detected.")

    if require_cols:
        required = {c.strip() for c in require_cols.split(",") if c.strip()}
        missing = sorted(required - set(summary.columns))
        if missing:
            typer.echo("Missing required columns:")
            for c in missing:
                typer.echo(f"   - {c}")
        else:
            typer.echo("All required columns are present.")


if __name__ == "__main__":
    app()
