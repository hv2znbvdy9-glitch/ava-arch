"""Command-line interface for common AVA-ARCH operations."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from ava_arch.api.main import analyze
from ava_arch.api.schemas import AnalysisRequest
from ava_arch.core.comparison_engine import compare_texts
from ava_arch.core.script_processor import generate_synthetic_text


def _read_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8-sig")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ava-arch")
    commands = parser.add_subparsers(dest="command", required=True)

    analyze_parser = commands.add_parser("analyze", help="analyze a UTF-8 text file")
    analyze_parser.add_argument("file")

    compare_parser = commands.add_parser("compare", help="compare two UTF-8 text files")
    compare_parser.add_argument("file1")
    compare_parser.add_argument("file2")

    generate_parser = commands.add_parser("generate", help="generate synthetic text")
    generate_parser.add_argument("count", type=int)
    generate_parser.add_argument("--alphabet", default="𓀀𓀁𓀂𓀃")
    generate_parser.add_argument("--seed", type=int)

    serve_parser = commands.add_parser("serve", help="run the HTTP API")
    serve_parser.add_argument("--host", default="127.0.0.1")
    serve_parser.add_argument("--port", type=int, default=8000)

    args = parser.parse_args(argv)
    if args.command == "analyze":
        print(json.dumps(analyze(AnalysisRequest(text=_read_text(args.file))), ensure_ascii=False, indent=2))
    elif args.command == "compare":
        print(json.dumps(compare_texts(_read_text(args.file1), _read_text(args.file2)), ensure_ascii=False, indent=2))
    elif args.command == "generate":
        try:
            print(generate_synthetic_text(args.alphabet, args.count, seed=args.seed))
        except ValueError as error:
            parser.error(str(error))
    elif args.command == "serve":
        if not 1 <= args.port <= 65535:
            parser.error("port must be between 1 and 65535")
        import uvicorn

        uvicorn.run("ava_arch.api.main:app", host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
