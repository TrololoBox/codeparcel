from __future__ import annotations

from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

from detectors import get_language_hint
from models import FileRecord, ScanSummary


KEY_FILE_TOKENS = {
    "readme",
    "main",
    "index",
    "app",
    "config",
    "settings",
    "setup",
    "package",
    "requirements",
    "pyproject",
    "cargo",
    "dockerfile",
    "makefile",
    "compose",
    "solution",
    "program",
}

KEY_FILE_NAMES = {
    "readme.md",
    "package.json",
    "package-lock.json",
    "pyproject.toml",
    "requirements.txt",
    "dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "makefile",
    "program.cs",
}


def format_bytes(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"
    return f"{size_bytes / (1024 * 1024):.2f} MB"


def generate_project_tree(summary: ScanSummary) -> str:
    tree: dict[str, Any] = {}
    for record in summary.records:
        if not record.included:
            continue
        parts = record.relative_path.parts
        current = tree
        for part in parts[:-1]:
            current = current.setdefault(part, {})
        current[record.relative_path.name] = True

    def recurse(node: Any, indent: str = "") -> list[str]:
        lines: list[str] = []
        sorted_keys = sorted(node.keys(), key=lambda key: (not isinstance(node[key], dict), key.lower()))
        for i, key in enumerate(sorted_keys):
            is_last = i == len(sorted_keys) - 1
            prefix = "\\-- " if is_last else "+-- "
            lines.append(f"{indent}{prefix}{key}")
            if isinstance(node[key], dict):
                new_indent = indent + ("    " if is_last else "|   ")
                lines.extend(recurse(node[key], new_indent))
        return lines

    return "\n".join(recurse(tree)) or "[no included files]"


def get_top_extensions(summary: ScanSummary, limit: int = 8) -> list[tuple[str, int]]:
    counter = Counter((record.extension or "[no_ext]") for record in summary.records if record.included)
    return counter.most_common(limit)


def get_key_files(summary: ScanSummary, limit: int = 20) -> list[FileRecord]:
    result: list[FileRecord] = []
    for record in summary.records:
        if not record.included:
            continue
        name = record.relative_path.name.lower()
        stem = record.relative_path.stem.lower()
        if name in KEY_FILE_NAMES or stem in KEY_FILE_TOKENS or any(token in name for token in KEY_FILE_TOKENS):
            result.append(record)
    result.sort(key=lambda item: (len(item.relative_path.parts), str(item.relative_path).lower()))
    return result[:limit]


def get_large_files(summary: ScanSummary, limit: int = 8) -> list[FileRecord]:
    included = [record for record in summary.records if record.included]
    return sorted(included, key=lambda item: (-item.size_bytes, str(item.relative_path).lower()))[:limit]


def build_project_map(summary: ScanSummary, output_path: Path | None = None) -> str:
    lines: list[str] = []
    lines.append(f"# Project Map: {summary.project_name}")
    lines.append("")
    lines.append(f"- **Root Path:** `{summary.root_path}`")
    lines.append(f"- **Generated At:** {datetime.now().isoformat()}")
    lines.append(f"- **Included Size:** {format_bytes(summary.included_bytes)}")
    lines.append("")

    lines.append("## Summary")
    lines.append(f"- Discovered Directories: {summary.discovered_dirs}")
    lines.append(f"- Discovered Files: {summary.discovered_files}")
    lines.append(f"- Included Files: {summary.included_files}")
    lines.append(f"- Skipped Files: {summary.skipped_files}")
    lines.append("")

    top_extensions = get_top_extensions(summary)
    if top_extensions:
        lines.append("### Top Extensions")
        for ext, count in top_extensions:
            lines.append(f"- `{ext}`: {count}")
        lines.append("")

    if summary.skipped_reasons:
        lines.append("### Skipped Reasons")
        for reason, count in sorted(summary.skipped_reasons.items(), key=lambda item: (-item[1], item[0])):
            lines.append(f"- `{reason}`: {count}")
        lines.append("")

    risk_files = []
    large_files = get_large_files(summary)
    if risk_files or large_files:
        lines.append("## Warnings")
        if risk_files:
            lines.append("### Potential Secret Risks")
            for rf in risk_files:
                lines.append(f"- `{rf.relative_path}`")
            lines.append("")
        if large_files:
            lines.append("### Largest Included Files")
            for record in large_files:
                lines.append(f"- `{record.relative_path}` - {format_bytes(record.size_bytes)}")
            lines.append("")

    lines.append("## Project Structure")
    lines.append("```text")
    lines.append(generate_project_tree(summary))
    lines.append("```")
    lines.append("")

    key_files = get_key_files(summary)
    if key_files:
        lines.append("## Key Files")
        for record in key_files:
            lines.append(f"- `{record.relative_path}` ({get_language_hint(record.absolute_path)})")
        lines.append("")

    lines.append("## Notes")
    lines.append("- This map reflects included files after default ignore/filter rules.")
    lines.append("- Use `project_dump.md` for full file contents.")

    content = "\n".join(lines)
    if output_path:
        output_path.write_text(content, encoding="utf-8")
    return content
