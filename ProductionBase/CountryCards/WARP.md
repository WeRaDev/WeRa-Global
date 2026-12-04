# WARP.md
Project-specific operating rules for `CountryCards`.

## Project intent
CountryCards builds an original CCG whose **rules feel like Hearthstone 2014** while **classes are countries** and **cards are meme/social-media personas and tropes**, expressed as original art and text.

## Current maturity
- Stage: incubation / knowledge-base first.
- Source baseline: `KnowledgeBase/` plus `KnowledgeBase/research/hearthstone-2014/`.
- Priority: freeze mechanics + card schema, seed starter country classes and meme cards, then implement a deterministic rules engine.

## Delivery standards
- Keep changes small and reviewable.
- For non-trivial mechanics or economy changes, write or update an ADR before coding.
- Card additions must update both `KnowledgeBase/kb-cards/` narrative docs and `data/cards/` YAML when stats are fixed.
- Keep sprint work in `tasks/`.

## IP and content guardrails
- Do not copy Blizzard card names, art, flavor text, audio, or UI assets.
- Document mechanical inspiration as rules research, not as trademarked product identity.
- Content must not dehumanize real ethnic, national, or religious groups; punch up at systems and tropes, not vulnerable people.
- Do not target private individuals with harassment-themed cards; public meme archetypes only, with care.

## Quality baseline
- Card YAML must pass `python -m src.validate_cards`.
- Tests must pass for touched scope.
- Baseline folders/files must remain present (CI checks).

## Mandatory Gitea commitment identity (WARP-only)
- For every Gitea commit/push in this repository, use only the `WARP` account.
- Before commit, set repo-local identity to WARP:
  - `git config user.name "WARP"`
  - `git config user.email "<primary email of the WARP Gitea account>"`
- Before commit/push, verify `git config --get user.name`, `git config --get user.email`, and `git remote get-url origin` target the WeRa Global Gitea namespace.
