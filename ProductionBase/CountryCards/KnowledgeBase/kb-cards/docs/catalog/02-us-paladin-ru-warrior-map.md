# US = Vanilla 2014 Paladin (25 cards), RU = Vanilla 2014 Warrior (25 cards)

Mechanical mapping to all **25 Vanilla (June 2014)** cards per class (10 Basic + 15 Classic). RU follows the human-verified spec in `KnowledgeBase/research/All_25_Vanilla_2014_Warrior_Class.txt`; US mirrors its tone, structure, and group-chat satire voice.

## Hero & Hero Power
| Country | Hero | Hero Power (2 mana) | 2014 map |
|---------|------|---------------------|----------|
| **US** | Uncle Sam in Aviators *(alt: Florida Man Riding an Alligator)* | **Export Democracy**: Summon a 1/1 Patriot Recruit | Reinforce |
| **RU** | Joseph Stalin *(alt: Shirtless Putin Riding a Bear)* | **General Winter**: Gain 2 Armor | Armor Up! |

## Full catalogs
- **US (25 Paladin cards + 3 tokens):** `KnowledgeBase/kb-cards/docs/countries/us-paladin-vanilla-2014.md` → `data/cards/countries/us_paladin_vanilla_2014.yaml`
- **RU (25 Warrior cards + 2 tokens):** `KnowledgeBase/kb-cards/docs/countries/ru-warrior-vanilla-2014.md` → `data/cards/countries/ru_warrior_vanilla_2014.yaml`

## Demo decks & simulation
30-card Vanilla 2014 Control/Midrange decks live in `data/decks/us_vs_ru_vanilla_2014.yaml`. Run:

```bash
python -m src.simulate_match
```

Latest recorded match log: `KnowledgeBase/kb-cards/docs/catalog/02-us-ru-demo-match-log.md`.
