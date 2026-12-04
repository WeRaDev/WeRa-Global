# ADR 0003: Adopt Lean Cost-Effective Studio Workflow (Inspired by `Donchitos/Claude-Code-Game-Studios`)

## Status
Accepted

## Date
2026-12-03

## Context
CountryCards now spans 261 validated cards (`data/cards/*.yaml`), multi-file KnowledgeBase catalogs, a 1,100+ line match simulator (`src/simulate_match.py`), a Unity `2022.3.62f1` (`ycarowr/UiCard`) project, and an interactive web client (`client/web/index.html`). Without deterministic probes, read guards, version pinning, and bounded session state, coding agents burn excessive tokens loading huge YAML/Markdown files, risk generating Unity 6 APIs against a `2022.3` target, and lose continuity across context compactions.

## Decision
- Adopt the high-ROI, zero-bloat subset of `Donchitos/Claude-Code-Game-Studios` (MIT, `v1.3.0`) documented in `KnowledgeBase/kb-architecture/docs/02-ccgs-cost-effective-workflow.md`:
  - `project.yaml` as single source of studio workflow configuration (`modes.rigor: minimal`, `modes.automation: guided`, `features.read_guard: true`, `features.read_guard_kb: 40`, and `workflow_overrides.system_overrides` keeping `match-rules: standard` and `card-balance: full`).
  - `design/game-brief.md` as a 1-page playable compass with `Keep` pins bound to `UiCardParameters` and 2014 deck invariants.
  - `production/session-state/active.md` as a bounded (<25-line overwritten) checkpoint separating machine-read recovery state from narrative history.
  - `src/studio_probe.py` providing deterministic, sub-500-token CLI outputs (`status`, `coverage`, `balance`, `sections`, `read-check`, `web-check`).
  - `.claude/hooks/validate-read.py`, `.claude/hooks/session-start.py`, and `.claude/settings.json` plus `CLAUDE.md` compatibility shim pointing to `AGENTS.md`.
  - `docs/engine-reference/unity/VERSION.md` pinning `Unity 2022.3.62f1` and breaking API guards.
  - Lean CountryCards-native skills (`skills/card-balance-check.md`, `skills/scope-cut-and-ship.md`) keeping `security/agents/components.lock.json` hashes synchronized.

## Alternatives considered
- **Copy all 49 agents, 75 skills, and 62 templates from CCGS verbatim:** Rejected; introduces massive Godot/Unreal clutter, duplicates WeRa Global `WARP.md`/`AGENTS.md` governance, and increases token overhead.
- **Keep ad-hoc manual file inspection without `project.yaml` or `studio_probe.py`:** Rejected; linear token growth as card sets and engine rules expand.

## Consequences
### Positive
- Dramatically lower per-task token spend via deterministic probes, 40 KB read guards, `terse` doc density, and `minimal` default rigor.
- Cross-tool compatibility: works identically under Warp/Oz (`AGENTS.md`) and Claude Code (`CLAUDE.md` + `.claude/`).
- Unity `2022.3.62f1` API guardrails prevent costly C# compile errors once opened in Unity Editor.

### Negative
- Any updates to `AGENTS.md`, `CLAUDE.md`, or `skills/*.md` require refreshing SHA-256 hashes in `security/agents/components.lock.json` to keep `security/agents/bundle/validate.py` passing.

## Validation plan
- `python -m src.studio_probe status && python -m src.studio_probe coverage && python -m src.studio_probe balance --games 20`
- `python -m src.validate_cards && python -m pytest -q`
- `python3 security/agents/bundle/validate.py --root .`
