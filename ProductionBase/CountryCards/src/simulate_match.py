"""Vanilla 2014 (Basic + Classic) match simulator for CountryCards: US (Paladin) vs RU (Warrior)."""

from __future__ import annotations

import argparse
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
DECKS_PATH = ROOT / "data" / "decks" / "us_vs_ru_vanilla_2014.yaml"


def load_all_cards() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for path in sorted((ROOT / "data" / "cards").rglob("*.yaml")):
        payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        for card in payload.get("cards", []):
            out[card["id"]] = card
    return out


def expand_deck(entries: list[dict[str, Any]], cards: dict[str, dict[str, Any]], class_id: str) -> list[str]:
    ids: list[str] = []
    for entry in entries:
        cid = entry["id"]
        copies = int(entry["copies"])
        if cid not in cards:
            raise ValueError(f"unknown card id in deck: {cid}")
        card = cards[cid]
        if not card.get("collectible", True):
            raise ValueError(f"uncollectible card in deck: {cid}")
        if card["class"] not in (class_id, "global"):
            raise ValueError(f"illegal class card {cid} ({card['class']}) in {class_id} deck")
        limit = 1 if card["rarity"] == "legendary" else 2
        if copies < 1 or copies > limit:
            raise ValueError(f"illegal copy count {copies} for {cid} (max {limit})")
        ids.extend([cid] * copies)
    if len(ids) != 30:
        raise ValueError(f"deck size {len(ids)} != 30")
    return ids


@dataclass
class Minion:
    card_id: str
    name: str
    attack: int
    health: int
    max_health: int
    keywords: set[str] = field(default_factory=set)
    can_attack: bool = False
    cant_attack: bool = False
    glow: bool = False
    muted: bool = False
    enrage_attack: int = 0
    wisdom_owner: str | None = None
    spell_amp: int = 0
    tribe: str | None = None


@dataclass
class Weapon:
    card_id: str
    name: str
    attack: int
    durability: int
    heal_on_attack: int = 0
    buff_on_summon: bool = False
    attack_cost_on_minion: bool = False


@dataclass
class Player:
    name: str
    hero_name: str
    class_id: str
    hp_name: str
    hp_cost: int
    hp_kind: str  # recruit | armor
    health: int = 30
    armor: int = 0
    mana: int = 0
    max_mana: int = 0
    deck: list[str] = field(default_factory=list)
    hand: list[str] = field(default_factory=list)
    board: list[Minion] = field(default_factory=list)
    secrets: list[str] = field(default_factory=list)
    weapon: Weapon | None = None
    hero_attack_buff: int = 0
    hero_attacked: bool = False
    no_die_this_turn: bool = False
    fatigue: int = 0
    hp_used: bool = False


