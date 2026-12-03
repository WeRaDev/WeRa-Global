"""Export CountryCards YAML catalogs and Unity UiCardParameters into Unity Resources JSON."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
CARDS_DIR = ROOT / "data" / "cards"
CLASSES_PATH = ROOT / "data" / "classes.yaml"
DECKS_PATH = ROOT / "data" / "decks" / "us_vs_ru_vanilla_2014.yaml"
UNITY_RESOURCES = ROOT / "client" / "CountryCards.Unity" / "Assets" / "Resources"
OUTPUT_DIR = UNITY_RESOURCES / "CountryCards"
UICARD_ASSET_PATH = UNITY_RESOURCES / "UiCardParameters.asset"


def parse_uicard_parameters_asset(path: Path = UICARD_ASSET_PATH) -> dict[str, Any]:
    """Read upstream UiCardParameters.asset Unity YAML values into a clean JSON dict."""
    defaults: dict[str, Any] = {
        "disabledAlpha": 0.5,
        "hoverHeight": 1.0,
        "hoverRotation": False,
        "hoverScale": 1.3,
        "hoverSpeed": 15.0,
        "height": 0.12,
        "spacing": 0.0,
        "bentAngle": 20.0,
        "rotationSpeed": 20.0,
        "rotationSpeedP2": 500.0,
        "movementSpeed": 4.0,
        "scaleSpeed": 8.0,
        "startSizeWhenDraw": 0.05,
        "discardedSize": 0.5,
    }
    if not path.exists():
        return defaults
    raw = path.read_text(encoding="utf-8")
    for key in list(defaults.keys()):
        match = re.search(rf"^\s*{re.escape(key)}:\s*([0-9.\-]+)\s*$", raw, re.MULTILINE)
        if match:
            val = match.group(1)
            if isinstance(defaults[key], bool):
                defaults[key] = bool(int(float(val)))
            else:
                defaults[key] = float(val)
    return defaults


def export_all() -> dict[str, Path]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Cards (normalized for Unity JsonUtility + web client)
    all_cards: list[dict[str, Any]] = []
    for path in sorted(CARDS_DIR.rglob("*.yaml")):
        payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        for c in payload.get("cards", []):
            all_cards.append(
                {
                    "id": c["id"],
                    "name": c["name"],
                    "cardClass": c["class"],
                    "type": c["type"],
                    "cost": int(c["cost"]),
                    "attack": int(c.get("attack", 0)),
                    "health": int(c.get("health", 0)),
                    "durability": int(c.get("durability", 0)),
                    "rarity": c["rarity"],
                    "set": c["set"],
                    "tribe": c.get("tribe") or "",
                    "keywords": list(c.get("keywords") or []),
                    "roles": list(c.get("roles") or []),
                    "text": c.get("text") or "",
                    "flavor": c.get("flavor") or "",
                    "collectible": bool(c.get("collectible", True)),
                    "token": bool(c.get("token", False)),
                    "hs2014_analogue": c.get("hs2014_analogue") or "",
                    "meme_origin": c.get("meme_origin") or {},
                }
            )

    cards_out = OUTPUT_DIR / "cards.json"
    cards_out.write_text(
        json.dumps(
            {
                "ruleset_id": "hs2014-core-inspired-v0",
                "count": len(all_cards),
                "cards": all_cards,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # 2. Classes
    classes_raw = yaml.safe_load(CLASSES_PATH.read_text(encoding="utf-8"))
    classes_out = OUTPUT_DIR / "classes.json"
    classes_out.write_text(
        json.dumps(
            {
                "ruleset_id": classes_raw["ruleset_id"],
                "classes": [
                    {
                        "id": cls["id"],
                        "name": cls["name"],
                        "hero_name": cls.get("hero_name", cls["name"]),
                        "hero_alt": cls.get("hero_alt", ""),
                        "playable": bool(cls.get("playable", True)),
                        "hero_power": cls.get("hero_power"),
                    }
                    for cls in classes_raw["classes"]
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # 3. Matchup decks
    decks_raw = yaml.safe_load(DECKS_PATH.read_text(encoding="utf-8"))
    decks_out = OUTPUT_DIR / "decks.json"
    decks_out.write_text(
        json.dumps(
            {
                "ruleset_id": decks_raw["ruleset_id"],
                "matchup": decks_raw["matchup"],
                "us_deck": {
                    "classId": decks_raw["us_deck"]["class"],
                    "hero": decks_raw["us_deck"]["hero"],
                    "hero_power": decks_raw["us_deck"]["hero_power"],
                    "cards": decks_raw["us_deck"]["cards"],
                },
                "ru_deck": {
                    "classId": decks_raw["ru_deck"]["class"],
                    "hero": decks_raw["ru_deck"]["hero"],
                    "hero_power": decks_raw["ru_deck"]["hero_power"],
                    "cards": decks_raw["ru_deck"]["cards"],
                },
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # 4. UiCardParameters snapshot
    params = parse_uicard_parameters_asset()
    params_out = OUTPUT_DIR / "ui_card_parameters.json"
    params_out.write_text(json.dumps(params, indent=2) + "\n", encoding="utf-8")

    return {
        "cards": cards_out,
        "classes": classes_out,
        "decks": decks_out,
        "ui_card_parameters": params_out,
    }


def main() -> int:
    paths = export_all()
    cards_data = json.loads(paths["cards"].read_text(encoding="utf-8"))
    print(f"Exported {cards_data['count']} cards + classes + decks + UiCardParameters -> {OUTPUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
