"""CLI entry point for jsonldiff."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from . import diff_files


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="jsonldiff",
        description="Compare two JSONL/NDJSON files by key field or line index.",
    )
    parser.add_argument("before", help="Path to the original JSONL file.")
    parser.add_argument("after", help="Path to the updated JSONL file.")
    parser.add_argument("-k", "--key", default=None, help="Record field to match rows on.")
    parser.add_argument("--json", action="store_true", help="Output diff as JSON.")
    args = parser.parse_args(argv)

    try:
        result = diff_files(args.before, args.after, key=args.key)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"jsonldiff: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print(
            f"{len(result.added)} added, {len(result.removed)} removed, {len(result.changed)} changed"
        )
        for k in result.added:
            print(f"+ {k}")
        for k in result.removed:
            print(f"- {k}")
        for k in result.changed:
            print(f"~ {k}")
    return 1 if result.has_changes else 0


if __name__ == "__main__":
    raise SystemExit(main())
