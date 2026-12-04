# CountryCards

CountryCards is a digital collectible card game whose rules engine is adapted from **Hearthstone (2014 launch / June 2014 Classic snapshot)** mechanics: 30-card decks, mana curve, minions/spells/weapons, hero powers, board and hand limits. **Classes are real countries.** **Cards are original meme personas, stereotypes-as-jokes, and social-media tropes** designed as original IP—not Blizzard art, names, or card text. Non-goals for v0: live multiplayer economy, Blizzard asset reuse, gambling/loot-box monetization, and content that dehumanizes real people or groups.

## Quick start

```bash
cd "ProductionBase/CountryCards"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m src.studio_probe status
python -m src.validate_cards
python -m pytest -q
python -m src.simulate_match --seed 2007
python -m src.serve_uicard_web
```

## Project structure

| Path | Role |
|------|------|
| `project.yaml` | Lean workflow config (`modes.rigor: minimal`, `read_guard_kb: 40`, selective overrides) |
| `design/game-brief.md` | 1-page playable compass with `Keep` pins (`UiCardParameters`, 2014 deck limits) |
| `production/session-state/active.md` | Bounded `<25`-line session checkpoint for cheap cold resume |
| `KnowledgeBase/` | Canonical product intent, mechanics, card catalog, `UiCard` & `CCGS` studies |
| `data/cards/` | Machine-readable card YAML (261 cards: 25 US, 25 RU, 153 Global Neutral, 28 starter class seeds + 30 tokens) |
| `data/decks/` | Constructed 30-card June 2014 matchup lists (`us_vs_ru_vanilla_2014.yaml`) |
| `src/` | Validators, `studio_probe` CLI, 2014 match simulator, Unity JSON exporter, and UiCard web server |
| `client/CountryCards.Unity/` | Unity `2022.3.62f1` client powered by MIT-licensed `ycarowr/UiCard` + `CountryCards` C# bridge |
| `client/web/` | Browser-playable `UiCard` client (`read-any-card` glossary, threat readout, live `UiCardParameters`) |
| `docs/engine-reference/unity/` | Pinned `Unity 2022.3.62f1` API guardrails (prevents Unity 6 API drift) |
| `tests/` | Schema, catalog, simulator, studio probe, read-guard, and web client checks |
| `docs/adr/` | Architecture decisions (`0001`, `0002`, `0003`) |
| `tasks/` | Sprint backlog |
| `skills/` | Project agent skills (`card-authoring`, `card-balance-check`, `scope-cut-and-ship`) |
| `.claude/` | 40 KB read-guard and bounded session-start hooks |
| `security/agents/` | AgentBaseline composition |
| `KnowledgeBase/research/hearthstone-2014/` | Historical rules research (inspiration only) |

**Stable zones:** `security/agents/bundle/`, locked policy hashes.  
**Editable zones:** `KnowledgeBase/`, `data/`, `design/`, `production/`, `src/`, `client/`, `tests/`, `docs/adr/`, `tasks/`.

## Core workflows

- Build: `python -m pip install -r requirements.txt`
- Studio probe (compact state, coverage, balance, read-guard): `python -m src.studio_probe status`
- Validate cards: `python -m src.validate_cards`
- Test: `python -m pytest -q`
- Simulate AI match: `python -m src.simulate_match --seed 2007` (or `--batch 100`)
- Balance check: `python -m src.studio_probe balance --games 50`
- Export Unity JSON: `python -m src.export_uicard_data`
- Play UiCard Web UI: `python -m src.serve_uicard_web` -> open `http://127.0.0.1:8094`
- CI: `.gitea/workflows/ci.yml` baseline + tests

## Constraints and known limits

- Mechanics are **inspired by** Hearthstone 2014; they are not a clone of Blizzard code or assets.
- Default ruleset snapshot target: **June 2014 Classic-era core rules** (see `KnowledgeBase/kb-mechanics/`).
- Meme content must follow `SOUL.md` and `KnowledgeBase/kb-design/docs/principles/01-content-ethics.md` (no dehumanization, no real-person harassment packs).
- Card claims about culture are tagged `verified|unverified|hypothesis` in the KB.
- Unity `2022.3.62f1` compilation requires Unity Editor installed locally; use `python -m src.serve_uicard_web` for immediate playtesting without Unity installed.
- No production credentials or live services in this repo yet.

## Contribution and ownership

- Product owner: WeRa Global / Mike Ananyin.
- Decision ownership: mechanics and card schema via ADRs; card text via KB + `data/cards/` PR review.
- Delivery: weekly sprints; Gitea PRs; WARP-only commit identity (see `WARP.md`).
