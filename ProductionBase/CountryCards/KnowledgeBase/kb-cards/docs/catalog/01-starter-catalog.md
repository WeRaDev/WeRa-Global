# Starter catalog index

**Set:** `starter_basic`  
**Ruleset:** `hs2014-core-inspired-v0`  
**Status:** seed — expand per country toward ~10 class cards + shared global pool.

## Design targets (v0 seed)
| Pool | Target count (direction) | Current status |
|------|--------------------------|----------------|
| Global Neutral — Basic (June 2014) | 43 Free | **43 collectible + 6 tokens** (`global_vanilla_2014_basic.yaml`) |
| Global Neutral — Classic (June 2014) | 110 (40C / 36R / 10E / 24L) | **110 collectible + 18 tokens** (`global_vanilla_2014_classic.yaml`) |
| US (Paladin — Vanilla 2014) | 25 (10 Basic + 15 Classic) | **25 collectible + 3 tokens** (`us_paladin_vanilla_2014.yaml`) |
| RU (Warrior — Vanilla 2014) | 25 (10 Basic + 15 Classic) | **25 collectible + 2 tokens** (`ru_warrior_vanilla_2014.yaml`) |
| Other 7 starter countries | 25 each long-term | 3–4 each in `starter_countries.yaml` |
| Total YAML entries | — | see `python -m src.validate_cards` |

## Role coverage goals per country
Each country should eventually cover: early play, removal or interaction, board presence, card draw or generation, and a finisher or defensive reset.

## Files
- `data/cards/global_vanilla_2014_basic.yaml`
- `data/cards/global_vanilla_2014_classic.yaml`
- `data/cards/countries/us_paladin_vanilla_2014.yaml`
- `data/cards/countries/ru_warrior_vanilla_2014.yaml`
- `data/cards/countries/starter_countries.yaml`

## Balance method
1. Tag roles on every card.
2. Build a sample 30-card list per country.
3. Playtest mana curve (aim density at 2–5).
4. Adjust stats before adding new keywords.
