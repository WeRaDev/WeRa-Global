# name
card-balance-check

# intent
Detect mana-curve gaps, Vanilla 2014 stat-budget outliers, unwired card effects, and matchup winrate skew cheaply using deterministic CLI probes before editing YAML or simulator rules.

# trigger_conditions
- Before or after adding or tuning cards in `data/cards/`
- Updating constructed decks in `data/decks/`
- Adjusting card triggers or AI heuristics in `src/simulate_match.py`

# required_inputs
- Target domain (`us`, `ru`, `global`, or matchup deck)
- Current card YAML (`data/cards/*.yaml`) and `design/game-brief.md` Keep pins

# procedure
1. Run `python -m src.studio_probe coverage` to inspect explicitly handled vs vanilla vs unwired cards without reading full YAML/Python files.
2. Run `python -m src.studio_probe balance --games 50 --seed 2014` to gather mana curves, stat-budget outliers (`2*cost+1`), and winrate/turn length.
3. Inspect only outlier card line ranges using `python -m src.studio_probe sections <path>`.
4. Distinguish intentional 2014 drawbacks/discounts from unintentional over/under-budget stats.
5. Apply small, targeted stat/AI adjustments; never violate `design/game-brief.md` `Keep` pins (`deck_size 30`, `copy_limit_non_legendary 2`, `copy_limit_legendary 1`).
6. Re-run `python -m src.validate_cards`, `python -m src.export_uicard_data`, and `python -m pytest -q`.

# validation
- `python -m src.validate_cards` reports zero errors.
- `python -m pytest -q` passes all tests.
- Winrate and outlier summary reported concisely with exact sample size (`N` games, `seed`).

# expected_outputs
- Concise balance summary table/bullets (`terse` density)
- Updated YAML/KB/simulator changes if tuning was approved

# failure_modes
- Reporting "balanced" with zero simulated games (`NOT ASSESSED` if simulation skipped)
- Reading entire `global_vanilla_2014_classic.yaml` unnecessarily instead of using `studio_probe`
- Breaking Vanilla 2014 deck limits or `UiCardParameters` Keep pins

# handoff_notes
- Record updated balance decisions in `production/session-state/active.md` (`<!-- CHECKPOINT -->`).
- For mechanics changes beyond card stats, add/update an ADR under `docs/adr/`.
