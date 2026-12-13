"""CLI for rag-chunk-profiler."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import profile_chunks


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-chunk-profiler", description="Profile chunk lengths, overlap, and boundaries."
    )
    p.add_argument("input", type=Path, help="JSONL chunks with text, or a text file")
    p.add_argument("--max-tokens", type=int)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _load_chunks(path):
    text = Path(path).read_text(encoding="utf-8")
    stripped = text.strip()
    if stripped.startswith("["):
        return json.loads(stripped)
    if stripped.startswith("{"):
        return [json.loads(line) for line in stripped.splitlines() if line.strip()]
    return [part for part in text.split("\n\n") if part.strip()]


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        profile = profile_chunks(_load_chunks(args.input), max_tokens=args.max_tokens)
        if args.format == "json":
            print(json.dumps(profile.to_dict(), indent=2))
        else:
            data = profile.to_dict()
            for key, value in data.items():
                print(f"{key}: {value}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
