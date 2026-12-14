"""Command-line entry point."""

import argparse
import json
from pathlib import Path

from .analysis import analyze


def main() -> None:
    parser = argparse.ArgumentParser(prog="ava-arch")
    commands = parser.add_subparsers(dest="command", required=True)
    analysis = commands.add_parser("analyze", help="analyze a UTF-8 character sequence")
    source = analysis.add_mutually_exclusive_group(required=True)
    source.add_argument("--text")
    source.add_argument("--script", type=Path, help="path to a UTF-8 text file")
    analysis.add_argument("--alpha", type=float, default=2.0)
    analysis.add_argument("--window-size", type=int, default=32)
    args = parser.parse_args()
    try:
        text = args.text if args.text is not None else args.script.read_text(encoding="utf-8")
        result = analyze(text, args.alpha, args.window_size)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
