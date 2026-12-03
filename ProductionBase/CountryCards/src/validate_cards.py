"""Validate CountryCards YAML catalogs against the v0 schema."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
CARDS_DIR = ROOT / "data" / "cards"
CLASSES_PATH = ROOT / "data" / "classes.yaml"

REQUIRED = {
    "id",
    "name",
    "class",
    "type",
    "cost",
    "rarity",
    "set",
    "text",
    "roles",
    "meme_origin",
}
TYPES = {"minion", "spell", "weapon"}
RARITIES = {"free", "common", "rare", "epic", "legendary"}
EVIDENCE = {"verified", "unverified", "hypothesis"}


def load_class_ids() -> set[str]:
    data = yaml.safe_load(CLASSES_PATH.read_text(encoding="utf-8"))
    return {c["id"] for c in data["classes"]}


def iter_card_files() -> list[Path]:
    return sorted(CARDS_DIR.rglob("*.yaml"))


def validate_card(card: dict[str, Any], class_ids: set[str], seen: set[str]) -> list[str]:
    errors: list[str] = []
    cid = card.get("id", "<missing>")

    missing = REQUIRED - set(card)
    if missing:
        errors.append(f"{cid}: missing fields {sorted(missing)}")

    if "id" in card:
        if card["id"] in seen:
            errors.append(f"{cid}: duplicate id")
        seen.add(card["id"])

    if card.get("type") not in TYPES:
        errors.append(f"{cid}: invalid type {card.get('type')!r}")

    if card.get("rarity") not in RARITIES:
        errors.append(f"{cid}: invalid rarity {card.get('rarity')!r}")

    if card.get("class") not in class_ids:
        errors.append(f"{cid}: unknown class {card.get('class')!r}")

    if not isinstance(card.get("cost"), int) or card["cost"] < 0:
        errors.append(f"{cid}: cost must be non-negative int")

    if not isinstance(card.get("roles"), list) or not card["roles"]:
        errors.append(f"{cid}: roles must be a non-empty list")

    origin = card.get("meme_origin") or {}
    if not isinstance(origin, dict):
        errors.append(f"{cid}: meme_origin must be a mapping")
    else:
        if not origin.get("summary"):
            errors.append(f"{cid}: meme_origin.summary required")
        if origin.get("evidence_status") not in EVIDENCE:
            errors.append(f"{cid}: meme_origin.evidence_status invalid")

    collectible = card.get("collectible", True)
    if collectible and not str(card.get("name", "")).strip():
        errors.append(f"{cid}: collectible cards need a name")
    if collectible and card.get("text") is None:
        errors.append(f"{cid}: text field required (may be empty string)")

    ctype = card.get("type")
    if ctype == "minion":
        for key in ("attack", "health"):
            if not isinstance(card.get(key), int) or card[key] < 0:
                errors.append(f"{cid}: minion {key} must be non-negative int")
    if ctype == "weapon":
        for key in ("attack", "durability"):
            if not isinstance(card.get(key), int) or card[key] < 0:
                errors.append(f"{cid}: weapon {key} must be non-negative int")

    return errors


def validate_all() -> list[str]:
    if not CLASSES_PATH.exists():
        return [f"missing classes file: {CLASSES_PATH}"]
    class_ids = load_class_ids()
    errors: list[str] = []
    seen: set[str] = set()
    files = iter_card_files()
    if not files:
        return ["no card YAML files found under data/cards"]

    for path in files:
        payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or "cards" not in payload:
            errors.append(f"{path}: expected mapping with 'cards' list")
            continue
        for card in payload["cards"]:
            if not isinstance(card, dict):
                errors.append(f"{path}: card entry is not a mapping")
                continue
            errors.extend(validate_card(card, class_ids, seen))
    return errors


def main() -> int:
    errors = validate_all()
    if errors:
        print("Card validation failed:")
        for err in errors:
            print(f"  - {err}")
        return 1
    files = iter_card_files()
    # recount
    total = 0
    for path in files:
        total += len(yaml.safe_load(path.read_text(encoding="utf-8"))["cards"])
    print(f"OK: {total} cards across {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
