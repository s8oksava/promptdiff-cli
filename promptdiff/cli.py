'''Command line entry point for promptdiff.'''
from __future__ import annotations

import argparse
import json
import sys

from .diff import compare_files, format_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='promptdiff',
        description='Compare prompt revisions and flag removed constraints.',
    )
    parser.add_argument('old', help='older prompt revision')
    parser.add_argument('new', help='newer prompt revision')
    parser.add_argument('--json', action='store_true', help='emit machine-readable JSON')
    parser.add_argument(
        '--fail-on-removed',
        action='store_true',
        help='exit 3 when a constraint line disappears',
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = compare_files(args.old, args.new)
    except OSError as exc:
        print(f'promptdiff: {exc}', file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(format_text(result))
    if args.fail_on_removed and result['removed_constraints']:
        return 3
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
