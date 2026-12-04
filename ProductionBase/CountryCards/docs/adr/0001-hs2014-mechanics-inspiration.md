# ADR 0001: Hearthstone 2014 mechanics as rules inspiration

## Status
Accepted

## Date
2026-03-26

## Context
CountryCards needs a proven CCG rules skeleton so design can focus on country classes and meme cards. Hearthstone's 2014 launch / June 2014 Classic-era core is a well-documented, approachable baseline (30-card decks, mana crystals 1→10, hero powers, minions/spells/weapons, 7-board / 10-hand limits).

## Decision
- Adopt **mechanical inspiration** from Hearthstone 2014 core rules as `ruleset_id: hs2014-core-inspired-v0`.
- Implement an **original** rules engine and card identity; do not copy Blizzard assets, trademarks as product branding, or verbatim card text into shippable content.
- Keep historical research under `KnowledgeBase/research/hearthstone-2014/` as non-shippable reference.
- Classes map to **countries**; neutral pool maps to **global memes**.

## Alternatives considered
- Full original ruleset from scratch: higher design risk before content exists.
- Modern Hearthstone Standard rules: more keywords and moving targets; worse for a frozen v0.
- Physical-only TCG rules (MtG-like stack): heavier rules surface than desired for meme-first play.

## Consequences
### Positive
- Fast onboarding for designers who know 2014-era CCG feel.
- Clear validation targets for deck size, mana, board limits.

### Negative
- Must actively avoid IP contamination.
- Players may over-compare balance to Blizzard history; balance is original.

## Validation plan
- Document rules in `KnowledgeBase/kb-mechanics/docs/rules/01-core-ruleset.md`.
- Encode card schema constraints matching deck/hand/board limits.
- Legal/IP review before public branding.

## Follow-up actions
- Seed country class roster and starter cards.
- Implement deterministic match simulator after catalog freeze for v0.
