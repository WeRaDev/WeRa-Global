# Core ruleset — `hs2014-core-inspired-v0`

**evidence_status:** verified for public CCG structure (deck size, mana curve, board/hand limits, hero powers as a genre convention); **CountryCards naming and card pools are original**.

Sources informing this freeze (research only): Liquipedia/Hearthstone gameplay summaries, Basic/Classic historical notes, and local notes under `research/hearthstone-2014/`.

## Match structure
- 1v1, turn-based.
- Each player chooses one **country class** and a legal **30-card deck**.
- Each hero starts at **30 Health**. Reduce the enemy hero to 0 to win.
- Simultaneous zero health is a draw. Concede awards the win to the opponent.

## Start of game
- Randomly determine who goes first.
- First player mulligans from **3** cards; second player from **4** and receives **The Spare Hour** (one-turn +1 mana token card; original name for the second-player mana fix).
- Mulligan: replace any number of opening cards once; replacements are random from the remaining deck.

## Mana
- Start of turn 1: **1** mana crystal (filled).
- Each subsequent turn: gain +1 maximum mana crystal (cap **10**), then refill all crystals.
- Unspent mana does not carry over.
- Playing a card or hero power spends current mana equal to its cost.

## Turn loop
1. Start of turn triggers.
2. Draw 1 card (except as modified by effects).
3. Player actions in any order while legal: play cards, use hero power (once by default), attack with ready minions, attack with hero if it has Attack (usually via weapon).
4. End turn; end-of-turn triggers; pass initiative.

## Limits
| Limit | Value |
|-------|------:|
| Deck size | 30 |
| Copies per non-legendary card name | 2 |
| Copies per legendary card name | 1 |
| Hand size | 10 (overdraw destroys the drawn card) |
| Board size (minions per side) | 7 |
| Max mana crystals | 10 |
| Default hero power uses per turn | 1 |
| Default hero power cost | 2 |

## Card types
- **Minion:** enters board with Attack/Health; summoning sickness unless it has **RushLane** (Charge analogue — can attack immediately subject to TauntWall).
- **Spell:** one-shot effect, then gone. **HiddenPlan** spells (Secret analogue) arm face-down and trigger on stated enemy action.
- **Weapon:** equips to hero (Attack/Durability); replacing a weapon destroys the old one.

## Combat
- Minions cannot attack the turn they enter play unless granted immediate attack permission.
- Attackers choose a legal target: enemy hero or enemy minion, respecting **TauntWall**.
- Simultaneous damage: attacker deals its Attack; defender deals its Attack back if it is a minion.
- Damage reduces Health; at 0 Health the character dies (hero loss condition if hero).
- **Armor** absorbs damage before Health.

## Core keywords (CountryCards names)
| Keyword | Effect summary |
|---------|----------------|
| TauntWall | Enemy attacks must target a TauntWall minion if any exist |
| BattleDrop | Effect resolves when played from hand |
| RushLane | May attack the turn it enters |
| WindSwing | May attack twice per turn |
| GlowShield | Ignores the first damage instance |
| Mute | Removes text/enchantments (Silence analogue) |
| SpellAmp | Damaging spells deal +N damage while present |
| DeathEcho | Effect when the minion dies |
| FreezeLock | Frozen characters skip their next attack |
| ComboSpark | Extra effect if another card was played earlier this turn |
| Overclock | Next turn, N mana crystals start empty (Overload analogue) |
| PickPath | Choose one of two listed effects (Choose One analogue) |
| Enrage | Active bonus while Health is below maximum Health |
| ShadowVeil | Cannot be attacked or targeted by enemies until it deals damage (Stealth analogue) |
| SpellDodge | Cannot be targeted by spells or Hero Powers (Elusive analogue) |
| HiddenPlan | Face-down trap triggered on stated opponent action (Secret analogue) |

## Fatigue
- Drawing from an empty deck deals escalating damage to the hero: 1, then 2, then 3, …

## Design note on naming
Keywords use original CountryCards labels so shippable data stays free of Blizzard product strings while remaining teachable to players who know 2014-era CCGs.

## Out of scope for v0 ruleset
- Modern keywords beyond the table above
- Multiplayer >2, battlegrounds-like modes
- Collectible economy / packs implementation detail