class Match:
    def __init__(
        self,
        cards: dict[str, dict[str, Any]],
        us_deck: list[str],
        ru_deck: list[str],
        seed: int = 2014,
        first_player: str | None = None,
    ):
        self.cards = cards
        self.rng = random.Random(seed)
        self.log: list[str] = []
        self.turn = 0
        self.active_player: Player | None = None
        self.us = Player("US", "Uncle Sam in Aviators", "us", "Export Democracy", 2, "recruit", deck=us_deck[:])
        self.ru = Player("RU", "Joseph Stalin", "ru", "General Winter", 2, "armor", deck=ru_deck[:])
        self.rng.shuffle(self.us.deck)
        self.rng.shuffle(self.ru.deck)
        if first_player is None:
            self.order = [self.us, self.ru] if self.rng.random() < 0.5 else [self.ru, self.us]
        elif first_player == "US":
            self.order = [self.us, self.ru]
        else:
            self.order = [self.ru, self.us]

    def say(self, msg: str) -> None:
        self.log.append(msg)

    def opponent(self, p: Player) -> Player:
        return self.ru if p is self.us else self.us

    def by_name(self, name: str) -> Player:
        return self.us if name == "US" else self.ru

    def draw(self, p: Player, n: int = 1, *, quiet: bool = False) -> list[str]:
        drawn: list[str] = []
        for _ in range(n):
            if not p.deck:
                p.fatigue += 1
                self.damage_hero(p, p.fatigue, f"fatigue {p.fatigue}")
                continue
            cid = p.deck.pop(0)
            if len(p.hand) >= 10:
                self.say(f"  {p.name} overdraws {self.cards[cid]['name']} (burned)")
            else:
                p.hand.append(cid)
                drawn.append(cid)
                if not quiet:
                    self.say(f"  {p.name} draws {self.cards[cid]['name']}")
        return drawn

    def mulligan(self, p: Player) -> None:
        keep_ids: list[str] = []
        toss_ids: list[str] = []
        for cid in p.hand:
            c = self.cards[cid]
            keep_early = int(c["cost"]) <= 3 or cid in ("ru_ak47", "us_lifted_ford_f150")
            # Hold Equality or BGH only rarely? Prefer early tempo in 2014
            if cid in ("ru_kgb_visit", "ru_iron_curtain_drop", "gn_icc_warrant", "us_declaration_of_equality"):
                keep_early = False
            if keep_early:
                keep_ids.append(cid)
            else:
                toss_ids.append(cid)
        if not toss_ids:
            self.say(f"  {p.name} keeps all opening cards: {[self.cards[c]['name'] for c in keep_ids]}")
            return
        replacements: list[str] = []
        for _ in toss_ids:
            if p.deck:
                replacements.append(p.deck.pop(0))
        p.deck.extend(toss_ids)
        self.rng.shuffle(p.deck)
        p.hand = keep_ids + replacements
        self.say(
            f"  {p.name} mulligans {[self.cards[c]['name'] for c in toss_ids]} -> "
            f"hand: {[self.cards[c]['name'] for c in p.hand]}"
        )

    def equip_weapon(self, p: Player, cid: str) -> None:
        c = self.cards[cid]
        w = Weapon(
            card_id=cid,
            name=c["name"],
            attack=int(c["attack"]),
            durability=int(c["durability"]),
            heal_on_attack=2 if cid == "us_lifted_ford_f150" else 0,
            buff_on_summon=(cid == "us_pentagon_defense_budget"),
            attack_cost_on_minion=(cid == "ru_st_petersburg_troll_factory"),
        )
        p.weapon = w
        self.say(f"  {p.name} equips {w.name} ({w.attack}/{w.durability})")

    def damage_hero(self, p: Player, dmg: int, why: str = "", trigger_secret: bool = True) -> None:
        if dmg <= 0:
            return
        left = dmg
        if p.armor:
            soak = min(p.armor, left)
            p.armor -= soak
            left -= soak
        p.health -= left
        extra = f" ({why})" if why else ""
        armor_str = f", {p.armor}A" if p.armor else ""
        self.say(f"  {p.name} takes {dmg}{extra} -> {p.health} HP{armor_str}")
        if trigger_secret and self.active_player is not p and "us_reciprocal_tariffs" in p.secrets:
            p.secrets.remove("us_reciprocal_tariffs")
            opp = self.opponent(p)
            self.say(f"  [HiddenPlan] Reciprocal Tariffs triggers for {dmg}!")
            self.damage_hero(opp, dmg, "Reciprocal Tariffs", trigger_secret=False)

    def heal_hero(self, p: Player, amt: int) -> None:
        before = p.health
        p.health = min(30, p.health + amt)
        gained = p.health - before
        if gained > 0:
            self.say(f"  {p.name} heals {gained} -> {p.health} HP")

    def heal_minion(self, owner: Player, m: Minion, amt: int) -> None:
        before = m.health
        m.health = min(m.max_health, m.health + amt)
        gained = m.health - before
        if gained > 0:
            self.say(f"  {m.name} heals {gained} -> {self.effective_attack(m, owner)}/{m.health}")

    def total_spell_amp(self, p: Player) -> int:
        return sum(m.spell_amp for m in p.board if not m.muted and m.health > 0)

    def effective_attack(self, m: Minion, owner: Player) -> int:
        atk = m.attack
        if not m.muted and m.enrage_attack and m.health < m.max_health:
            atk += m.enrage_attack
        for other in owner.board:
            if other is m or other.muted:
                continue
            text = self.cards.get(other.card_id, {}).get("text", "")
            if "Your other minions have +1/+1" in text or "Your other minions have +1 Attack" in text:
                atk += 1
        return max(0, atk)

    def mute_minion(self, owner: Player, m: Minion) -> None:
        m.muted = True
        m.keywords.clear()
        m.glow = False
        m.cant_attack = False
        m.enrage_attack = 0
        m.spell_amp = 0
        m.wisdom_owner = None
        self.say(f"  {m.name} is Muted!")

    def on_minion_damaged(self, victim_owner: Player, victim: Minion, pre_damage_friendly: list[Minion], pre_damage_all: list[tuple[Player, Minion]]) -> None:
        # 2014 Hearthstone: Armorsmith triggers on ANY friendly damage taken, even lethal to itself or friendly minions
        for m in pre_damage_friendly:
            if not m.muted and m.card_id == "ru_babushka_cabbage_leaf":
                victim_owner.armor += 1
                self.say(f"  {m.name} grants {victim_owner.name} +1 Armor -> {victim_owner.armor}A")
        # Frothing Berserker / Blyat-Mobile Lada Driver triggers whenever ANY minion takes damage
        for side, m in pre_damage_all:
            if not m.muted and m.card_id == "ru_blyat_mobile_lada_driver" and m.health > 0:
                m.attack += 1
                self.say(f"  {m.name} road-rages -> {self.effective_attack(m, side)}/{m.health}")
        # Acolyte of Pain / Doomscrolling Journalist draws a card when IT takes damage (even lethal!)
        if not victim.muted and victim.card_id == "gn_investigative_journalist":
            self.say(f"  {victim.name} files a scoop!")
            self.draw(victim_owner, 1)

    def apply_damage_to_minion(self, owner: Player, m: Minion, dmg: int) -> int:
        """Apply damage without immediately popping dead minions (for simultaneous combat)."""
        if m not in owner.board or dmg <= 0:
            return 0
        if m.glow:
            m.glow = False
            self.say(f"  {m.name}'s GlowShield absorbs hit")
            return 0
        if owner.no_die_this_turn and m.health - dmg < 1:
            actual = max(0, m.health - 1)
            m.health = 1
        else:
            actual = dmg
            m.health -= dmg
        if actual <= 0:
            self.say(f"  {m.name} is Not Authorized to Die (stays at 1 HP)")
            return 0
        was_enraged = m.enrage_attack and (m.health + actual) < m.max_health
        self.say(f"  {m.name} takes {actual} -> {self.effective_attack(m, owner)}/{m.health}")
        if not m.muted and m.enrage_attack and not was_enraged and m.health > 0 and m.health < m.max_health:
            self.say(f"  {m.name} ENRAGES -> {self.effective_attack(m, owner)}/{m.health}!")
        return actual

    def resolve_deaths(self, pairs: list[tuple[Player, Minion]]) -> None:
        for owner, m in pairs:
            if m in owner.board and m.health <= 0:
                self.kill_minion(owner, m)

    def damage_minion(self, owner: Player, m: Minion, dmg: int) -> bool:
        pre_friendly = list(owner.board)
        pre_all = [(self.us, x) for x in self.us.board] + [(self.ru, x) for x in self.ru.board]
        actual = self.apply_damage_to_minion(owner, m, dmg)
        if actual > 0:
            self.on_minion_damaged(owner, m, pre_friendly, pre_all)
        self.resolve_deaths([(owner, m)])
        return actual > 0

    def kill_minion(self, owner: Player, m: Minion) -> None:
        if m not in owner.board:
            return
        owner.board.remove(m)
        self.say(f"  {m.name} dies")
        if not m.muted:
            if m.card_id == "us_trump_big_beautiful_wall":
                self.say("  [DeathEcho] Executive Order Sharpie equipped!")
                self.equip_weapon(owner, "token_executive_sharpie")
            elif m.card_id == "gn_political_dynasty":
                self.say("  [DeathEcho] Nepo Heir inherits the seat!")
                self.summon(owner, "token_nepo_heir", from_hand=False)
            elif m.card_id == "gn_nokia_3310":
                self.summon(owner, "token_cracked_screen", from_hand=False)
            elif m.card_id == "gn_meme_archaeologist":
                self.draw(owner, 1)
            elif m.card_id == "gn_anonymous_whistleblower":
                self.draw(owner, 1)
            elif m.card_id == "gn_color_revolution":
                opp = self.opponent(owner)
                if opp.board and len(owner.board) < 7:
                    stolen = self.rng.choice(opp.board)
                    opp.board.remove(stolen)
                    stolen.can_attack = False
                    owner.board.append(stolen)
                    self.say(f"  [DeathEcho] {m.name} flips {stolen.name} to {owner.name}'s side!")

        # HiddenPlan: Wall Street Bailout (Redemption) on opponent's turn
        if self.active_player is not owner and "us_too_big_to_fail" in owner.secrets and len(owner.board) < 7:
            owner.secrets.remove("us_too_big_to_fail")
            self.say(f"  [HiddenPlan] Wall Street Bailout revives {m.name} at 1 HP!")
            revived = self.summon(owner, m.card_id, from_hand=False, quiet=True)
            if revived:
                revived.health = 1
                self.say(
                    f"  {revived.name} returns ({self.effective_attack(revived, owner)}/1"
                    + (", GlowShield" if revived.glow else "")
                    + ")"
                )

    def summon(
        self,
        p: Player,
        cid: str,
        *,
        from_hand: bool = False,
        rush: bool = False,
        quiet: bool = False,
    ) -> Minion | None:
        if len(p.board) >= 7:
            self.say(f"  {p.name} board full; cannot summon {self.cards[cid]['name']}")
            return None
        c = self.cards[cid]
        kws = set(c.get("keywords") or [])
        text = c.get("text") or ""
        m = Minion(
            card_id=cid,
            name=c["name"],
            attack=int(c.get("attack", 0)),
            health=int(c.get("health", 1)),
            max_health=int(c.get("health", 1)),
            keywords=kws,
            can_attack=(rush or ("RushLane" in kws)) and ("Can't Attack." not in text),
            cant_attack=("Can't Attack." in text),
            glow="GlowShield" in kws,
            enrage_attack=6 if cid == "ru_putin_on_a_bear" else (3 if cid in ("gn_petty_grudge_holder", "gn_grumpy_customs_guard") else 0),
            spell_amp=1 if "SpellAmp +1" in text else (5 if "SpellAmp +5" in text else 0),
            tribe=c.get("tribe"),
        )
        p.board.append(m)
        if not quiet:
            tags = [t for t in ("TauntWall", "GlowShield", "RushLane") if t in kws or (t == "RushLane" and m.can_attack)]
            tag_str = f" [{', '.join(tags)}]" if tags else ""
            self.say(f"  {p.name} summons {m.name} ({m.attack}/{m.health}){tag_str}")

        for other in p.board:
            if other is not m and not other.muted and other.card_id == "ru_commissar_with_megaphone":
                if m.attack <= 3 and not m.can_attack and not m.cant_attack:
                    m.can_attack = True
                    self.say(f"  {other.name} grants RushLane to {m.name}")

        if p.weapon and p.weapon.buff_on_summon and p.weapon.durability > 0:
            m.attack += 1
            m.health += 1
            m.max_health += 1
            p.weapon.durability -= 1
            self.say(f"  Pentagon Defense Budget upgrades {m.name} -> {m.attack}/{m.health} ({p.weapon.durability} left)")
            if p.weapon.durability <= 0:
                self.say(f"  {p.weapon.name} expended")
                p.weapon = None

        if from_hand:
            self.resolve_battledrop(p, m)
            opp = self.opponent(p)
            if self.active_player is p and "us_tsa_security_check" in opp.secrets and m in p.board:
                opp.secrets.remove("us_tsa_security_check")
                m.health = 1
                m.max_health = 1
                self.say(f"  [HiddenPlan] TSA Security Check confiscates {m.name}'s gear -> {self.effective_attack(m, p)}/1!")
        return m

    def resolve_battledrop(self, p: Player, m: Minion) -> None:
        opp = self.opponent(p)
        cid = m.card_id
        if cid == "us_money_printer_go_brrr":
            self.heal_hero(p, 6)
        elif cid == "us_billboard_injury_lawyer":
            candidates = [x for x in p.board if x is not m and not x.glow]
            if candidates:
                t = max(candidates, key=lambda x: x.attack + x.health)
                t.glow = True
                self.say(f"  BattleDrop: {t.name} gains GlowShield")
        elif cid == "us_suburban_hoa_karen":
            if opp.board:
                t = max(opp.board, key=lambda x: self.effective_attack(x, opp))
                t.attack = 1
                t.enrage_attack = 0
                self.say(f"  BattleDrop: {m.name} lectures {t.name} -> 1/{t.health}")
        elif cid == "ru_bear_in_soviet_hat":
            self.equip_weapon(p, "token_rusty_ak47")
        elif cid == "ru_slavic_girlfriend":
            # Mandatory Battlecry: pick best target across friendly enrage/acolyte, 1-HP enemy kill, or any minion
            putin = next((x for x in p.board if x is not m and x.card_id == "ru_putin_on_a_bear" and x.health > 1), None)
            if putin:
                putin.attack += 2
                self.say(f"  BattleDrop: {m.name} pokes {putin.name} (+2 Attack, 1 dmg)")
                self.damage_minion(p, putin, 1)
                return
            one_hp_enemy = next((x for x in opp.board if x.health == 1 and not x.glow), None)
            if one_hp_enemy:
                one_hp_enemy.attack += 2
                self.say(f"  BattleDrop: {m.name} snipes {one_hp_enemy.name}")
                self.damage_minion(opp, one_hp_enemy, 1)
                return
            friendly = [x for x in p.board if x is not m and x.health >= 2]
            if friendly:
                # Prefer Doomscrolling Journalist (Acolyte) or Lada Driver / Babushka or high HP
                t = max(
                    friendly,
                    key=lambda x: (
                        3 if x.card_id == "gn_investigative_journalist" else 0,
                        2 if x.can_attack else 0,
                        x.health,
                    ),
                )
                t.attack += 2
                self.say(f"  BattleDrop: {m.name} toughens {t.name} (+2 Attack, 1 dmg)")
                self.damage_minion(p, t, 1)
                return
            # Mandatory fallback: must pick an enemy minion if any exist
            if opp.board:
                t = min(opp.board, key=lambda x: x.health)
                t.attack += 2
                self.say(f"  BattleDrop (mandatory): {m.name} hits enemy {t.name} (+2 Attack, 1 dmg)")
                self.damage_minion(opp, t, 1)
        elif cid == "gn_street_food_cart":
            damaged_friendly = [x for x in p.board if x.health < x.max_health]
            if damaged_friendly and p.health >= 25:
                t = max(damaged_friendly, key=lambda x: x.max_health - x.health)
                self.heal_minion(p, t, 3)
            else:
                self.heal_hero(p, 3)
        elif cid == "gn_icc_warrant":
            targets = [x for x in opp.board if self.effective_attack(x, opp) >= 7]
            if targets:
                t = max(targets, key=lambda x: self.effective_attack(x, opp) + x.health)
                self.say(f"  BattleDrop: ICC Arrest Warrant detains {t.name}!")
                self.kill_minion(opp, t)
        elif cid in ("gn_museum_curator", "gn_airport_tsa_bin"):
            if opp.weapon:
                w = opp.weapon
                opp.weapon = None
                self.say(f"  BattleDrop: {m.name} confiscates {opp.name}'s {w.name}!")
                if cid == "gn_museum_curator" and w.durability > 0:
                    self.draw(p, w.durability)
        elif cid == "gn_diplomatic_airdrop_dragon":
            self.draw(p, 1)
        elif cid == "gn_border_wall_demolition":
            taunts = [x for x in opp.board if "TauntWall" in x.keywords]
            if taunts:
                t = max(taunts, key=lambda x: x.health + self.effective_attack(x, opp))
                self.say(f"  BattleDrop: {m.name} demolishes {t.name}!")
                self.kill_minion(opp, t)
        elif cid == "gn_deepfake_impersonator":
            pool = [(p, x) for x in p.board if x is not m] + [(opp, x) for x in opp.board]
            if pool:
                _, src = max(pool, key=lambda pair: self.effective_attack(pair[1], pair[0]) + pair[1].health)
                m.card_id = src.card_id
                m.name = f"{src.name} [Deepfake]"
                m.attack = src.attack
                m.health = src.health
                m.max_health = src.max_health
                m.keywords = set(src.keywords)
                m.glow = src.glow
                m.muted = src.muted
                m.enrage_attack = src.enrage_attack
                m.spell_amp = src.spell_amp
                m.cant_attack = src.cant_attack
                m.can_attack = "RushLane" in src.keywords and not src.cant_attack
                self.say(f"  BattleDrop: AI Deepfake becomes a copy of {src.name} ({m.attack}/{m.health})!")
        elif cid == "gn_imf_bailout_reset":
            if opp.health > 15 and (p.health + p.armor >= 18 or opp.health >= 20):
                before = opp.health
                opp.health = 15
                self.say(f"  BattleDrop: IMF Adjustment slashes {opp.name} from {before} -> 15 HP!")
            elif p.health < 15:
                before = p.health
                p.health = 15
                self.say(f"  BattleDrop: IMF Bailout lifts {p.name} from {before} -> 15 HP!")
            else:
                before = opp.health
                opp.health = 15
                self.say(f"  BattleDrop: IMF Adjustment sets {opp.name} ({before}) -> 15 HP!")
        elif cid in ("gn_nato_mutual_defense", "gn_crowd_control_barricade"):
            allies = [x for x in p.board if x is not m]
            for ally in allies[:2]:
                if cid == "gn_nato_mutual_defense":
                    ally.attack += 1
                    ally.health += 1
                    ally.max_health += 1
                ally.keywords.add("TauntWall")
                self.say(f"  BattleDrop buffs {ally.name} -> {self.effective_attack(ally, p)}/{ally.health} [TauntWall]")
        elif cid in ("gn_cancel_owl", "gn_hr_compliance_officer"):
            if opp.board:
                t = max(opp.board, key=lambda x: (1 if "TauntWall" in x.keywords else 0, len(x.keywords), x.attack))
                self.mute_minion(opp, t)
        elif cid == "gn_wikipedia_editor" or cid == "gn_coffee_intern":
            self.draw(p, 1)
        elif cid == "gn_hypeman_barista":
            targets = [x for x in p.board if x is not m]
            if targets:
                t = max(targets, key=lambda x: (1 if x.can_attack else 0, x.health))
                t.attack += 1
                t.health += 1
                t.max_health += 1
                self.say(f"  BattleDrop buffs {t.name} -> {self.effective_attack(t, p)}/{t.health}")

    def maybe_trigger_noble_sacrifice(self, def_p: Player) -> Minion | None:
        if self.active_player is not def_p and "us_secret_service_dive" in def_p.secrets and len(def_p.board) < 7:
            def_p.secrets.remove("us_secret_service_dive")
            self.say("  [HiddenPlan] Secret Service Dive (\"Get Down Mr. President!\") triggers!")
            return self.summon(def_p, "token_secret_service_intern", from_hand=False)
        return None

    def minion_attack(self, atk_p: Player, def_p: Player, attacker: Minion, target: Minion | None) -> None:
        if attacker not in atk_p.board or not attacker.can_attack or attacker.cant_attack:
            return
        if attacker.wisdom_owner:
            self.say(f"  NSA Wiretap triggers for {attacker.wisdom_owner}")
            self.draw(self.by_name(attacker.wisdom_owner), 1)

        taunts = [m for m in def_p.board if "TauntWall" in m.keywords]
        if taunts and (target is None or target not in taunts):
            target = taunts[0]

        attacker.can_attack = False
        intercept = self.maybe_trigger_noble_sacrifice(def_p)
        if intercept is not None:
            target = intercept

        dmg = self.effective_attack(attacker, atk_p)
        if dmg <= 0:
            return
        if target is None:
            self.say(f"  {attacker.name} hits {def_p.name} for {dmg}")
            self.damage_hero(def_p, dmg, attacker.name)
            return

        # Simultaneous combat damage!
        t_atk = self.effective_attack(target, def_p)
        self.say(f"  {attacker.name} ({dmg}/{attacker.health}) trades into {target.name} ({t_atk}/{target.health})")
        def_pre_friendly = list(def_p.board)
        atk_pre_friendly = list(atk_p.board)
        pre_all = [(self.us, x) for x in self.us.board] + [(self.ru, x) for x in self.ru.board]

        actual_on_def = self.apply_damage_to_minion(def_p, target, dmg)
        actual_on_atk = self.apply_damage_to_minion(atk_p, attacker, t_atk)

        if actual_on_def > 0:
            self.on_minion_damaged(def_p, target, def_pre_friendly, pre_all)
        if actual_on_atk > 0:
            self.on_minion_damaged(atk_p, attacker, atk_pre_friendly, pre_all)

        self.resolve_deaths([(def_p, target), (atk_p, attacker)])

    def hero_attack(self, atk_p: Player, def_p: Player, target: Minion | None) -> None:
        if atk_p.hero_attacked:
            return
        atk = atk_p.hero_attack_buff + (atk_p.weapon.attack if atk_p.weapon else 0)
        if atk <= 0:
            return
        taunts = [m for m in def_p.board if "TauntWall" in m.keywords]
        if taunts and (target is None or target not in taunts):
            target = taunts[0]

        atk_p.hero_attacked = True
        if atk_p.weapon and atk_p.weapon.heal_on_attack:
            self.heal_hero(atk_p, atk_p.weapon.heal_on_attack)

        intercept = self.maybe_trigger_noble_sacrifice(def_p)
        if intercept is not None:
            target = intercept

        if target is None:
            wname = atk_p.weapon.name if atk_p.weapon else "hero"
            self.say(f"  {atk_p.name} swings {wname} at {def_p.name} for {atk}")
            self.damage_hero(def_p, atk, wname)
            hit_minion = False
        else:
            t_atk = self.effective_attack(target, def_p)
            wname = atk_p.weapon.name if atk_p.weapon else "hero"
            self.say(f"  {atk_p.name} swings {wname} ({atk}) into {target.name} ({t_atk}/{target.health})")
            self.damage_minion(def_p, target, atk)
            self.damage_hero(atk_p, t_atk, f"{target.name} retaliation")
            hit_minion = True

        if atk_p.weapon:
            if hit_minion and atk_p.weapon.attack_cost_on_minion:
                atk_p.weapon.attack -= 1
                self.say(f"  {atk_p.weapon.name} drops to {atk_p.weapon.attack}/{atk_p.weapon.durability}")
                if atk_p.weapon.attack <= 0:
                    self.say(f"  {atk_p.weapon.name} spent")
                    atk_p.weapon = None
            else:
                atk_p.weapon.durability -= 1
                if atk_p.weapon.durability <= 0:
                    self.say(f"  {atk_p.name}'s {atk_p.weapon.name} breaks")
                    atk_p.weapon = None

    def trigger_after_spell(self, caster: Player) -> None:
        pyros = [m for m in list(caster.board) if not m.muted and m.card_id == "gn_gaslight_commenter" and m.health > 0]
        for pyro in pyros:
            self.say(f"  {pyro.name} ignites the timeline (1 dmg to ALL minions)!")
            pre_us = list(self.us.board)
            pre_ru = list(self.ru.board)
            pre_all = [(self.us, x) for x in pre_us] + [(self.ru, x) for x in pre_ru]
            damaged: list[tuple[Player, Minion, list[Minion]]] = []
            for side, snap in ((self.us, pre_us), (self.ru, pre_ru)):
                for m in list(side.board):
                    if self.apply_damage_to_minion(side, m, 1) > 0:
                        damaged.append((side, m, snap))
            for side, m, snap in damaged:
                self.on_minion_damaged(side, m, snap, pre_all)
            self.resolve_deaths([(side, m) for side, m in pre_all])

    def play_card(self, p: Player, cid: str) -> bool:
        if cid not in p.hand:
            return False
        c = self.cards[cid]
        cost = int(c["cost"])
        if cost > p.mana:
            return False
        if c["type"] == "minion" and len(p.board) >= 7:
            return False
        if "HiddenPlan" in (c.get("keywords") or []) and cid in p.secrets:
            return False

        p.mana -= cost
        p.hand.remove(cid)
        self.say(f"  {p.name} plays {c['name']} ({c['type']}, {cost} mana)")
        if c["type"] == "minion":
            self.summon(p, cid, from_hand=True)
        elif c["type"] == "weapon":
            self.equip_weapon(p, cid)
        else:
            self.resolve_spell(p, cid)
            self.trigger_after_spell(p)
        return True

    def resolve_spell(self, p: Player, cid: str) -> None:
        opp = self.opponent(p)
        c = self.cards[cid]
        if "HiddenPlan" in (c.get("keywords") or []):
            p.secrets.append(cid)
            self.say(f"  {p.name} sets a HiddenPlan ({c['name']})")
            return

        amp = self.total_spell_amp(p)

        # --- US Paladin spells ---
        if cid == "us_declaration_of_equality":
            for side in (self.us, self.ru):
                for m in side.board:
                    m.health = 1
                    m.max_health = 1
            self.say("  All minions set to 1 Health!")
        elif cid == "us_did_someone_say_oil":
            dmg = 2 + amp
            pre_opp = list(opp.board)
            pre_all = [(self.us, x) for x in self.us.board] + [(self.ru, x) for x in self.ru.board]
            damaged = []
            for m in list(opp.board):
                if self.apply_damage_to_minion(opp, m, dmg) > 0:
                    damaged.append(m)
            for m in damaged:
                self.on_minion_damaged(opp, m, pre_opp, pre_all)
            self.resolve_deaths([(opp, m) for m in pre_opp])
            self.damage_hero(opp, dmg, c["name"])
        elif cid == "us_american_portion_sizes":
            if p.board:
                t = max(p.board, key=lambda x: (1 if x.can_attack else 0, 1 if x.glow else 0, x.health))
                t.attack += 4
                t.health += 4
                t.max_health += 4
                self.say(f"  Super-Sized {t.name} -> {self.effective_attack(t, p)}/{t.health}")
        elif cid == "us_amazon_prime_same_day":
            dmg = 3 + amp
            killable = [m for m in opp.board if not m.glow and m.health <= dmg]
            if killable:
                t = max(killable, key=lambda x: self.effective_attack(x, opp))
                self.damage_minion(opp, t, dmg)
            elif opp.board:
                t = max(opp.board, key=lambda x: self.effective_attack(x, opp))
                self.damage_minion(opp, t, dmg)
            else:
                self.damage_hero(opp, dmg, c["name"])
            self.draw(p, 1)
        elif cid == "us_fourth_of_july_fireworks":
            for _ in range(8 + amp):
                if not self.alive():
                    break
                targets: list[Minion | None] = list(opp.board) + [None]
                pick = self.rng.choice(targets)
                if pick is None:
                    self.damage_hero(opp, 1, "Fireworks")
                else:
                    self.damage_minion(opp, pick, 1)
        elif cid == "us_trillion_dollar_stimulus":
            self.heal_hero(p, 8)
            self.draw(p, 3)
        elif cid == "us_economic_sanctions":
            if opp.board:
                t = max(opp.board, key=lambda x: self.effective_attack(x, opp))
                t.attack = 1
                t.enrage_attack = 0
                self.say(f"  Sanctions reduce {t.name} to 1/{t.health}")
        elif cid == "us_american_healthcare":
            self.heal_hero(p, 6)

        # --- RU Warrior spells ---
        elif cid == "ru_kgb_visit":
            damaged = [m for m in opp.board if m.health < m.max_health]
            if damaged:
                t = max(damaged, key=lambda x: (1 if "TauntWall" in x.keywords else 0, self.effective_attack(x, opp) + x.health))
                self.say(f"  KGB Visit removes {t.name}")
                self.kill_minion(opp, t)
        elif cid == "ru_chernobyl_safety_test":
            dmg = 1 + amp
            pre_us = list(self.us.board)
            pre_ru = list(self.ru.board)
            pre_all = [(self.us, x) for x in pre_us] + [(self.ru, x) for x in pre_ru]
            hit: list[tuple[Player, Minion, list[Minion]]] = []
            for side, snap in ((self.us, pre_us), (self.ru, pre_ru)):
                for m in list(side.board):
                    if self.apply_damage_to_minion(side, m, dmg) > 0:
                        hit.append((side, m, snap))
            for side, m, snap in hit:
                self.on_minion_damaged(side, m, snap, pre_all)
            self.resolve_deaths([(side, m) for side, m in pre_all])
        elif cid == "ru_gulag_motivational_poster":
            putin = next((x for x in p.board if x.card_id == "ru_putin_on_a_bear" and x.health > 1), None)
            if putin:
                putin.attack += 2
                self.damage_minion(p, putin, 1)
            elif any(x.card_id == "gn_investigative_journalist" and x.health >= 2 for x in p.board):
                j = next(x for x in p.board if x.card_id == "gn_investigative_journalist" and x.health >= 2)
                j.attack += 2
                self.damage_minion(p, j, 1)
            elif any(x.health >= 2 for x in p.board):
                t = max([x for x in p.board if x.health >= 2], key=lambda x: (1 if x.can_attack else 0, x.health))
                t.attack += 2
                self.damage_minion(p, t, 1)
        elif cid == "ru_iron_curtain_drop":
            dmg = p.armor + amp
            if dmg > 0 and opp.board:
                killable = [m for m in opp.board if not m.glow and m.health <= dmg]
                t = max(killable, key=lambda x: self.effective_attack(x, opp) + x.health) if killable else max(opp.board, key=lambda x: self.effective_attack(x, opp) + x.health)
                self.damage_minion(opp, t, dmg)
        elif cid == "ru_cozy_neighbourhood":
            p.armor += 5
            self.say(f"  +5 Armor -> {p.armor}A")
            self.draw(p, 1)
        elif cid == "ru_siberia_gulag_sentence":
            dmg = 2 + amp
            if opp.board:
                big = [m for m in opp.board if not m.glow and m.health > dmg]
                t = max(big, key=lambda x: self.effective_attack(x, opp)) if big else max(opp.board, key=lambda x: self.effective_attack(x, opp))
                self.damage_minion(opp, t, dmg)
                if t in opp.board:
                    self.say("  Target survived Siberia -> draw 1")
                    self.draw(p, 1)
        elif cid == "ru_oligarch_auction":
            pool = [(self.us, m) for m in self.us.board] + [(self.ru, m) for m in self.ru.board]
            if len(pool) > 1:
                winner_side, winner = self.rng.choice(pool)
                self.say(f"  Oligarch Auction chaos! Sole survivor: {winner_side.name}'s {winner.name}")
                for side, m in pool:
                    if m is not winner:
                        self.kill_minion(side, m)

    def end_turn_triggers(self, p: Player) -> None:
        opp = self.opponent(p)
        for m in list(p.board):
            if m.muted or m.health <= 0:
                continue
            if m.card_id == "gn_un_security_veto":
                targets: list[Minion | None] = list(opp.board) + [None]
                pick = self.rng.choice(targets)
                self.say(f"  {m.name} launches 8-damage end-of-turn strike!")
                if pick is None:
                    self.damage_hero(opp, 8, m.name)
                else:
                    self.damage_minion(opp, pick, 8)
            elif m.card_id == "gn_global_heatwave":
                self.say(f"  {m.name} scorches ALL other characters for 2!")
                pre_us = list(self.us.board)
                pre_ru = list(self.ru.board)
                pre_all = [(self.us, x) for x in pre_us] + [(self.ru, x) for x in pre_ru]
                hit: list[tuple[Player, Minion, list[Minion]]] = []
                for side, snap in ((self.us, pre_us), (self.ru, pre_ru)):
                    for other in list(side.board):
                        if other is m:
                            continue
                        if self.apply_damage_to_minion(side, other, 2) > 0:
                            hit.append((side, other, snap))
                for side, other, snap in hit:
                    self.on_minion_damaged(side, other, snap, pre_all)
                self.resolve_deaths([(side, x) for side, x in pre_all])
                self.damage_hero(self.us, 2, m.name)
                self.damage_hero(self.ru, 2, m.name)

    def hero_power(self, p: Player) -> bool:
        if p.hp_used or p.mana < p.hp_cost:
            return False
        if p.hp_kind == "recruit" and len(p.board) >= 7:
            return False
        p.mana -= p.hp_cost
        p.hp_used = True
        self.say(f"  {p.name} uses {p.hp_name}")
        if p.hp_kind == "recruit":
            self.summon(p, "token_patriot_recruit", from_hand=False)
        else:
            p.armor += 2
            self.say(f"  +2 Armor -> {p.armor}A")
        return True

    def start_turn(self, p: Player) -> None:
        self.active_player = p
        p.max_mana = min(10, p.max_mana + 1)
        p.mana = p.max_mana
        p.hp_used = False
        p.hero_attack_buff = 0
        p.hero_attacked = False
        p.no_die_this_turn = False
        for m in p.board:
            m.can_attack = not m.cant_attack
        self.draw(p, 1)
        w = f" | W:{p.weapon.name} {p.weapon.attack}/{p.weapon.durability}" if p.weapon else ""
        self.say(
            f"-- Turn {self.turn} [{p.name}] | {p.mana} mana | {p.health} HP"
            + (f" +{p.armor}A" if p.armor else "")
            + f" | board {len(p.board)} | hand {len(p.hand)}{w}"
        )

    def should_play_card(self, p: Player, cid: str) -> bool:
        opp = self.opponent(p)
        c = self.cards[cid]
        if int(c["cost"]) > p.mana:
            return False
        if c["type"] == "minion" and len(p.board) >= 7:
            return False
        if "HiddenPlan" in (c.get("keywords") or []) and cid in p.secrets:
            return False

        if cid == "ru_kgb_visit":
            return any(m.health < m.max_health for m in opp.board)
        if cid == "ru_iron_curtain_drop":
            return p.armor >= 3 and bool(opp.board)
        if cid == "ru_chernobyl_safety_test":
            return (
                any(m.health == 1 or m.glow for m in opp.board)
                or any(m.card_id in ("ru_babushka_cabbage_leaf", "ru_blyat_mobile_lada_driver", "ru_putin_on_a_bear", "gn_investigative_journalist") for m in p.board)
                or (bool(opp.board) and "ru_kgb_visit" in p.hand and p.mana >= 2)
            )
        if cid == "ru_oligarch_auction":
            # Only Brawl when losing board badly
            return len(opp.board) >= 3 or (len(opp.board) >= 2 and len(p.board) == 0)
        if cid == "ru_gulag_motivational_poster":
            return any(m.card_id in ("ru_putin_on_a_bear", "gn_investigative_journalist") and m.health == m.max_health for m in p.board)
        if cid == "ru_siberia_gulag_sentence":
            return bool(opp.board)
        if cid == "gn_icc_warrant":
            return any(self.effective_attack(m, opp) >= 7 for m in opp.board)
        if cid == "gn_museum_curator":
            return opp.weapon is not None or p.mana >= 7
        if cid == "gn_deepfake_impersonator":
            return any(self.effective_attack(m, opp) + m.health >= 10 for m in opp.board) or any(
                self.effective_attack(m, p) + m.health >= 10 for m in p.board
            )
        if cid == "gn_imf_bailout_reset":
            return p.health <= 10 or opp.health >= 20
        if cid == "gn_global_heatwave":
            return len(opp.board) >= 1 or p.health + p.armor >= 14
        if cid in ("ru_ak47", "ru_st_petersburg_troll_factory", "us_lifted_ford_f150", "us_pentagon_defense_budget"):
            if p.weapon is not None and p.weapon.attack >= int(c["attack"]):
                return False
        if cid == "us_declaration_of_equality":
            return (
                ("us_did_someone_say_oil" in p.hand and p.mana >= 6 and (len(opp.board) >= 2 or any(m.health >= 5 for m in opp.board)))
                or ("gn_gaslight_commenter" in p.hand and p.mana >= 4 and (len(opp.board) >= 2 or any(m.health >= 5 for m in opp.board)))
                or (any(m.health >= 6 for m in opp.board) and any(m.can_attack for m in p.board))
            )
        if cid == "us_did_someone_say_oil":
            return len(opp.board) >= 2 or any(m.health <= 2 + self.total_spell_amp(p) for m in opp.board) or opp.health + opp.armor <= 2
        if cid == "us_economic_sanctions":
            return any(self.effective_attack(m, opp) >= 4 for m in opp.board)
        if cid == "us_suburban_hoa_karen":
            return any(self.effective_attack(m, opp) >= 3 for m in opp.board) or (p.mana <= 4 and not any(self.cards[x]["type"] == "minion" and int(self.cards[x]["cost"]) <= p.mana for x in p.hand if x != cid))
        if cid == "us_american_portion_sizes":
            return bool(p.board)
        if cid == "us_money_printer_go_brrr":
            return p.health <= 26 or p.mana >= 7
        if cid == "us_fourth_of_july_fireworks":
            return bool(opp.board) or opp.health + opp.armor <= 10
        if cid == "us_too_big_to_fail":
            return any(m.attack + m.health >= 4 for m in p.board)
        if cid == "gn_gaslight_commenter":
            # Keep Pyro in hand if paired with Equality unless we need a 3/2 body early
            return len(opp.board) >= 1 or p.mana <= 3
        return True

    def play_combos_first(self, p: Player) -> None:
        opp = self.opponent(p)
        # US 4-mana Pyro + Equality board clear!
        if (
            "gn_gaslight_commenter" in p.hand
            and "us_declaration_of_equality" in p.hand
            and p.mana >= 4
            and (len(opp.board) >= 2 or any(m.health >= 5 for m in opp.board))
        ):
            self.play_card(p, "gn_gaslight_commenter")
            self.play_card(p, "us_declaration_of_equality")
            return
        # US 6-mana Equality + OIL wipe
        if (
            "us_declaration_of_equality" in p.hand
            and "us_did_someone_say_oil" in p.hand
            and p.mana >= 6
            and (len(opp.board) >= 2 or any(m.health >= 5 for m in opp.board))
        ):
            self.play_card(p, "us_declaration_of_equality")
            self.play_card(p, "us_did_someone_say_oil")

        # RU 8/10-mana Putin on a Bear + Enrage combo
        if "ru_putin_on_a_bear" in p.hand and p.mana >= 8:
            if "ru_gulag_motivational_poster" in p.hand:
                self.play_card(p, "ru_putin_on_a_bear")
                self.play_card(p, "ru_gulag_motivational_poster")
            elif "ru_slavic_girlfriend" in p.hand and p.mana >= 10:
                self.play_card(p, "ru_putin_on_a_bear")
                self.play_card(p, "ru_slavic_girlfriend")
            elif "ru_chernobyl_safety_test" in p.hand and p.mana >= 9:
                self.play_card(p, "ru_putin_on_a_bear")
                self.play_card(p, "ru_chernobyl_safety_test")

        # RU Cozy Neighbourhood -> Iron Curtain Drop
        if (
            "ru_cozy_neighbourhood" in p.hand
            and "ru_iron_curtain_drop" in p.hand
            and p.mana >= 4
            and any(m.health >= 4 and not m.glow for m in opp.board)
        ):
            self.play_card(p, "ru_cozy_neighbourhood")
            self.play_card(p, "ru_iron_curtain_drop")

    def run_attacks(self, p: Player) -> None:
        opp = self.opponent(p)
        taunts = [m for m in opp.board if "TauntWall" in m.keywords]
        ready_damage = sum(self.effective_attack(m, p) for m in p.board if m.can_attack and not m.cant_attack)
        weapon_dmg = 0 if (p.weapon and p.weapon.buff_on_summon) else (p.hero_attack_buff + (p.weapon.attack if p.weapon else 0))
        if not taunts and (ready_damage + (0 if p.hero_attacked else weapon_dmg)) >= (opp.health + opp.armor):
            for m in list(p.board):
                if m.can_attack and not m.cant_attack and self.alive():
                    self.minion_attack(p, opp, m, None)
            if not p.hero_attacked and weapon_dmg > 0 and self.alive():
                self.hero_attack(p, opp, None)
            return

        for m in sorted(list(p.board), key=lambda x: self.effective_attack(x, p)):
            if m not in p.board or not m.can_attack or m.cant_attack or not self.alive():
                continue
            taunts = [t for t in opp.board if "TauntWall" in t.keywords]
            if taunts:
                self.minion_attack(p, opp, m, taunts[0])
                continue
            m_atk = self.effective_attack(m, p)
            shielded = [t for t in opp.board if t.glow]
            if shielded and m_atk <= 2:
                self.minion_attack(p, opp, m, shielded[0])
                continue
            killable = [t for t in opp.board if not t.glow and t.health <= m_atk]
            if killable:
                best = max(
                    killable,
                    key=lambda t: (
                        2 if t.card_id in ("ru_babushka_cabbage_leaf", "ru_blyat_mobile_lada_driver", "gn_gaslight_commenter", "gn_un_security_veto") else 0,
                        self.effective_attack(t, opp),
                    ),
                )
                if m_atk >= 8 and self.effective_attack(best, opp) <= 2 and best.health <= 2:
                    self.minion_attack(p, opp, m, None)
                else:
                    self.minion_attack(p, opp, m, best)
            else:
                self.minion_attack(p, opp, m, None)

        if not p.hero_attacked and self.alive():
            if p.weapon and p.weapon.buff_on_summon and p.hero_attack_buff == 0:
                return
            atk = p.hero_attack_buff + (p.weapon.attack if p.weapon else 0)
            if atk <= 0:
                return
            taunts = [t for t in opp.board if "TauntWall" in t.keywords]
            if taunts:
                self.hero_attack(p, opp, taunts[0])
            else:
                killable = [t for t in opp.board if not t.glow and t.health <= atk and self.effective_attack(t, opp) < p.health + p.armor]
                if killable:
                    best = max(killable, key=lambda t: self.effective_attack(t, opp))
                    self.hero_attack(p, opp, best)
                elif p.weapon and p.weapon.attack_cost_on_minion and opp.board:
                    best = max(opp.board, key=lambda t: self.effective_attack(t, opp))
                    if self.effective_attack(best, opp) < p.health + p.armor:
                        self.hero_attack(p, opp, best)
                else:
                    # Control Warrior holds AK-47 charge if enemy board is empty early (turns 2-4)
                    if p.class_id == "ru" and p.weapon and p.weapon.card_id == "ru_ak47" and self.turn <= 4 and not opp.board:
                        return
                    self.hero_attack(p, opp, None)

    def ai_turn(self, p: Player) -> None:
        if "token_spare_hour" in p.hand and p.mana < 10:
            if any(int(self.cards[cid]["cost"]) == p.mana + 1 for cid in p.hand if cid != "token_spare_hour"):
                p.hand.remove("token_spare_hour")
                p.mana += 1
                self.say("  spends The Spare Hour (+1 mana this turn)")

        # Attack BEFORE Oligarch Auction (Brawl) so existing board isn't wasted!
        if "ru_oligarch_auction" in p.hand and p.mana >= 5 and len(self.opponent(p).board) >= 3 and any(m.can_attack for m in p.board):
            self.run_attacks(p)

        self.play_combos_first(p)

        for _ in range(10):
            if not self.alive():
                return
            playable = [cid for cid in p.hand if cid != "token_spare_hour" and self.should_play_card(p, cid)]
            if not playable:
                break
            playable.sort(
                key=lambda cid: (
                    1 if self.cards[cid]["rarity"] == "legendary" else 0,
                    int(self.cards[cid]["cost"]),
                    1 if self.cards[cid]["type"] in ("minion", "weapon") else 0,
                ),
                reverse=True,
            )
            if not self.play_card(p, playable[0]):
                break

        if self.alive():
            self.run_attacks(p)

        for _ in range(4):
            if not self.alive():
                return
            playable = [cid for cid in p.hand if cid != "token_spare_hour" and self.should_play_card(p, cid)]
            if not playable:
                break
            playable.sort(key=lambda cid: int(self.cards[cid]["cost"]), reverse=True)
            if not self.play_card(p, playable[0]):
                break

        if self.alive() and p.mana >= p.hp_cost and not p.hp_used:
            self.hero_power(p)

    def alive(self) -> bool:
        return self.us.health > 0 and self.ru.health > 0

    def run(self, max_turns: int = 25) -> tuple[str, list[str]]:
        p1, p2 = self.order
        self.say("=== CountryCards Vanilla 2014 Match: US (Paladin) vs RU (Warrior) ===")
        self.say(f"Heroes: {self.us.hero_name} [Export Democracy] vs {self.ru.hero_name} [General Winter]")
        self.say(f"Coin flip: {p1.name} goes first; {p2.name} gets 4 cards + The Spare Hour.")

        self.draw(p1, 3, quiet=True)
        self.draw(p2, 4, quiet=True)
        self.mulligan(p1)
        self.mulligan(p2)
        p2.hand.append("token_spare_hour")

        while self.alive() and self.turn < max_turns:
            self.turn += 1
            for p in self.order:
                if not self.alive():
                    break
                self.start_turn(p)
                if not self.alive():
                    break
                self.ai_turn(p)
                if self.alive():
                    self.end_turn_triggers(p)

        if self.us.health <= 0 and self.ru.health <= 0:
            winner = "DRAW"
        elif self.us.health <= 0:
            winner = "RU"
        elif self.ru.health <= 0:
            winner = "US"
        else:
            winner = f"TIME (US {self.us.health}+{self.us.armor}A vs RU {self.ru.health}+{self.ru.armor}A)"
        self.say(
            f"=== RESULT: {winner} on Turn {self.turn} "
            f"(US {self.us.health} HP/{self.us.armor}A vs RU {self.ru.health} HP/{self.ru.armor}A) ==="
        )
        return winner, self.log


