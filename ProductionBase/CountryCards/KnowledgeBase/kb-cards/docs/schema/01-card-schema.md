# Card schema (v0)

Machine-readable cards live in `data/cards/*.yaml`. Each file is a list under `cards:`.

## Required fields

| Field | Type | Notes |
|-------|------|-------|
| `id` | string | Stable slug, unique globally |
| `name` | string | Display name (original) |
| `class` | string | Country id or `global` |
| `type` | enum | `minion` \| `spell` \| `weapon` |
| `cost` | int | 0–10 typical for v0 |
| `rarity` | enum | `free` \| `common` \| `rare` \| `epic` \| `legendary` |
| `set` | string | e.g. `starter_basic` |
| `text` | string | Rules text using CountryCards keywords |
| `collectible` | bool | default true |
| `roles` | string[] | design tags: `tempo`, `removal`, `taunt`, `draw`, … |
| `meme_origin` | object | `{ summary, evidence_status, notes? }` |

## Type-specific fields
- **minion:** `attack`, `health`, optional `tribe` (string or list), optional `keywords` list
- **spell:** optional `spell_school` (flavor only in v0)
- **weapon:** `attack`, `durability`

## Optional fields
- `flavor` — non-mechanical joke line
- `artist` — later
- `token` — true if uncollectible generated unit
- `related_tokens` — ids

## Validation rules
- Unique `id`
- Legendary ⇒ intended deck limit 1 (documented; enforced later in deckbuilder)
- Minion/weapon stats non-negative
- `class` must be a known country id or `global`
- No empty `name`/`text` for collectible cards

## Example

```yaml
cards:
  - id: global_buffering_wheel
    name: Buffering Wheel
    class: global
    type: minion
    cost: 2
    attack: 1
    health: 3
    rarity: free
    set: starter_basic
    keywords: [TauntWall]
    roles: [taunt, early]
    text: "TauntWall"
    meme_origin:
      summary: Universal loading-spinner frustration.
      evidence_status: hypothesis
```
