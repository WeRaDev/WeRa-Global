import json
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path

import yaml

from src.export_uicard_data import export_all
from src.serve_uicard_web import InteractiveSession, create_handler
from src.simulate_match import DECKS_PATH, Match, expand_deck, load_all_cards, run_match
from src.studio_probe import check_read_guard, cmd_balance, cmd_coverage, cmd_status, cmd_web_check
from src.validate_cards import load_class_ids, validate_all


def test_classes_include_starter_countries():
    ids = load_class_ids()
    for expected in ("global", "us", "br", "jp", "ru", "gb", "fr", "de", "it", "kr"):
        assert expected in ids


def test_card_catalog_validates():
    errors = validate_all()
    assert errors == [], errors


def test_vanilla_2014_us_and_ru_complete_25_cards_each():
    cards = load_all_cards()
    us_collectible = [c for c in cards.values() if c["class"] == "us" and c.get("collectible", True)]
    ru_collectible = [c for c in cards.values() if c["class"] == "ru" and c.get("collectible", True)]
    assert len(us_collectible) == 25, f"expected 25 US cards, got {len(us_collectible)}"
    assert len(ru_collectible) == 25, f"expected 25 RU cards, got {len(ru_collectible)}"
    assert sum(1 for c in us_collectible if c["set"] == "vanilla_2014_basic") == 10
    assert sum(1 for c in us_collectible if c["set"] == "vanilla_2014_classic") == 15
    assert sum(1 for c in ru_collectible if c["set"] == "vanilla_2014_basic") == 10
    assert sum(1 for c in ru_collectible if c["set"] == "vanilla_2014_classic") == 15


def test_vanilla_2014_global_neutral_complete_153_collectible():
    cards = load_all_cards()
    basic_global = [c for c in cards.values() if c["class"] == "global" and c["set"] == "vanilla_2014_basic" and c.get("collectible", True)]
    classic_global = [c for c in cards.values() if c["class"] == "global" and c["set"] == "vanilla_2014_classic" and c.get("collectible", True)]
    assert len(basic_global) == 43, f"expected 43 Basic Global cards, got {len(basic_global)}"
    assert len(classic_global) == 110, f"expected 110 Classic Global cards, got {len(classic_global)}"
    assert sum(1 for c in classic_global if c["rarity"] == "common") == 40
    assert sum(1 for c in classic_global if c["rarity"] == "rare") == 36
    assert sum(1 for c in classic_global if c["rarity"] == "epic") == 10
    assert sum(1 for c in classic_global if c["rarity"] == "legendary") == 24
    vanilla_2014_collectible = sum(
        1
        for c in cards.values()
        if c.get("collectible", True) and c["set"] in ("vanilla_2014_basic", "vanilla_2014_classic")
    )
    assert vanilla_2014_collectible == 203
    collectible_total = sum(1 for c in cards.values() if c.get("collectible", True))
    assert collectible_total == 231  # 203 Vanilla 2014 + 28 starter cards for the 7 other classes
    assert len(cards) == 261


def test_us_vs_ru_vanilla_decks_legal_and_simulates():
    cards = load_all_cards()
    decks = yaml.safe_load(DECKS_PATH.read_text(encoding="utf-8"))
    us = expand_deck(decks["us_deck"]["cards"], cards, "us")
    ru = expand_deck(decks["ru_deck"]["cards"], cards, "ru")
    assert len(us) == 30
    assert len(ru) == 30
    winner, log = run_match(seed=2014)
    assert winner in ("US", "RU", "DRAW") or winner.startswith("TIME")
    assert any("=== RESULT:" in line for line in log)


def test_simultaneous_combat_and_armorsmith_lethal_trigger():
    cards = load_all_cards()
    m = Match(cards, [], [], seed=1, first_player="US")
    babushka = m.summon(m.ru, "ru_babushka_cabbage_leaf")  # 1/4 Armorsmith
    assert babushka is not None
    babushka.health = 1
    recruit_killer = m.summon(m.us, "gn_schengen_border_officer")  # 3/5
    assert recruit_killer is not None
    recruit_killer.can_attack = True
    m.minion_attack(m.us, m.ru, recruit_killer, babushka)
    assert babushka not in m.ru.board
    assert m.ru.armor == 1  # Armorsmith must still trigger +1 Armor on lethal hit
    assert recruit_killer.health == 4  # Took 1 simultaneous damage back