def run_match(seed: int = 2014, first_player: str | None = None) -> tuple[str, list[str]]:
    cards = load_all_cards()
    decks = yaml.safe_load(DECKS_PATH.read_text(encoding="utf-8"))
    us = expand_deck(decks["us_deck"]["cards"], cards, "us")
    ru = expand_deck(decks["ru_deck"]["cards"], cards, "ru")
    match = Match(cards, us, ru, seed=seed, first_player=first_player)
    return match.run()


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulate CountryCards US (Paladin) vs RU (Warrior).")
    parser.add_argument("--seed", type=int, default=2026, help="RNG seed for single showcase match")
    parser.add_argument("--batch", type=int, default=0, help="If > 0, run N matches and report winrates")
    parser.add_argument("--write-log", action="store_true", help="Write match log to KB catalog")
    args = parser.parse_args()

    if args.batch > 0:
        wins = {"US": 0, "RU": 0, "OTHER": 0}
        for i in range(args.batch):
            winner, _ = run_match(seed=args.seed + i)
            if winner in ("US", "RU"):
                wins[winner] += 1
            else:
                wins["OTHER"] += 1
        print(f"Batch ({args.batch} games): US {wins['US']} | RU {wins['RU']} | Draw/Time {wins['OTHER']}")
        return 0

    winner, log = run_match(seed=args.seed)
    print("\n".join(log))
    if args.write_log:
        out = ROOT / "KnowledgeBase" / "kb-cards" / "docs" / "catalog" / "02-us-ru-demo-match-log.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            f"# US (Paladin) vs RU (Warrior) — Vanilla 2014 Demo Match Log (seed={args.seed})\n\n"
            + "```\n"
            + "\n".join(log)
            + "\n```\n",
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
