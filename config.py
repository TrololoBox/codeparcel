from __future__ import annotations

DEFAULT_OUTPUT_DIRNAME = "codeparcel-output"
DEFAULT_MAX_FILE_SIZE = 256 * 1024  # 256 KB for MVP scanner decisions

DEFAULT_IGNORED_DIR_NAMES = {
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    ".venv",
    "venv",
    "node_modules",
    "bin",
    "obj",
    "dist",
    "build",
    "__pycache__",
    DEFAULT_OUTPUT_DIRNAME,
}

DEFAULT_IGNORED_FILE_NAMES = {
    ".DS_Store",
    "Thumbs.db",
}

DEFAULT_IGNORED_FILE_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".pyd",
    ".class",
    ".dll",
    ".exe",
    ".so",
    ".dylib",
    ".zip",
    ".tar",
    ".gz",
    ".7z",
    ".rar",
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".ico",
    ".pdf",
    ".mp3",
    ".mp4",
    ".mov",
    ".avi",
    ".wav",
}

DEFAULT_SUSPICIOUS_FILE_NAMES = {
    ".env",
    ".env.local",
    ".env.development",
    ".env.production",
    ".npmrc",
    "id_rsa",
    "id_ed25519",
    "secrets.json",
    "secrets.yaml",
    "secrets.yml",
}

DEFAULT_SUSPICIOUS_FILE_SUFFIXES = {
    ".pem",
    ".key",
    ".pfx",
    ".p12",
    ".crt",
    ".cer",
    ".der",
    ".asc",
}

DEFAULT_SUSPICIOUS_NAME_TOKENS = {
    "secret",
    "secrets",
    "token",
    "apikey",
    "api_key",
    "private_key",
    "credentials",
    "credential",
}
