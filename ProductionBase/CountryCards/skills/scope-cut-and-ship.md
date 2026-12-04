# name
scope-cut-and-ship

# intent
Keep CountryCards shippable and cost-effective by cutting out-of-scope work against `design/game-brief.md`, verifying real runtime evidence, and never faking missing checks.

# trigger_conditions
- Asking what to cut, how to finish a playable slice, or closing a task in `tasks/`
- Before declaring UI, Unity, or web client features complete

# required_inputs
- `design/game-brief.md` (`Keep`, `Out of scope`, `Build order`)
- `project.yaml` (`modes.rigor`, `testing.strict`)
- Current `production/session-state/active.md` checkpoint

# procedure
1. Run `python -m src.studio_probe status` and `python -m src.studio_probe web-check`.
2. Protect every `Keep` pin in `design/game-brief.md` (`UiCardParameters`, 2014 deck invariants, `SOUL.md` dignity floor) — never cut a pinned invariant.
3. Propose cutting or deferring items that fall under `Out of scope` or lack runtime support, presenting at most 2-3 clear options for user decision (`guided` mode).
4. Verify actual execution evidence (`validate_cards`, `pytest`, HTTP smoke check, browser check). If Unity Editor or headless browser is missing, record `NOT ASSESSED` explicitly with reason.
5. Overwrite `production/session-state/active.md` `<!-- CHECKPOINT -->` in place (<25 lines) so the next session resumes cleanly.

# validation
- `python -m src.validate_cards` passes
- `python -m pytest -q` passes
- `python3 security/agents/bundle/validate.py --root .` reports `structure: valid`

# expected_outputs
- Concrete cut/defer list or verified closure summary
- Updated `design/game-brief.md` / `tasks/backlog.md` / `active.md` checkpoint

# failure_modes
- Reporting Unity compilation or visual checks as passed without running Unity or a browser (`NOT ASSESSED` must be explicit)
- Cutting `Keep`-pinned feel parameters or `SOUL.md` content guardrails

# handoff_notes
- Escalate process-weight changes (`modes.rigor`) in `project.yaml` only when `design/game-brief.md` outgrows a single page.
