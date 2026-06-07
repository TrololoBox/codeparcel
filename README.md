# CodeParcel

CodeParcel is a local script-first project packer for AI handoff.

It does **not** call any AI models.
It does **not** send anything over the network.
It only scans local files and generates text artifacts.

## Current status
- MVP implemented and verified.
- working commands: `inspect`, `map`, `dump`, `pack`.

## Why this project matters
CodeParcel is not just a helper script. It is a workflow tool for reducing friction in AI-assisted development.

In portfolio terms, it demonstrates:
- project-to-AI handoff thinking
- context compression without network dependency
- practical token-economy awareness
- respect for secret boundaries and noisy-repo reality

Short positioning:

`local AI handoff packaging tool for codebase mapping, dump generation, and context compression`

## Requirements
- Python 3.11+
- No external API keys required

## Quick start
```bash
python main.py inspect
python main.py pack
```

## Core UX
Run it from the project root.
If you do not pass a path, CodeParcel treats the current directory as the project root.

## Output
By default, CodeParcel writes into:
- `codeparcel-output/project_map.md`
- `codeparcel-output/project_dump.md`

You can override this with `--out <directory>`.

## Commands
### Inspect only
Preview what would be packed without generating files.
```bash
python main.py inspect
```

### Generate project map
```bash
python main.py map
```

### Generate project dump
```bash
python main.py dump
```

### Generate both (Pack)
```bash
python main.py pack
```

### Explicit path
```bash
python main.py pack ./MyProject
```

### Custom output directory
```bash
python main.py pack --out ./exports
```

### Include / exclude / extension filters
```bash
# Include specific patterns
python main.py pack --include "src/*" --include "README.md"

# Exclude specific patterns
python main.py pack --exclude "*.log" --exclude "docs/*"

# Restrict to specific extensions
python main.py pack --ext py --ext md
```

### Dump readability controls
```bash
# Sort by file size instead of path
python main.py dump --dump-order size

# Remove skipped-file markers from the dump for a cleaner output
python main.py dump --omit-skipped

# Combined
python main.py pack --dump-order size --omit-skipped
```

## What it does today
- **Recursive project scan**: Walks the directory tree starting from root.
- **Smart Filtering**: 
  - Default ignore rules for common garbage folders (`node_modules`, `.git`, `__pycache__`, etc.).
  - Max-file-size gating to avoid dumping huge logs or binaries.
  - Binary-file detection and skipping.
  - **Automatic Secret Skipping**: Files with suspicious names (`.env`, `*.pem`, `secrets.json`, etc.) are skipped by default to prevent accidental leakage.
- **Custom Overrides**: Support for glob-based include/exclude patterns and extension filters.
- **Readability Controls**: Order dump by path or size, and option to hide skipped sections.
- **Artifact Generation**:
  - `project_map.md`: A high-level project overview, tree, and summary.
  - `project_dump.md`: A full text dump of all included files in fenced code blocks.

## What it does not do
- No AI calls or model APIs.
- No GitHub/remote ingest.
- No web UI.
- No XML mode.
- No split-by-area exports.

## Notes
This is a packaging tool, not a security scanner. While it skips common secret filenames, always review your `project_dump.md` before sharing it with an external AI.

## Repository packaging note
For public release, generated sample outputs, cache folders, and internal implementation notes should be removed from the repository root or moved into a local archive/docs lane first.

This staging copy is already trimmed for GitHub publication and keeps only the source files needed for the MVP tool.
