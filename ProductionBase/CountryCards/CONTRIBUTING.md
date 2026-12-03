# Contributing to CountryCards

## Branching and pull requests
- Default branch: `main`.
- Use short-lived topic branches (`feat/*`, `fix/*`, `chore/*`, `docs/*`).
- Keep pull requests focused and include verification steps.

## Definition of Ready
A task is ready only when it has:
- Problem statement and scope/non-scope
- Acceptance criteria
- Dependency list
- Validation plan

## Definition of Done
A task is done only when:
- Implementation is complete and reviewed
- Tests for changed scope pass
- Card YAML validates when cards changed
- Documentation and KB notes are updated
- Content ethics review completed for new meme cards

## Required checks
- `python -m pytest -q`
- `python -m src.validate_cards`
- Baseline path presence (CI)

## Content contributions
- Add narrative rationale under `KnowledgeBase/kb-cards/`.
- Add machine stats under `data/cards/`.
- Cite meme origin as `hypothesis` unless a durable public source is linked.
