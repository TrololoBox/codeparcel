from __future__ import annotations

import argparse
import json
from pathlib import Path

from config import DEFAULT_MAX_FILE_SIZE, DEFAULT_OUTPUT_DIRNAME
from models import ScanOptions
from scanner import scan_project


def resolve_root(path_arg: str | None) -> Path:
    return Path(path_arg).resolve() if path_arg else Path.cwd().resolve()


def resolve_output_dir(out_arg: str | None) -> Path:
    return Path(out_arg).resolve() if out_arg else (Path.cwd() / DEFAULT_OUTPUT_DIRNAME).resolve()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="codeparcel",
        description="Package a local project into text artifacts for external AI handoff.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    def add_common_arguments(cmd: argparse.ArgumentParser) -> None:
        cmd.add_argument("path", nargs="?", help="Project root path. Defaults to current directory.")
        cmd.add_argument("--out", help="Output directory. Defaults to ./codeparcel-output in current working directory.")
        cmd.add_argument("--include-hidden", action="store_true", help="Include hidden files and directories.")
        cmd.add_argument("--include", action="append", default=[], help="Glob pattern to include. Can be repeated.")
        cmd.add_argument("--exclude", action="append", default=[], help="Glob pattern to exclude. Can be repeated.")
        cmd.add_argument("--ext", action="append", default=[], help="Restrict to file extension(s). Example: --ext py --ext md")
        cmd.add_argument(
            "--max-file-size",
            type=int,
            default=DEFAULT_MAX_FILE_SIZE,
            help="Maximum included file size in bytes.",
        )
        cmd.add_argument("--dump-order", choices=["path", "size"], default="path", help="Ordering for files in project_dump.md.")
        cmd.add_argument("--omit-skipped", action="store_true", help="Do not include skipped-file marker sections in project_dump.md.")

    for name in ("pack", "map", "dump", "inspect"):
        sub = subparsers.add_parser(name)
        add_common_arguments(sub)

    return parser


def build_scan_options(args: argparse.Namespace) -> ScanOptions:
    return ScanOptions(
        root_path=resolve_root(args.path),
        include_hidden=args.include_hidden,
        max_file_size=args.max_file_size,
        include_patterns=list(args.include or []),
        exclude_patterns=list(args.exclude or []),
        extensions=list(args.ext or []),
    )


def command_inspect(args: argparse.Namespace) -> int:
    summary = scan_project(build_scan_options(args))
    top_extensions: dict[str, int] = {}
    for record in summary.records:
        if not record.included:
            continue
        ext = record.extension or "[no_ext]"
        top_extensions[ext] = top_extensions.get(ext, 0) + 1
    payload = {
        "project_name": summary.project_name,
        "root_path": str(summary.root_path),
        "discovered_dirs": summary.discovered_dirs,
        "discovered_files": summary.discovered_files,
        "included_files": summary.included_files,
        "skipped_files": summary.skipped_files,
        "included_bytes": summary.included_bytes,
        "skipped_reasons": summary.skipped_reasons,
        "top_extensions": dict(sorted(top_extensions.items(), key=lambda item: (-item[1], item[0]))[:10]),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def command_map(args: argparse.Namespace) -> int:
    summary = scan_project(build_scan_options(args))
    from mapper import build_project_map

    out_dir = resolve_output_dir(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "project_map.md"
    build_project_map(summary, out_path)
    print(f"Project map generated: {out_path}")
    return 0


def command_dump(args: argparse.Namespace) -> int:
    summary = scan_project(build_scan_options(args))
    from dumper import build_project_dump

    out_dir = resolve_output_dir(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "project_dump.md"
    build_project_dump(summary, out_path, dump_order=args.dump_order, omit_skipped=args.omit_skipped)
    print(f"Project dump generated: {out_path}")
    return 0


def command_pack(args: argparse.Namespace) -> int:
    summary = scan_project(build_scan_options(args))
    from mapper import build_project_map
    from dumper import build_project_dump

    out_dir = resolve_output_dir(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    build_project_map(summary, out_dir / "project_map.md")
    build_project_dump(
        summary,
        out_dir / "project_dump.md",
        dump_order=args.dump_order,
        omit_skipped=args.omit_skipped,
    )

    print(f"Project packed into: {out_dir}")
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "inspect":
        return command_inspect(args)
    if args.command == "map":
        return command_map(args)
    if args.command == "dump":
        return command_dump(args)
    if args.command == "pack":
        return command_pack(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
