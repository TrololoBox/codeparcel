from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass(slots=True)
class ScanOptions:
    root_path: Path
    include_hidden: bool = False
    max_file_size: int = 256 * 1024
    include_patterns: list[str] = field(default_factory=list)
    exclude_patterns: list[str] = field(default_factory=list)
    extensions: list[str] = field(default_factory=list)


@dataclass(slots=True)
class FileRecord:
    absolute_path: Path
    relative_path: Path
    size_bytes: int
    extension: str
    included: bool
    reason: Optional[str] = None
    is_binary: bool = False


@dataclass(slots=True)
class ScanSummary:
    project_name: str
    root_path: Path
    discovered_files: int = 0
    included_files: int = 0
    skipped_files: int = 0
    discovered_dirs: int = 0
    included_bytes: int = 0
    records: list[FileRecord] = field(default_factory=list)
    skipped_reasons: dict[str, int] = field(default_factory=dict)
