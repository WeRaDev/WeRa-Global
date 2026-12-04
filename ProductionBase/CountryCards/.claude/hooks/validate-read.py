#!/usr/bin/env python3
"""PreToolUse(Read) hook adapted from CCGS validate-read.sh: blocks unbounded >40KB reads with section lines."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.studio_probe import check_read_guard  # noqa: E402


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    if payload.get("tool_name") != "Read":
        return 0
    tool_input = payload.get("tool_input") or {}
    file_path = tool_input.get("file_path") or ""
    if not file_path:
        return 0
    bounded = bool(tool_input.get("offset") is not None or tool_input.get("limit") is not None)
    info = check_read_guard(file_path, bounded=bounded, root=ROOT)
    if not info["large"]:
        return 0

    kb = (info["size"] + 1023) // 1024
    bar_kb = info["threshold_bytes"] // 1024
    lines = [
        f"Read refused: {info['path']} is {kb} KB (over {bar_kb} KB read_guard_kb).",
        "Read the exact line range you need instead using offset/limit:",
    ]
    sections = info["sections"]
    if not sections:
        lines.append("  (no markdown headings or card ids found: read in bounded slices)")
    else:
        for ln, heading in sections[:40]:
            lines.append(f"  {ln:5d}  {heading}")
        if len(sections) > 40:
            lines.append(f"  ... and {len(sections) - 40} more (run python -m src.studio_probe sections {info['path']})")
    sys.stderr.write("\n".join(lines) + "\n")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