def test_uicard_json_exporter_and_web_session():
    paths = export_all()
    cards_json = json.loads(paths["cards"].read_text(encoding="utf-8"))
    params_json = json.loads(paths["ui_card_parameters"].read_text(encoding="utf-8"))
    assert cards_json["count"] == 261
    for key in ("disabledAlpha", "hoverHeight", "hoverScale", "bentAngle", "spacing", "movementSpeed"):
        assert key in params_json

    from http.server import ThreadingHTTPServer

    session = InteractiveSession(human_side="us", seed=2014)
    server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(session))
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as resp:
            html = resp.read().decode("utf-8")
            assert "CountryCards × UiCard" in html
            assert "KEYWORD_GLOSSARY" in html
            assert "copyParamsJson" in html
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/bootstrap") as resp:
            boot = json.loads(resp.read().decode("utf-8"))
            assert boot["state"]["turn"] == 1
            assert boot["ui_card_parameters"]["bentAngle"] == 20.0
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/end-turn",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            turn2 = json.loads(resp.read().decode("utf-8"))
            assert turn2["ok"] is True
            assert turn2["state"]["turn"] == 2
            assert turn2["state"]["player"]["max_mana"] == 2

        hp_req = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/hero-power",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(hp_req) as resp:
            hp_res = json.loads(resp.read().decode("utf-8"))
            assert hp_res["ok"] is True
            assert len(hp_res["state"]["player"]["board"]) >= 1

        # Advance to Turn 3 so summoned Patriot Recruit can attack enemy hero (or TauntWall) via /api/attack
        req3 = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/end-turn",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req3) as resp:
            turn3 = json.loads(resp.read().decode("utf-8"))
        ready_idx = next(
            (m["index"] for m in turn3["state"]["player"]["board"] if m["can_attack"]),
            None,
        )
        if ready_idx is not None:
            enemy_taunt = next(
                (m["index"] for m in turn3["state"]["enemy"]["board"] if "TauntWall" in m["keywords"]),
                None,
            )
            target = enemy_taunt if enemy_taunt is not None else "hero"
            atk_req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/attack",
                data=json.dumps({"attacker": ready_idx, "target": target}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(atk_req) as resp:
                atk_res = json.loads(resp.read().decode("utf-8"))
                assert atk_res["ok"] is True

        # Check /api/play after attacking using latest state
        latest = atk_res["state"] if ready_idx is not None else turn3["state"]
        hand = latest["player"]["hand"]
        playable_idx = next(
            (i for i, c in enumerate(hand) if c["cost"] <= latest["player"]["mana"]),
            None,
        )
        assert playable_idx is not None
        play_req = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/play",
            data=json.dumps({"hand_index": playable_idx}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(play_req) as resp:
            play_res = json.loads(resp.read().decode("utf-8"))
            assert play_res["ok"] is True
    finally:
        server.shutdown()
        server.server_close()


def test_ccgs_studio_probe_and_read_guard():
    st = cmd_status()
    assert st["rigor"] == "minimal"
    assert st["cards_total"] == 261
    assert st["unity_json_sync"] == "fresh"

    cov = cmd_coverage()
    assert cov["active_deck_unwired"] == []

    bal = cmd_balance(games=4, seed=2014)
    assert bal["simulation"]["games"] == 4
    assert sum(bal["curves"]["us_deck_30"].values()) == 30
    assert sum(bal["curves"]["ru_deck_30"].values()) == 30

    web = cmd_web_check()
    assert web["emoji_in_code"] == 0
    assert web["status"] in ("PASS", "NOT ASSESSED")

    # Read guard: >40KB unbounded read must fail with section hints; bounded read passes
    big_yaml = "data/cards/global_vanilla_2014_classic.yaml"
    blocked = check_read_guard(big_yaml, bounded=False)
    assert blocked["large"] is True
    assert len(blocked["sections"]) > 10
    allowed = check_read_guard(big_yaml, bounded=True)
    assert allowed["large"] is False

    hook_path = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "validate-read.py"
    res_block = subprocess.run(
        [sys.executable, str(hook_path)],
        input=json.dumps({"tool_name": "Read", "tool_input": {"file_path": big_yaml}}),
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_block.returncode == 2
    assert "Read refused:" in res_block.stderr

    res_ok = subprocess.run(
        [sys.executable, str(hook_path)],
        input=json.dumps({"tool_name": "Read", "tool_input": {"file_path": big_yaml, "offset": 1, "limit": 50}}),
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_ok.returncode == 0
