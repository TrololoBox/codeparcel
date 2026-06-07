from __future__ import annotations

from datetime import datetime
from pathlib import Path

from detectors import get_language_hint
from models import FileRecord, ScanSummary


def sort_included_records(records: list[FileRecord], dump_order: str) -> list[FileRecord]:
    included = [record for record in records if record.included]
    if dump_order == "size":
        return sorted(included, key=lambda item: (-item.size_bytes, str(item.relative_path).lower()))
    return sorted(included, key=lambda item: str(item.relative_path).lower())


def build_project_dump(
    summary: ScanSummary,
    output_path: Path | None = None,
    *,
    dump_order: str = "path",
    omit_skipped: bool = False,
) -> str:
    """Generates the project_dump.md content."""
    lines = []
    lines.append(f"# Project Code Dump: {summary.project_name}")
    lines.append("")
    lines.append(f"- **Root Path:** `{summary.root_path}`")
    lines.append(f"- **Generated At:** {datetime.now().isoformat()}")
    lines.append(f"- **Included Files:** {summary.included_files}")
    lines.append(f"- **Skipped Files:** {summary.skipped_files}")
    lines.append(f"- **Dump Order:** `{dump_order}`")
    lines.append(f"- **Skipped Sections:** `{'omitted' if omit_skipped else 'included'}`")
    lines.append("")

    if summary.skipped_reasons:
        lines.append("## Skipped Summary")
        for reason, count in sorted(summary.skipped_reasons.items(), key=lambda item: (-item[1], item[0])):
            lines.append(f"- `{reason}`: {count}")
        lines.append("")

    risk_files = []
    if risk_files:
        lines.append("## Warning Markers")
        lines.append("The following included files matched simple content-based secret-risk heuristics:")
        for record in risk_files:
            lines.append(f"- `{record.relative_path}`")
        lines.append("")

    included_records = sort_included_records(summary.records, dump_order)
    skipped_records = [record for record in summary.records if not record.included]

    for record in included_records:
        lines.append(f"## FILE: {record.relative_path}")
        lines.append(f"- size: {record.size_bytes} bytes")
        lines.append(f"- extension: {record.extension or '[no_ext]' }")
        lines.append(f"- language: {get_language_hint(record.absolute_path)}")
        try:
            content = record.absolute_path.read_text(encoding="utf-8", errors="ignore")
            lang_map = {
                '.py': 'python',
                '.js': 'javascript',
                '.ts': 'typescript',
                '.tsx': 'tsx',
                '.jsx': 'jsx',
                '.html': 'html',
                '.css': 'css',
                '.json': 'json',
                '.yaml': 'yaml',
                '.yml': 'yaml',
                '.md': 'markdown',
                '.cs': 'csharp',
                '.cpp': 'cpp',
                '.c': 'c',
                '.h': 'cpp',
                '.java': 'java',
                '.go': 'go',
                '.rs': 'rust',
                '.sh': 'bash',
                '.sql': 'sql',
            }
            lang = lang_map.get(record.extension, 'text')

            lines.append(f"```{lang}\n{content}\n```")
        except Exception as exc:
            lines.append(f"```text\nError reading file: {exc}\n```")

        lines.append("")

    if skipped_records and not omit_skipped:
        lines.append("## Skipped File Markers")
        lines.append("")
        for record in sorted(skipped_records, key=lambda item: str(item.relative_path).lower()):
            lines.append(f"## FILE: {record.relative_path} (SKIPPED: {record.reason})")
            lines.append("```text\n[File skipped by scanner]\n```")
            lines.append("")

    content = "\n".join(lines)
    if output_path:
        output_path.write_text(content, encoding="utf-8")

    return content
