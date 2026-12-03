# CountryCards — KnowledgeBase

Canonical product knowledge for CountryCards. Implementation may lag; when code and KB conflict, fix both in the same delivery cycle.

## Product one-liner
A 1v1 digital CCG with **Hearthstone-2014-inspired mechanics**, where **classes are countries** and **cards are original meme personas and social tropes**.

## Evidence tags
Every non-trivial cultural or historical claim uses:
- `evidence_status: verified` — linked durable source
- `evidence_status: unverified` — plausible, needs source
- `evidence_status: hypothesis` — design assumption

## Domain index

| Domain | Path | Scope |
|--------|------|--------|
| Governance / glossary | `kb-governance/` | Terms, IP notes |
| Design principles | `kb-design/` | Ethics, tone |
| Mechanics | `kb-mechanics/` | Core ruleset v0 |
| Classes (countries) | `kb-classes/` | Country roster + hero powers |
| Cards | `kb-cards/` | Schema, catalogs, country card notes |
| Architecture | `kb-architecture/` | `UiCard` engine study & `CCGS` lean workflow |
| Research (non-ship) | `research/hearthstone-2014/` | Historical HS reference only |
| Research (social memes) | `research/social-memes/` | Geopolitics/stereotype formats on X/IG/FB |
| Group-chat vibe | `kb-design/docs/principles/02-group-chat-vibe.md` | Product tone for friend-group banter |

## Cards-first workflow
1. Read ethics + core rules.
2. Pick country class or global affinity.
3. Draft card narrative under `kb-cards/`.
4. Encode YAML under `data/cards/`.
5. Validate with `python -m src.validate_cards`.

## Machine-readable truth
- Card stats: `../data/cards/`
- Narrative rationale: this KnowledgeBase
