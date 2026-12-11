# Copyright (c) Microsoft Corporation.
# Licensed under the MIT license.

"""``cu resolve`` and ``cu render`` — offline views of a saved analyze result.

Purely local: both read the JSON result written by ``cu analyze --format json|both``
and never call the service.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import rich_click as click

from cu_cli_core.rich_markdown import RichMarkdownError, resolve_ids

from ..errors import CuCliError, friendly_errors
from ..exit_codes import VALIDATION_FAILURE
from ..output import dump_json, dump_markdown


def _load_result(result: Path) -> dict:
    try:
        payload = json.loads(result.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise CuCliError(f"cannot read {result}: {exc}", exit_code=VALIDATION_FAILURE) from exc
    if not isinstance(payload, dict):
        raise CuCliError(
            f"{result} is not a cu analyze result.",
            hint="pass the file written by `cu analyze FILE --format both --output-file NAME`.",
            exit_code=VALIDATION_FAILURE,
        )
    return payload


@click.command(
    "resolve",
    help="Resolve Markdown anchors (s3, t0, f2, p30) to page + bounding box (+ context).",
    epilog="Ids come from `<!-- cu-anchor: ID -->` markers written by `cu analyze FILE "
           "--anchor-level coarse` (s3 = section 3, t0 = table 0, f2 = figure 2) or "
           "`--anchor-level paragraph` (also p30 = paragraph 30). RESULT is the matching "
           "JSON from --format both or json. Coordinates are in inches on the page; bbox = {page, x, y, w, h}.\n\n"
           "[white] [/white]\n\n"
           "[bold cyan]Common commands:[/bold cyan]\n\n"
           "[bold green]cu resolve[/bold green] [bold yellow]doc.json p30[/bold yellow]\n\n"
           "[white]\u00a0\u00a0Page, bbox and text of paragraph 30.[/white]\n\n"
           "[bold green]cu resolve[/bold green] [bold yellow]doc.json t0 f2[/bold yellow] "
           "[bold cyan]--around 1[/bold cyan]\n\n"
           "[white]\u00a0\u00a0Also the block (paragraph, table or figure) before and after each.[/white]",
)
@click.argument("result", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument("ids", nargs=-1, required=True, metavar="ID...")
@click.option("--around", type=click.IntRange(0, 50), default=0, metavar="N",
              help="Include N blocks (paragraphs, tables, figures) before and after (markdown order).")
@click.option("--text-chars", type=click.IntRange(0), default=400, metavar="N",
              help="Truncate returned text to N characters (0 = full text).")
@friendly_errors
def cmd_resolve(result: Path, ids: tuple[str, ...], around: int, text_chars: int) -> None:
    payload = _load_result(result)
    try:
        resolved = resolve_ids(
            payload, ids, around=around, text_chars=None if text_chars == 0 else text_chars,
        )
    except RichMarkdownError as exc:
        raise CuCliError(str(exc), exit_code=VALIDATION_FAILURE) from exc
    resolved["source"] = str(result)
    dump_json(resolved)


@click.command(
    "render",
    help="Render a saved analyze result (JSON) as Markdown, without a service call.",
    epilog="RESULT is the JSON from `cu analyze FILE --format json|both`. Use it to get the "
           "Markdown later or with another --anchor-level, without re-analyzing.\n\n"
           "[white] [/white]\n\n"
           "[bold cyan]Common commands:[/bold cyan]\n\n"
           "[bold green]cu render[/bold green] [bold yellow]doc.json[/bold yellow] "
           "[bold cyan]--anchor-level paragraph[/bold cyan]\n\n"
           "[white]\u00a0\u00a0Markdown with paragraph anchors (outside tables and figures), to stdout.[/white]",
)
@click.argument("result", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--anchor-level", type=click.Choice(["page", "coarse", "paragraph"]),
              default="page", show_default=True,
              help="page (page markers only), coarse (sections, tables, figures) or paragraph.")
@click.option("--output-file", type=click.Path(dir_okay=False, path_type=Path), default=None,
              help="Write the Markdown to this file (its path is printed) instead of stdout.")
@friendly_errors
def cmd_render(result: Path, anchor_level: str, output_file: Path | None) -> None:
    if output_file is not None and output_file.exists() and output_file.samefile(result):
        raise CuCliError(
            f"--output-file is the input result: {output_file}",
            hint="choose another file; the JSON result is not overwritten.",
            exit_code=VALIDATION_FAILURE,
        )
    dump_markdown(_load_result(result), out=output_file, level=anchor_level)
    if output_file is not None:
        sys.stdout.write(f"{output_file}\n")
