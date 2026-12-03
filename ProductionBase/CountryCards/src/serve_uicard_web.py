"""Playable local web server implementing ycarowr/UiCard mechanics over the CountryCards 2014 Match engine."""

from __future__ import annotations

import argparse
import json
import random
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

from src.export_uicard_data import parse_uicard_parameters_asset
from src.simulate_match import DECKS_PATH, Match, Player, expand_deck, load_all_cards

ROOT = Path(__file__).resolve().parents[1]
WEB_HTML = ROOT / "client" / "web" / "index.html"


class InteractiveSession:
    """Wraps Match for turn-by-turn human vs AI play via the UiCard web client."""

    def __init__(self, human_side: str = "us", seed: int | None = None):
        self.cards = load_all_cards()
        self.decks = yaml.safe_load(DECKS_PATH.read_text(encoding="utf-8"))
        self.human_side = human_side if human_side in ("us", "ru") else "us"
        self.seed = seed if seed is not None else random.randint(1000, 99999)
        self.reset(self.human_side, self.seed)

    def reset(self, human_side: str = "us", seed: int | None = None) -> dict[str, Any]:
        self.human_side = human_side if human_side in ("us", "ru") else "us"
        self.seed = seed if seed is not None else random.randint(1000, 99999)
        us_deck = expand_deck(self.decks["us_deck"]["cards"], self.cards, "us")
        ru_deck = expand_deck(self.decks["ru_deck"]["cards"], self.cards, "ru")

        # Keep human starting first or randomized? Give human P1 for crisp immediate play, or coin flip
        self.match = Match(self.cards, us_deck, ru_deck, seed=self.seed, first_player=self.human_side.upper())
        p1, p2 = self.match.order
        self.match.say("=== Interactive UiCard Match Started ===")
        self.match.say(f"You play {p1.name} ({p1.hero_name}) vs AI {p2.name} ({p2.hero_name}).")
        self.match.draw(p1, 3, quiet=True)
        self.match.draw(p2, 4, quiet=True)
        self.match.mulligan(p1)
        self.match.mulligan(p2)
        p2.hand.append("token_spare_hour")

        self.match.turn = 1
        self.match.start_turn(p1)
        return self.snapshot()

    @property
    def human(self) -> Player:
        return self.match.us if self.human_side == "us" else self.match.ru

    @property
    def ai(self) -> Player:
        return self.match.ru if self.human_side == "us" else self.match.us

    def _serialize_card(self, cid: str) -> dict[str, Any]:
        c = self.cards[cid]
        return {
            "id": cid,
            "name": c["name"],
            "cardClass": c["class"],
            "type": c["type"],
            "cost": int(c["cost"]),
            "attack": int(c.get("attack", 0)),
            "health": int(c.get("health", 0)),
            "durability": int(c.get("durability", 0)),
            "rarity": c["rarity"],
            "tribe": c.get("tribe") or "",
            "keywords": list(c.get("keywords") or []),
            "text": c.get("text") or "",
            "flavor": c.get("flavor") or "",
            "hs2014_analogue": c.get("hs2014_analogue") or "",
        }

    def _serialize_board_minion(self, owner: Player, idx: int) -> dict[str, Any]:
        m = owner.board[idx]
        c = self.cards.get(m.card_id, {})
        return {
            "index": idx,
            "card_id": m.card_id,
            "name": m.name,
            "attack": self.match.effective_attack(m, owner),
            "base_attack": m.attack,
            "health": m.health,
            "max_health": m.max_health,
            "keywords": sorted(m.keywords),
            "can_attack": bool(m.can_attack and not m.cant_attack),
            "cant_attack": m.cant_attack,
            "glow": m.glow,
            "muted": m.muted,
            "text": c.get("text") or "",
            "flavor": c.get("flavor") or "",
            "cardClass": c.get("class", owner.class_id),
        }

    def _serialize_player(self, p: Player, include_hand_details: bool) -> dict[str, Any]:
        weapon = None
        if p.weapon:
            weapon = {
                "card_id": p.weapon.card_id,
                "name": p.weapon.name,
                "attack": p.weapon.attack,
                "durability": p.weapon.durability,
            }
        hero_can_attack = (
            self.match.active_player is p
            and not p.hero_attacked
            and (p.hero_attack_buff + (p.weapon.attack if p.weapon else 0)) > 0
        )
        return {
            "name": p.name,
            "hero_name": p.hero_name,
            "class_id": p.class_id,
            "hp_name": p.hp_name,
            "hp_cost": p.hp_cost,
            "hp_used": p.hp_used,
            "health": p.health,
            "armor": p.armor,
            "mana": p.mana,
            "max_mana": p.max_mana,
            "deck_count": len(p.deck),
            "secrets_count": len(p.secrets),
            "secrets": list(p.secrets) if include_hand_details else [],
            "weapon": weapon,
            "hero_attack": p.hero_attack_buff + (p.weapon.attack if p.weapon else 0),
            "hero_can_attack": hero_can_attack,
            "hand_count": len(p.hand),
            "hand": [self._serialize_card(cid) for cid in p.hand] if include_hand_details else [
                self._serialize_card(cid) for cid in p.hand  # sent for UiCard Peek toggle; masked in UI unless peeked
            ],
            "board": [self._serialize_board_minion(p, i) for i in range(len(p.board))],
        }

    def snapshot(self, message: str = "") -> dict[str, Any]:
        winner = None
        if not self.match.alive():
            if self.match.us.health <= 0 and self.match.ru.health <= 0:
                winner = "DRAW"
            elif self.match.us.health <= 0:
                winner = "RU"
            else:
                winner = "US"
            if not any(line.startswith("=== RESULT:") for line in self.match.log):
                self.match.say(f"=== RESULT: {winner} wins on Turn {self.match.turn} ===")
        return {
            "seed": self.seed,
            "turn": self.match.turn,
            "human_side": self.human_side,
            "winner": winner,
            "message": message,
            "player": self._serialize_player(self.human, include_hand_details=True),
            "enemy": self._serialize_player(self.ai, include_hand_details=False),
            "log": self.match.log[-80:],
        }

    def play_hand_index(self, hand_index: int) -> tuple[bool, dict[str, Any]]:
        if not self.match.alive():
            return False, self.snapshot("Match is already over.")
        p = self.human
        if hand_index < 0 or hand_index >= len(p.hand):
            return False, self.snapshot("Invalid hand slot.")
        cid = p.hand[hand_index]
        card = self.cards[cid]

        # Special handling for The Spare Hour (Coin — counts as a 0-mana spell in 2014)
        if cid == "token_spare_hour":
            p.hand.pop(hand_index)
            p.mana = min(10, p.mana + 1)
            self.match.say(f"  {p.name} plays The Spare Hour (+1 mana -> {p.mana})")
            self.match.trigger_after_spell(p)
            return True, self.snapshot("Played The Spare Hour (+1 mana).")

        if int(card["cost"]) > p.mana:
            return False, self.snapshot(f"Not enough mana for {card['name']} ({card['cost']} needed).")
        if card["type"] == "minion" and len(p.board) >= 7:
            return False, self.snapshot("Board is full (7 minions max).")
        if "HiddenPlan" in (card.get("keywords") or []) and cid in p.secrets:
            return False, self.snapshot(f"HiddenPlan {card['name']} is already armed.")

        # Pop exact index so duplicate names remove the dragged card slot
        p.mana -= int(card["cost"])
        p.hand.pop(hand_index)
        self.match.say(f"  {p.name} plays {card['name']} ({card['type']}, {card['cost']} mana)")
        if card["type"] == "minion":
            self.match.summon(p, cid, from_hand=True)
        elif card["type"] == "weapon":
            self.match.equip_weapon(p, cid)
        else:
            self.match.resolve_spell(p, cid)
            self.match.trigger_after_spell(p)
        return True, self.snapshot(f"Played {card['name']}.")

    def use_hero_power(self) -> tuple[bool, dict[str, Any]]:
        if not self.match.alive():
            return False, self.snapshot("Match is already over.")
        ok = self.match.hero_power(self.human)
        msg = f"Used {self.human.hp_name}." if ok else "Hero Power unavailable (used, insufficient mana, or full board)."
        return ok, self.snapshot(msg)

    def attack(self, attacker: int | str, target: int | str) -> tuple[bool, dict[str, Any]]:
        if not self.match.alive():
            return False, self.snapshot("Match is already over.")
        p = self.human
        opp = self.ai
        taunts = [m for m in opp.board if "TauntWall" in m.keywords]

        target_minion = None
        if target != "hero":
            t_idx = int(target)
            if t_idx < 0 or t_idx >= len(opp.board):
                return False, self.snapshot("Invalid target minion.")
            target_minion = opp.board[t_idx]

        if taunts and (target_minion is None or target_minion not in taunts):
            return False, self.snapshot(f"Must attack TauntWall ({taunts[0].name}) first!")

        if attacker == "hero":
            if p.hero_attacked or (p.hero_attack_buff + (p.weapon.attack if p.weapon else 0)) <= 0:
                return False, self.snapshot("Hero cannot attack right now.")
            self.match.hero_attack(p, opp, target_minion)
            return True, self.snapshot("Hero attacked.")

        a_idx = int(attacker)
        if a_idx < 0 or a_idx >= len(p.board):
            return False, self.snapshot("Invalid attacker.")
        m = p.board[a_idx]
        if not m.can_attack or m.cant_attack:
            return False, self.snapshot(f"{m.name} cannot attack right now.")
        self.match.minion_attack(p, opp, m, target_minion)
        return True, self.snapshot(f"{m.name} attacked.")

    def end_turn(self) -> dict[str, Any]:
        if not self.match.alive():
            return self.snapshot("Match is already over.")
        self.match.end_turn_triggers(self.human)
        if not self.match.alive():
            return self.snapshot("Match ended.")

        # AI turn
        self.match.start_turn(self.ai)
        if self.match.alive():
            self.match.ai_turn(self.ai)
        if self.match.alive():
            self.match.end_turn_triggers(self.ai)
        if not self.match.alive():
            return self.snapshot("Match ended.")

        # Next human turn
        self.match.turn += 1
        self.match.start_turn(self.human)
        return self.snapshot(f"Turn {self.match.turn} started.")


