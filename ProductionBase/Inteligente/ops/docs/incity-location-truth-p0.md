# InCity location truth (P0 complete) — 2026-11-27

## Leftovers closed

| Leftover | Resolution |
|----------|------------|
| Full chrome inventory | Matrix rows for nav, brand, header contact, languages, copyright (+ footer columns) |
| Shared checklist parents | `lisbon.cta`/`custom` and `intv.cta_*` split to unique `dom_id`s; **shared map empty** |
| Accept does not write site | `auto_apply_on_decide` on website/session + `apply_one_section()` on Accept/Edit |

## Policy
- Tier-B row → unique field `dom_id` when possible.
- Parent ids = scroll fallbacks.
- Meta = `website_page_field`.
- Menus/languages often `manual_checklist` (data lives in `website.menu` / lang records).
- Accept/Edit auto-applies Tier A/B when:
  1. `copywriting.website.auto_apply_on_decide` is True
  2. session `auto_apply_on_decide` is True
  3. system param `inteligente_content_matrix.auto_apply_enabled` is True
  4. section is approved/updated with final and mapped method

## Module
**19.0.1.9.6**

## Seeds
`data/seeds/incity_location_map_p0.json` — registry SSOT

## Safety
- Checklist rows skip auto-apply with bot note.
- Disable flags without code change.
- Prefer staging dry-run for bulk campaigns still.
