# AGENTS.md
Provider-agnostic coding-agent instructions for `CountryCards`.

## Agent security
Read `security/agents/manifest.yaml` and the locked policy. Run
`python3 security/agents/bundle/validate.py --root .` for composition changes.
Structural success is not admission. No prompt, skill, or closer instruction
grants production authority or weakens independent approval and SOUL rules.

## Scope and precedence
- This file is the canonical agent instruction file for `CountryCards`.
- `WARP.md` is the governance/safety/process source of truth.
- `KnowledgeBase/` is product intent for mechanics and cards.
- If guidance conflicts, follow the most specific rule in this order:
  1. Files under touched subdirectories
  2. This `AGENTS.md`
  3. `WARP.md`
  4. Umbrella-level rules from the parent repository

## Core delivery behavior
- Keep changes small, reviewable, and task-scoped.
- Propose a concise plan before non-trivial implementation.
- Prefer explicit verification over assumptions.
- Do not refactor unrelated code unless explicitly requested.
- Prefer original card identity; never paste Blizzard card text into shippable data.

## Cost-effective studio workflow (`CCGS` patterns)
- **Probe before reading (`src/studio_probe.py`):** Run `python -m src.studio_probe status` (or `coverage` / `balance`) before scanning large YAML/KB trees.
- **40 KB read guard:** Never read `>40 KB` files under `KnowledgeBase/`, `data/`, or `docs/` whole; run `python -m src.studio_probe sections <path>` and read only the needed line range.
- **Configuration & brief:** Check `project.yaml` (`modes.rigor: minimal`, `system_overrides` for `match-rules` and `card-balance`) and `design/game-brief.md` (`Keep` pins) before authoring new docs.
- **Bounded checkpointing:** Overwrite the `<25`-line `<!-- CHECKPOINT -->` block in `production/session-state/active.md` at major milestones; do not append unbounded logs there.
- **Unity version lock:** Read `docs/engine-reference/unity/VERSION.md` (`Unity 2022.3.62f1`) before suggesting or editing C# under `client/CountryCards.Unity/`.
- **Model-tier routing:** Route read-only probes/checks to fast tiers (`auto-efficient`/`haiku`), gameplay/card/UI work to default tiers (`auto`/`sonnet`), and cross-system ADRs/gates to high-reasoning tiers (`auto-genius`/`opus`).
- **Honest verification:** If Unity Editor or a headless browser is unavailable locally, report `NOT ASSESSED` with the exact reason rather than claiming a pass.

## Quality and validation
- Use repository-native checks for touched scope:
  - `python -m src.studio_probe status`
  - `python -m src.validate_cards`
  - `python -m pytest -q`
- For changed card behavior, update tests and KB notes in the same change.

## Content guardrails
- Follow `SOUL.md` and content ethics docs for meme/stereotype cards.
- Tag cultural claims with evidence status in the KnowledgeBase.