def create_handler(session: InteractiveSession):
    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                return {}
            return json.loads(self.rfile.read(length).decode("utf-8"))

        def log_message(self, format: str, *args: Any) -> None:
            return  # keep terminal clean

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path in ("/", "/index.html"):
                html = WEB_HTML.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.end_headers()
                self.wfile.write(html)
                return
            if path == "/api/bootstrap":
                self._send_json(
                    {
                        "ui_card_parameters": parse_uicard_parameters_asset(),
                        "state": session.snapshot(),
                    }
                )
                return
            if path == "/api/state":
                self._send_json(session.snapshot())
                return
            self._send_json({"error": "not found"}, status=404)

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            body = self._read_json()
            if path == "/api/reset":
                side = body.get("player_side", session.human_side)
                seed = body.get("seed")
                self._send_json({"ok": True, "state": session.reset(side, seed)})
                return
            if path == "/api/play":
                ok, state = session.play_hand_index(int(body.get("hand_index", -1)))
                self._send_json({"ok": ok, "state": state}, status=200 if ok else 400)
                return
            if path == "/api/hero-power":
                ok, state = session.use_hero_power()
                self._send_json({"ok": ok, "state": state}, status=200 if ok else 400)
                return
            if path == "/api/attack":
                ok, state = session.attack(body.get("attacker"), body.get("target"))
                self._send_json({"ok": ok, "state": state}, status=200 if ok else 400)
                return
            if path == "/api/end-turn":
                state = session.end_turn()
                self._send_json({"ok": True, "state": state})
                return
            self._send_json({"error": "not found"}, status=404)

    return Handler


def main() -> int:
    parser = argparse.ArgumentParser(description="Run CountryCards UiCard web client.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8094)
    parser.add_argument("--side", choices=["us", "ru"], default="us")
    parser.add_argument("--seed", type=int, default=2014)
    args = parser.parse_args()

    session = InteractiveSession(human_side=args.side, seed=args.seed)
    server = ThreadingHTTPServer((args.host, args.port), create_handler(session))
    print(f"CountryCards UiCard client running at http://{args.host}:{args.port} (side={args.side}, seed={args.seed})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
