# CountryCards — One-Page Game Brief

**Genre:** `card-battler` (1v1 CCG inspired by Hearthstone June 2014 mechanics)
**Current Scope:** US (Paladin) vs RU (Warrior) constructed matchup over shared 153-card Global Neutral meme pool

## In your words
- Classes are real countries; cards are original meme personas, stereotypes-as-jokes, and social media tropes that feel like group-chat banter among friends.
- Rules feel like Vanilla 2014 Hearthstone (growing mana 1->10, 30-card decks, 7-minion board, 10-card hand, hero powers, weapons, secrets, no Blizzard names/art/text).

## First minute
- Pick **US (`Uncle Sam in Aviators`)** or **RU (`Joseph Stalin`)**, see opening hand fan in a curved `UiCard` arc, hover any card for its `read-any-card` keyword & meme origin, drag playable cards into the orange Battlefield zone (`DropZoneBattleField`), and click green-highlighted units/weapon to strike.

## Challenge & Goal
- Manage mana tempo, `TauntWall` protection, simultaneous combat trades, and Hero Power attrition to drop the enemy hero to 0 HP (through Armor).
- Enemy `telegraphed-intent` threat readout surfaces lethal board + weapon damage before ending turns.

## Keep (pinned invariants — never drift silently)
- Curved hand arc defaults (`client/CountryCards.Unity/Assets/Resources/CountryCards/ui_card_parameters.json`) · pins: bentAngle 20.0, hoverScale 1.3, disabledAlpha 0.5, movementSpeed 4.0
- June 2014 deck construction limits · pins: deck_size 30, copy_limit_non_legendary 2, copy_limit_legendary 1, max_board 7, max_hand 10
- Original IP & dignity floor (`SOUL.md`) — punch up at tropes/systems, never dehumanize people or copy Blizzard text.

## Out of scope (for this slice)
- Live multiplayer matchmaking, loot boxes/economy, other 7 starter country full 25-card pools (`br`, `jp`, `gb`, `fr`, `de`, `it`, `kr`) until US vs RU slice polishes cleanly.

## Build order
1. Deterministic YAML catalog + `src/validate_cards.py` (Done — 261 cards)
2. US Paladin vs RU Warrior 2014 simulator + Classic Neutrals (Done — `src/simulate_match.py`)
3. `UiCard` Unity C# bridge + playable Web runtime (Done — `client/CountryCards.Unity/` + `src/serve_uicard_web.py`)
4. Cost-effective studio workflow: `studio_probe`, 40 KB read-guard, `card-battler` feel polish (In Progress)
5. Remaining 7 country 25-card sets & original meme card art pipeline (Next)
