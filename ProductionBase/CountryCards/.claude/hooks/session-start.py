#!/usr/bin/env python3
"""SessionStart hook adapted from CCGS session-start.sh: prints bounded checkpoint and active rigor config."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.studio_probe import cmd_status  # noqa: E402


def main() -> int:
    try:
        st = cmd_status(ROOT)
    except Exception:
        return 0
    print(
        f"[CountryCards] stage={st['stage']} rigor={st['rigor']} automation={st['automation']} "
        f"cards={st['cards_total']} unity_json={st['unity_json_sync']}"
    )
    for line in st["checkpoint"][:12]:
        print(f"  {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
