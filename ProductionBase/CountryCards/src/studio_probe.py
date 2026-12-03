"""Zero-LLM deterministic project probes and read-guard helpers (adapted from Claude-Code-Game-Studios)."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
PROJECT_YAML = ROOT / "project.yaml"
PROJECT_LOCAL_YAML = ROOT / "project.local.yaml"
CARDS_DIR = ROOT / "data" / "cards"
DECKS_PATH = ROOT / "data" / "decks" / "us_vs_ru_vanilla_2014.yaml"
SIM_PATH = ROOT / "src" / "simulate_match.py"
UNITY_RES_DIR = ROOT / "client" / "CountryCards.Unity" / "Assets" / "Resources" / "CountryCards"
ACTIVE_STATE = ROOT / "production" / "session-state" / "active.md"
WEB_INDEX = ROOT / "client" / "web" / "index.html"

WATCHED_PREFIXES = (
    "KnowledgeBase/",
    "data/",
    "design/",
    "docs/",
    "production/session-state/",
)
NON_TEXT_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico", ".pdf", ".ipynb"}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_effective_config(root: Path = ROOT) -> dict[str, Any]:
    cfg: dict[str, Any] = {}
    py = root / "project.yaml"
    ply = root / "project.local.yaml"
    if py.is_file():
        cfg = yaml.safe_load(py.read_text(encoding="utf-8")) or {}
    if ply.is_file():
        local = yaml.safe_load(ply.read_text(encoding="utf-8")) or {}
        if isinstance(local, dict):
            cfg = _deep_merge(cfg, local)
    return cfg


def load_cards_raw(cards_dir: Path = CARDS_DIR) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for p in sorted(cards_dir.rglob("*.yaml")):
        payload = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        for c in payload.get("cards", []):
            cards.append(c)
    return cards


def extract_sections(path: Path) -> list[tuple[int, str]]:
    """Return line-numbered headings (markdown # or YAML card ids) without reading whole file into LLM context."""
    if not path.is_file():
        return []
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    out: list[tuple[int, str]] = []
    if path.suffix.lower() in (".yaml", ".yml"):
        for idx, line in enumerate(lines, start=1):
            m = re.match(r"^\s*-\s+id:\s*(\S+)", line)
            if m:
                out.append((idx, f"id: {m.group(1)}"))
            elif re.match(r"^[A-Za-z0-9_]+:\s*$", line):
                out.append((idx, line.strip()))
        return out

    fence_char = ""
    fence_len = 0
    for idx, line in enumerate(lines, start=1):
        stripped = line.lstrip(" ")
        if fence_char:
            if stripped.startswith(fence_char * fence_len) and stripped.strip(fence_char + " \t") == "":
                fence_char = ""
            continue
        m_fence = re.match(r"^(`{3,}|~{3,})", stripped)
        if m_fence:
            fence_char = m_fence.group(1)[0]
            fence_len = len(m_fence.group(1))
            continue
        if re.match(r"^#{1,6}\s+\S", line):
            out.append((idx, line.strip()))
    return out


def check_read_guard(rel_or_abs: str, bounded: bool = False, root: Path = ROOT) -> dict[str, Any]:
    cfg = load_effective_config(root)
    features = cfg.get("features") or {}
    guard_on = bool(features.get("read_guard", True))
    threshold_kb = int(features.get("read_guard_kb", 40))
    threshold_bytes = threshold_kb * 1024

    p = Path(rel_or_abs)
    resolved = p.resolve() if p.is_absolute() else (root / p).resolve()
    try:
        rel = resolved.relative_to(root.resolve()).as_posix()
        inside = True
    except ValueError:
        rel = rel_or_abs
        inside = False

    watched = inside and any(rel.startswith(pref) for pref in WATCHED_PREFIXES) and resolved.suffix.lower() not in NON_TEXT_EXTS
    size = resolved.stat().st_size if resolved.is_file() else -1
    large = guard_on and watched and (not bounded) and size > threshold_bytes
    sections = extract_sections(resolved) if large else []
    return {
        "guard": "on" if guard_on else "off",
        "threshold_bytes": threshold_bytes,
        "watched": watched,
        "path": rel,
        "size": size,
        "bounded": bounded,
        "large": large,
        "sections": sections,
    }


def extract_checkpoint(path: Path = ACTIVE_STATE) -> list[str]:
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    m = re.search(r"<!-- CHECKPOINT -->\s*(.*?)\s*<!-- /CHECKPOINT -->", text, re.DOTALL)
    if not m:
        return []
    return [ln.strip() for ln in m.group(1).splitlines() if ln.strip()]


def cmd_status(root: Path = ROOT) -> dict[str, Any]:
    cfg = load_effective_config(root)
    cards = load_cards_raw(root / "data" / "cards")
    by_class = Counter(c["class"] for c in cards)
    collectible = sum(1 for c in cards if c.get("collectible", True))

    yaml_mtimes = [p.stat().st_mtime for p in (root / "data" / "cards").rglob("*.yaml")]
    latest_yaml = max(yaml_mtimes) if yaml_mtimes else 0.0
    unity_cards = root / "client" / "CountryCards.Unity" / "Assets" / "Resources" / "CountryCards" / "cards.json"
    if not unity_cards.is_file():
        unity_sync = "missing"
    elif unity_cards.stat().st_mtime < latest_yaml:
        unity_sync = "stale"
    else:
        unity_sync = "fresh"

    modes = cfg.get("modes") or {}
    return {
        "project": (cfg.get("project") or {}).get("name", "CountryCards"),
        "stage": (cfg.get("project") or {}).get("stage", "unknown"),
        "rigor": modes.get("rigor", "minimal"),
        "automation": modes.get("automation", "guided"),
        "read_guard_kb": (cfg.get("features") or {}).get("read_guard_kb", 40),
        "cards_total": len(cards),
        "cards_collectible": collectible,
        "cards_tokens": len(cards) - collectible,
        "by_class": dict(sorted(by_class.items())),
        "unity_json_sync": unity_sync,
        "unity_editor": "present" if shutil.which("Unity") else "NOT_INSTALLED",
        "checkpoint": extract_checkpoint(root / "production" / "session-state" / "active.md"),
    }


def cmd_coverage(root: Path = ROOT) -> dict[str, Any]:
    cards = load_cards_raw(root / "data" / "cards")
    sim_src = (root / "src" / "simulate_match.py").read_text(encoding="utf-8")
    handled_ids = set(re.findall(r'["\']([a-z0-9_]+)["\']', sim_src))

    decks = yaml.safe_load((root / "data" / "decks" / "us_vs_ru_vanilla_2014.yaml").read_text(encoding="utf-8"))
    deck_ids = {e["id"] for side in ("us_deck", "ru_deck") for e in decks[side]["cards"]}

    vanilla_keywords = {"TauntWall", "GlowShield", "RushLane", "HiddenPlan"}
    covered: list[str] = []
    vanilla_ready: list[str] = []
    unwired_special: list[str] = []
    deck_unwired: list[str] = []

    for c in cards:
        cid = c["id"]
        text = (c.get("text") or "").strip()
        kws = set(c.get("keywords") or [])
        is_pure_vanilla = (c["type"] == "minion") and (not text or all(k in vanilla_keywords for k in kws) and len(text.split()) <= 3)
        if cid in handled_ids:
            covered.append(cid)
        elif is_pure_vanilla:
            vanilla_ready.append(cid)
        else:
            unwired_special.append(cid)
            if cid in deck_ids:
                deck_unwired.append(cid)

    return {
        "total_cards": len(cards),
        "explicitly_handled_in_sim": len(covered),
        "vanilla_or_keyword_ready": len(vanilla_ready),
        "unwired_special_text_cards": len(unwired_special),
        "active_deck_unwired": deck_unwired,
        "sample_unwired": unwired_special[:15],
    }


def cmd_balance(games: int = 0, seed: int = 2014, root: Path = ROOT) -> dict[str, Any]:
    cards = {c["id"]: c for c in load_cards_raw(root / "data" / "cards")}
    decks = yaml.safe_load((root / "data" / "decks" / "us_vs_ru_vanilla_2014.yaml").read_text(encoding="utf-8"))

    def curve(card_list: list[dict[str, Any]]) -> dict[str, int]:
        buckets = Counter(str(min(7, int(c["cost"]))) + ("+" if int(c["cost"]) >= 7 else "") for c in card_list)
        return {k: buckets[k] for k in ["0", "1", "2", "3", "4", "5", "6", "7+"] if buckets[k]}

    us_pool = [c for c in cards.values() if c["class"] == "us" and c.get("collectible", True)]
    ru_pool = [c for c in cards.values() if c["class"] == "ru" and c.get("collectible", True)]
    gl_pool = [c for c in cards.values() if c["class"] == "global" and c.get("collectible", True)]

    us_deck_cards = [cards[e["id"]] for e in decks["us_deck"]["cards"] for _ in range(int(e["copies"]))]
    ru_deck_cards = [cards[e["id"]] for e in decks["ru_deck"]["cards"] for _ in range(int(e["copies"]))]

    # Vanilla stat budget baseline: 2 * cost + 1
    outliers: list[dict[str, Any]] = []
    for c in sorted(cards.values(), key=lambda x: x["id"]):
        if not c.get("collectible", True) or c["type"] != "minion":
            continue
        cost = int(c["cost"])
        stat_sum = int(c.get("attack", 0)) + int(c.get("health", 0))
        budget = 2 * cost + 1
        delta = stat_sum - budget
        if delta >= 3 or delta <= -4:
            text_l = (c.get("text") or "").lower()
            kws = list(c.get("keywords") or [])
            note = "vanilla_outlier"
            if "costs (1) less" in text_l or "costs (0)" in text_l:
                note = "self-cost-discount"
            elif delta >= 3 and ("battle" in " ".join(kws).lower() or "enemy" in text_l or "opponent" in text_l or "discard" in text_l or "deals" in text_l):
                note = "intentional-drawback-overstat"
            elif kws or text_l:
                note = f"effect-budget ({','.join(kws) if kws else 'text'})"
            outliers.append({"id": c["id"], "cost": cost, "stats": f"{c.get('attack', 0)}/{c.get('health', 0)}", "delta_vs_vanilla": delta, "note": note})

    sim_summary: dict[str, Any] | None = None
    if games > 0:
        from src.simulate_match import Match, expand_deck

        us_list = expand_deck(decks["us_deck"]["cards"], cards, "us")
        ru_list = expand_deck(decks["ru_deck"]["cards"], cards, "ru")
        wins = Counter()
        turns: list[int] = []
        for idx in range(games):
            m = Match(cards, us_list, ru_list, seed=seed + idx)
            winner, log = m.run()
            wins[winner] += 1
            for line in reversed(log):
                if line.startswith("-- Turn "):
                    try:
                        turns.append(int(line.split()[2]))
                    except (IndexError, ValueError):
                        pass
                    break
        sim_summary = {
            "games": games,
            "seed_start": seed,
            "wins": dict(wins),
            "avg_turns": round(statistics.mean(turns), 2) if turns else 0,
        }

    return {
        "curves": {
            "us_class_25": curve(us_pool),
            "ru_class_25": curve(ru_pool),
            "global_neutral_153": curve(gl_pool),
            "us_deck_30": curve(us_deck_cards),
            "ru_deck_30": curve(ru_deck_cards),
        },
        "stat_budget_outliers": outliers[:20],
        "simulation": sim_summary,
    }


def find_headless_browser() -> str | None:
    env_browser = os.environ.get("PAGE_SHOT_BROWSER")
    if env_browser and (shutil.which(env_browser) or Path(env_browser).is_file()):
        return env_browser
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for path in candidates:
        if Path(path).is_file():
            return path
    for cmd in ("google-chrome", "chromium", "chromium-browser", "chrome-headless-shell"):
        found = shutil.which(cmd)
        if found:
            return found
    return None


def cmd_web_check(root: Path = ROOT) -> dict[str, Any]:
    html_path = root / "client" / "web" / "index.html"
    if not html_path.is_file():
        return {"status": "FAIL", "reason": "client/web/index.html missing"}

    # Check for disallowed emoji inside game code (CCGS emoji guard)
    raw = html_path.read_text(encoding="utf-8")
    emoji_hits = re.findall(r"[\U0001F300-\U0001FAFF\uFE0F]", raw)

    browser = find_headless_browser()
    if not browser:
        return {
            "status": "NOT ASSESSED",
            "reason": "no headless Chrome/Chromium/Edge installed locally",
            "html_bytes": html_path.stat().st_size,
            "emoji_in_code": len(emoji_hits),
        }

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        shot = tmp.name
    try:
        proc = subprocess.run(
            [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--no-first-run",
                "--window-size=1280,720",
                f"--screenshot={shot}",
                html_path.as_uri(),
            ],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        shot_ok = Path(shot).is_file() and Path(shot).stat().st_size > 0
        return {
            "status": "PASS" if (proc.returncode == 0 and shot_ok and not emoji_hits) else "CONCERNS",
            "browser": browser,
            "screenshot_bytes": Path(shot).stat().st_size if Path(shot).is_file() else 0,
            "emoji_in_code": len(emoji_hits),
        }
    except (OSError, subprocess.SubprocessError) as exc:
        return {"status": "NOT ASSESSED", "reason": str(exc), "emoji_in_code": len(emoji_hits)}
    finally:
        try:
            Path(shot).unlink(missing_ok=True)
        except OSError:
            pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CountryCards zero-LLM deterministic studio probes.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Compact project, card count, Unity JSON sync, and checkpoint summary")
    sub.add_parser("coverage", help="Audit which cards have explicit simulator logic vs vanilla/unwired")

    p_bal = sub.add_parser("balance", help="Check mana curves, stat-budget outliers, and optional batch winrate")
    p_bal.add_argument("--games", type=int, default=0, help="Optional simulated games to run (default 0)")
    p_bal.add_argument("--seed", type=int, default=2014)

    p_sec = sub.add_parser("sections", help="List line-numbered headings or YAML card IDs")
    p_sec.add_argument("path")

    p_rc = sub.add_parser("read-check", help="Evaluate 40 KB read-guard for a file path")
    p_rc.add_argument("path")
    p_rc.add_argument("--bounded", action="store_true")

    sub.add_parser("web-check", help="Verify web client (emoji scan + headless browser if available)")

    args = parser.parse_args(argv)
    if args.cmd == "status":
        print(json.dumps(cmd_status(), indent=2))
    elif args.cmd == "coverage":
        print(json.dumps(cmd_coverage(), indent=2))
    elif args.cmd == "balance":
        print(json.dumps(cmd_balance(games=args.games, seed=args.seed), indent=2))
    elif args.cmd == "sections":
        p = Path(args.path)
        resolved = p if p.is_absolute() else (ROOT / p)
        for ln, heading in extract_sections(resolved):
            print(f"{ln:5d}  {heading}")
    elif args.cmd == "read-check":
        res = check_read_guard(args.path, bounded=args.bounded)
        print(json.dumps(res, indent=2))
        return 2 if res["large"] else 0
    elif args.cmd == "web-check":
        print(json.dumps(cmd_web_check(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
