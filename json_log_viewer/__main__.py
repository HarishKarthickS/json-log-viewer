from __future__ import annotations

import argparse
import sys
from pathlib import Path

from json_log_viewer.data.seed import default_sample_path, write_sample
from json_log_viewer.data.source import SourceError, read_all
from json_log_viewer.domain.filters import FilterSpec, parse_field_expr, priority_from_cli
from json_log_viewer.ui.table import dump_table


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jlv",
        description="Tail JSON logs in a compact journalctl-style table (gray/white/red/yellow PRI).",
        add_help=True,
    )
    parser.add_argument(
        "path",
        nargs="?",
        help="JSONL file (default: bundled samples/journal.jsonl)",
    )
    parser.add_argument(
        "-f",
        "--follow",
        action="store_true",
        help="keep reading as the file grows (default in TUI)",
    )
    parser.add_argument(
        "--no-follow",
        action="store_true",
        help="snapshot only",
    )
    parser.add_argument(
        "-p",
        "--priority",
        metavar="PRI",
        help="show this priority and more severe (debug|info|notice|warning|err|crit|alert|emerg)",
    )
    parser.add_argument(
        "--field",
        metavar="NAME=VALUE",
        help="keep rows whose field matches (unit=sshd, service=api, status=404)",
    )
    parser.add_argument(
        "-g",
        "--grep",
        metavar="NEEDLE",
        default="",
        help="case-insensitive substring on unit/message",
    )
    parser.add_argument(
        "--dump",
        action="store_true",
        help="print the compact table to stdout (no TUI)",
    )
    parser.add_argument(
        "--write-sample",
        action="store_true",
        help="rewrite samples/journal.jsonl and exit",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.write_sample:
        target = write_sample()
        print(target)
        return 0

    path = Path(args.path) if args.path else default_sample_path()
    field_name = field_value = None
    if args.field:
        try:
            field_name, field_value = parse_field_expr(args.field)
        except ValueError as exc:
            print(f"jlv: {exc}", file=sys.stderr)
            return 2

    spec = FilterSpec(
        min_priority=priority_from_cli(args.priority),
        field_name=field_name,
        field_value=field_value,
        needle=args.grep or "",
    )
    follow = True
    if args.no_follow:
        follow = False
    if args.follow:
        follow = True
    if args.dump:
        follow = False

    if args.dump:
        return _dump(path, spec, follow)

    from json_log_viewer.ui.app import JournalApp

    JournalApp(path=path, spec=spec, follow=follow).run()
    return 0


def _dump(path: Path, spec: FilterSpec, follow: bool) -> int:
    try:
        records = read_all(path)
    except SourceError as exc:
        sys.stdout.write(dump_table([], spec, path=str(path), follow=follow, error=str(exc)))
        return 1
    sys.stdout.write(dump_table(records, spec, path=str(path), follow=follow))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
