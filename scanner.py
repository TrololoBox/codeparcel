from __future__ import annotations

from fnmatch import fnmatch
from pathlib import Path

from config import (
    DEFAULT_IGNORED_DIR_NAMES,
    DEFAULT_IGNORED_FILE_NAMES,
    DEFAULT_IGNORED_FILE_SUFFIXES,
)
from models import FileRecord, ScanOptions, ScanSummary
from detectors import is_binary_file, is_suspicious_secret_filename


def matches_patterns(relative_path: Path, patterns: list[str]) -> bool:
    path_str = relative_path.as_posix()
    name = relative_path.name
    return any(fnmatch(path_str, pattern) or fnmatch(name, pattern) for pattern in patterns)


def should_skip_dir(path: Path, *, include_hidden: bool) -> tuple[bool, str | None]:
    name = path.name
    if not include_hidden and name.startswith("."):
        return True, "hidden_dir"
    if name in DEFAULT_IGNORED_DIR_NAMES:
        return True, "ignored_dir"
    return False, None


def should_skip_file(path: Path, relative_path: Path, *, include_hidden: bool, max_file_size: int, include_patterns: list[str], exclude_patterns: list[str], extensions: list[str]) -> tuple[bool, str | None]:
    name = path.name
    suffix = path.suffix.lower()

    if include_patterns and not matches_patterns(relative_path, include_patterns):
        return True, "not_included_pattern"
    if exclude_patterns and matches_patterns(relative_path, exclude_patterns):
        return True, "excluded_pattern"
    if extensions:
        normalized_extensions = {ext.lower() if ext.startswith('.') else f'.{ext.lower()}' for ext in extensions}
        if suffix not in normalized_extensions:
            return True, "filtered_extension"

    if not include_hidden and name.startswith("."):
        return True, "hidden_file"
    if name in DEFAULT_IGNORED_FILE_NAMES:
        return True, "ignored_file"
    if suffix in DEFAULT_IGNORED_FILE_SUFFIXES:
        return True, "ignored_suffix"
    if is_suspicious_secret_filename(path):
        return True, "secret_filename"

    try:
        size_bytes = path.stat().st_size
    except OSError:
        return True, "stat_error"

    if size_bytes > max_file_size:
        return True, "too_large"
    return False, None


def scan_project(options: ScanOptions) -> ScanSummary:
    root = options.root_path.resolve()
    summary = ScanSummary(project_name=root.name, root_path=root)

    for current_dir, dirnames, filenames in __import__("os").walk(root):
        current_path = Path(current_dir)
        if current_path != root:
            summary.discovered_dirs += 1

        kept_dirnames: list[str] = []
        for dirname in dirnames:
            child = current_path / dirname
            skip, reason = should_skip_dir(child, include_hidden=options.include_hidden)
            if skip:
                if reason:
                    summary.skipped_reasons[reason] = summary.skipped_reasons.get(reason, 0) + 1
                continue
            kept_dirnames.append(dirname)
        dirnames[:] = kept_dirnames

        for filename in filenames:
            summary.discovered_files += 1
            absolute_path = current_path / filename
            relative_path = absolute_path.relative_to(root)
            skip, reason = should_skip_file(
                absolute_path,
                relative_path,
                include_hidden=options.include_hidden,
                max_file_size=options.max_file_size,
                include_patterns=options.include_patterns,
                exclude_patterns=options.exclude_patterns,
                extensions=options.extensions,
            )

            size_bytes = 0
            try:
                size_bytes = absolute_path.stat().st_size
            except OSError:
                if reason is None:
                    reason = "stat_error"
                skip = True

            # Perform deeper detection for included files
            is_binary = False
            if not skip:
                is_binary = is_binary_file(absolute_path)
                if is_binary:
                    skip = True
                    reason = "binary_file"

            record = FileRecord(
                absolute_path=absolute_path,
                relative_path=relative_path,
                size_bytes=size_bytes,
                extension=absolute_path.suffix.lower(),
                included=not skip,
                reason=reason,
                is_binary=is_binary,
            )
            summary.records.append(record)

            if skip:
                summary.skipped_files += 1
                if reason:
                    summary.skipped_reasons[reason] = summary.skipped_reasons.get(reason, 0) + 1
                continue

            summary.included_files += 1
            summary.included_bytes += size_bytes

    summary.records.sort(key=lambda item: str(item.relative_path).lower())
    return summary
