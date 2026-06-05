"""
cli.py
Command-line interface for path-norm using Typer.

Usage examples:
  path-norm "moderately differentiated adenocarcinoma with mucinous features"
  echo "DCIS, high grade" | path-norm -
  path-norm --file findings.txt --output markdown
  path-norm --file findings.txt --output json
"""

import sys
import json
from pathlib import Path
from typing import Optional

import typer
from typing_extensions import Annotated

from path_norm.normalizer import normalize_text, normalize_batch
from path_norm.formatter import print_rich, format_markdown, format_plain

app = typer.Typer(
    name="path-norm",
    help=(
        "Pathology Terminology Normalizer — normalize free-text pathology findings "
        "to WHO/SNOMED-aligned standard terms."
    ),
    add_completion=False,
)


OutputFormat = typer.Option("rich", help="Output format: rich | markdown | json | plain")


@app.command()
def normalize(
    text: Annotated[
        Optional[str],
        typer.Argument(help="Pathology text to normalize. Use '-' to read from stdin."),
    ] = None,
    file: Annotated[
        Optional[Path],
        typer.Option("--file", "-f", help="Path to a text file with one finding per line."),
    ] = None,
    output: Annotated[
        str,
        typer.Option("--output", "-o", help="Output format: rich | markdown | json | plain"),
    ] = "rich",
    timeout: Annotated[
        int,
        typer.Option("--timeout", "-t", help="API request timeout in seconds."),
    ] = 30,
) -> None:
    """
    Normalize pathology terminology to WHO/SNOMED-aligned standard terms.

    Accepts:
      - A text argument directly on the command line
      - '-' to read from stdin (pipe-friendly)
      - A file with --file (one finding per line, blank lines ignored)
    """

    # ── Resolve input source ──────────────────────────────────────────────────
    inputs: list[str] = []

    if file is not None:
        if not file.exists():
            typer.echo(f"Error: file not found: {file}", err=True)
            raise typer.Exit(code=1)
        raw_lines = file.read_text(encoding="utf-8").splitlines()
        inputs = [line.strip() for line in raw_lines if line.strip()]

    elif text == "-" or (text is None and not sys.stdin.isatty()):
        stdin_text = sys.stdin.read().strip()
        if not stdin_text:
            typer.echo("Error: no input received from stdin.", err=True)
            raise typer.Exit(code=1)
        inputs = [stdin_text]

    elif text:
        inputs = [text.strip()]

    else:
        typer.echo("Error: provide text as an argument, via --file, or pipe via stdin.", err=True)
        raise typer.Exit(code=1)

    if not inputs:
        typer.echo("Error: no non-empty input found.", err=True)
        raise typer.Exit(code=1)

    # ── Run normalization ─────────────────────────────────────────────────────
    try:
        if len(inputs) == 1:
            results = [normalize_text(inputs[0], timeout=timeout)]
        else:
            typer.echo(f"Normalizing {len(inputs)} finding(s)...", err=True)
            results = normalize_batch(inputs, timeout=timeout)
    except EnvironmentError as e:
        typer.echo(f"Configuration error: {e}", err=True)
        raise typer.Exit(code=1)
    except Exception as e:
        typer.echo(f"Error calling API: {e}", err=True)
        raise typer.Exit(code=1)

    # ── Render output ─────────────────────────────────────────────────────────
    fmt = output.lower()

    if fmt == "json":
        output_data = results if len(results) > 1 else results[0]
        typer.echo(json.dumps(output_data, indent=2))

    elif fmt == "markdown":
        for result in results:
            typer.echo(format_markdown(result))
            if len(results) > 1:
                typer.echo("\n---\n")

    elif fmt == "plain":
        for result in results:
            typer.echo(format_plain(result))
            if len(results) > 1:
                typer.echo("\n" + "=" * 40 + "\n")

    else:  # default: rich
        for result in results:
            print_rich(result)


def main() -> None:
    """Entry point for the path-norm command."""
    app()


if __name__ == "__main__":
    main()
