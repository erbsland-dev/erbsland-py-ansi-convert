#  Copyright (c) 2026 Tobias Erbsland - https://erbsland.dev
#  SPDX-License-Identifier: Apache-2.0


"""
Command line interface for erbsland-ansi-convert.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ._terminal import Terminal


def build_argument_parser() -> argparse.ArgumentParser:
    """Create the command line argument parser."""
    parser = argparse.ArgumentParser(
        prog="erbsland-ansi-convert",
        description="Convert ANSI terminal output into text, ANSI, or HTML.",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=("text", "ansi", "html"),
        default="ansi",
        help="Output format (default: ansi).",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Write output into FILE. Defaults to stdout.",
    )
    collapse_group = parser.add_mutually_exclusive_group()
    collapse_group.add_argument(
        "-c",
        "--collapse",
        dest="collapse",
        action="store_true",
        help="Enable collapse heuristic for normalized capture text.",
    )
    collapse_group.add_argument(
        "-C",
        "--no-collapse",
        dest="collapse",
        action="store_false",
        help="Disable collapse heuristic.",
    )
    parser.set_defaults(collapse=None)
    parser.add_argument(
        "input_file",
        metavar="INPUT",
        help="Input capture file path or '-' for stdin.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the command line interface."""
    args = build_argument_parser().parse_args(argv)
    terminal = Terminal()

    if args.input_file == "-":
        input_text = sys.stdin.read()
        terminal.write(
            input_text,
            collapse_capture_updates=(
                args.collapse if args.collapse is not None else False
            ),
        )
    else:
        terminal.writeFile(args.input_file, collapse_capture_updates=args.collapse)

    if args.format == "text":
        output_text = terminal.to_text()
    elif args.format == "html":
        output_text = terminal.to_html()
    else:
        output_text = terminal.to_ansi()

    if args.output:
        Path(args.output).write_text(output_text, encoding="utf-8")
    else:
        sys.stdout.write(output_text)
    return 0
