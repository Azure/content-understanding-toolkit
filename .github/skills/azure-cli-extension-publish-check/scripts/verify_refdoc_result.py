#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.

"""Fail when Azure CLI extension reference-document generation is empty or broken."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from xml.etree import ElementTree


_COMMAND_COUNT = re.compile(r"FOUND\s+(\d+)\s+command\(s\)\s+from the extension\.", re.IGNORECASE)
_FAILURE_MARKERS = (
    "Unable to load extension",
    "Traceback (most recent call last)",
    "ModuleNotFoundError",
    "ImportError",
)


def _command_words(name: str) -> list[str]:
    # The upstream generator strips "az " from parser names.
    words = name.casefold().split()
    return words[1:] if words[:1] == ["az"] else words


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate Azure CLI extension refdoc logs and generated XML."
    )
    parser.add_argument("--log", required=True, type=Path, help="Captured generator output.")
    parser.add_argument(
        "--output-dir", required=True, type=Path, help="Directory containing generated XML."
    )
    parser.add_argument(
        "--command-prefix",
        required=True,
        help="Command prefix expected in generated XML, for example 'az cu'.",
    )
    return parser.parse_args()


def main() -> int:
    args = _arguments()
    if not args.log.is_file():
        raise SystemExit(f"FAIL: refdoc log does not exist: {args.log}")
    if not args.output_dir.is_dir():
        raise SystemExit(f"FAIL: refdoc output directory does not exist: {args.output_dir}")

    log = args.log.read_text(encoding="utf-8", errors="replace")
    failures = [marker for marker in _FAILURE_MARKERS if marker.casefold() in log.casefold()]
    if failures:
        raise SystemExit("FAIL: refdoc log contains failure marker(s): " + ", ".join(failures))

    counts = [int(match) for match in _COMMAND_COUNT.findall(log)]
    if not counts:
        raise SystemExit("FAIL: refdoc log contains no extension command count")
    if max(counts) == 0:
        raise SystemExit("FAIL: refdoc generator found zero extension commands")

    xml_files = sorted(args.output_dir.rglob("*.xml"))
    if not xml_files:
        raise SystemExit(f"FAIL: no XML files generated under {args.output_dir}")

    prefix = _command_words(args.command_prefix)
    if not prefix:
        raise SystemExit("FAIL: command prefix must not be empty")

    command_nodes = 0
    for path in xml_files:
        try:
            root = ElementTree.parse(path).getroot()
        except ElementTree.ParseError as exc:
            raise SystemExit(f"FAIL: could not parse generated XML {path}: {exc}") from exc
        for command in root.iterfind(".//desc[@objtype='clicommand']"):
            for name in command.iterfind("./desc_signature/desc_addname"):
                words = _command_words("".join(name.itertext()))
                if words[: len(prefix)] == prefix:
                    command_nodes += 1
                    break
    if not command_nodes:
        raise SystemExit(
            f"FAIL: generated XML contains no clicommand with prefix: {args.command_prefix}"
        )

    print(
        "PASS: reference documentation contains "
        f"{max(counts)} loaded extension commands and {command_nodes} command nodes "
        f"across {len(xml_files)} XML file(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())