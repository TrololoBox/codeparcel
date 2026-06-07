from __future__ import annotations

import re
from pathlib import Path

from config import (
    DEFAULT_SUSPICIOUS_FILE_NAMES,
    DEFAULT_SUSPICIOUS_FILE_SUFFIXES,
    DEFAULT_SUSPICIOUS_NAME_TOKENS,
)

def is_binary_file(path: Path) -> bool:
    """Simple binary detection: read the first 1024 bytes and check for null bytes."""
    try:
        with open(path, "rb") as f:
            chunk = f.read(1024)
            return b"\x00" in chunk
    except OSError:
        return True


def is_suspicious_secret_filename(path: Path) -> bool:
    name = path.name.lower()
    stem = path.stem.lower()
    suffix = path.suffix.lower()

    if name in DEFAULT_SUSPICIOUS_FILE_NAMES:
        return True
    if suffix in DEFAULT_SUSPICIOUS_FILE_SUFFIXES:
        return True
    if any(token in name or token == stem for token in DEFAULT_SUSPICIOUS_NAME_TOKENS):
        return True
    return False


def get_language_hint(path: Path) -> str:
    ext = path.suffix.lower()
    mapping = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "React/JSX",
        ".ts": "TypeScript",
        ".tsx": "React/TSX",
        ".html": "HTML",
        ".css": "CSS",
        ".json": "JSON",
        ".md": "Markdown",
        ".yaml": "YAML",
        ".yml": "YAML",
        ".xml": "XML",
        ".cpp": "C++",
        ".c": "C",
        ".h": "C/C++ Header",
        ".cs": "C#",
        ".java": "Java",
        ".go": "Go",
        ".rs": "Rust",
        ".rb": "Ruby",
        ".php": "PHP",
        ".sh": "Shell",
        ".sql": "SQL",
        ".toml": "TOML",
        ".ini": "INI",
        ".cfg": "Config",
        ".conf": "Config",
    }
    return mapping.get(ext, "Unknown/Text")
