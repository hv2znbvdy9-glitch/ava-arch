"""Command-line interface for AVA-ARCH."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from .analysis import analyze_text


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ava-arch")
    commands = parser.add_subparsers(dest="command", required=True)
    analyze = commands.add_parser("analyze", help="analyze a UTF-8 text file or stdin")
    analyze.add_argument("input", help="path to a UTF-8 file, or '-' to read stdin")
    analyze.add_argument(
        "--renyi-alpha",
        type=float,
        default=2.0,
        help="positive Rényi entropy order (default: 2)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)

    try:
        text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        result = analyze_text(text, renyi_alpha=args.renyi_alpha)
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(str(error))

    json.dump(result.to_dict(), sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0
