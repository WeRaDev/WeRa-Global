# CountryCards backlog

## CC-001 Project baseline complete
- Problem: New production repo needs umbrella gate files.
- Scope: README, WARP, AGENTS, SOUL, CONTRIBUTING, CI, skills, tasks, security, repos.yaml.
- Acceptance: CI baseline paths exist; project listed in `ProductionBase/repos.yaml`.
- Status: Done in initiation pass.

## CC-002 Mechanics freeze v0
- Problem: Designers need a single rules reference.
- Scope: `kb-mechanics` core rules + ADR 0001.
- Acceptance: Keyword list and limits documented; research segregated.
- Status: Done in initiation pass.

## CC-003 Starter country roster
- Problem: Need nine classes as countries.
- Scope: Hero powers + fantasy mapping with ethics notes.
- Acceptance: Roster doc + matching YAML class ids.
- Status: Done in initiation pass.

## CC-004 Expand global free pool to 153 Vanilla 2014 cards
- Problem: Seed pool is thin for deckbuilding.
- Scope: Complete 43 Basic + 110 Classic Global Neutral cards + tokens in YAML + KB.
- Acceptance: 261 total cards validate cleanly with `src.validate_cards`.
- Status: Done.

## CC-005 US (25) & RU (25) Vanilla 2014 class pools
- Problem: Class identity needs full Basic (10) + Classic (15) 2014 parity.
- Scope: US Paladin + RU Warrior 25-card sets + tokens + KB notes.
- Acceptance: `tests/test_cards.py` passes exact 25/25 counts and ethics guardrails.
- Status: Done.

## CC-006 Deterministic match simulator & UiCard client integration
- Problem: Balance needs executable simulation and interactive card-feel testing.
- Scope: `src/simulate_match.py`, `ycarowr/UiCard` Unity `2022.3.62f1` bridge (`src/export_uicard_data.py`), and live Web client (`src/serve_uicard_web.py`).
- Acceptance: 100-game batch runs cleanly; interactive web session tests pass.
- Status: Done.

## CC-007 Cost-effective studio workflow (`CCGS` integration)
- Problem: Growing YAML/KB/sim files increase token burn and version-drift risk.
- Scope: `project.yaml`, `design/game-brief.md`, `production/session-state/active.md`, `src/studio_probe.py`, `.claude/` 40 KB read-guard, `docs/engine-reference/unity/VERSION.md`, and `card-battler` UX upgrades.
- Acceptance: `studio_probe`, `pytest`, and `security/agents/bundle/validate.py` pass cleanly.
- Status: In Progress.

## CC-008 Complete remaining 7 starter country 25-card Vanilla 2014 sets
- Problem: Only US and RU have full 25-card Vanilla 2014 class sets (`br`, `jp`, `gb`, `fr`, `de`, `it`, `kr` currently hold 4 starter seeds each).
- Scope: Author 25 cards each for remaining countries using `card-authoring.md` + `studio_probe`.
- Acceptance: All 9 countries reach 25 cards each and simulate cleanly.
