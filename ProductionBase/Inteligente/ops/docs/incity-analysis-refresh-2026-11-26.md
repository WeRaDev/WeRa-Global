# InCity matrix analysis refresh — 2026-11-26

## What ran
1. Live fact refresh (`content_current`) from `https://www.invisiblecity.site` — 63 unchanged, 6 skipped, 0 errors.
2. Full re-write of **executive summary**, **8 page analyses/guidelines**, and **69 section** interpretations + suggestions.
3. All sections set to `pending_review` (finals kept). Artifact: `odoo_addons/inteligente_content_matrix/data/seeds/incity_analysis_refresh_2026-11-26.json`.

## Brand hierarchy used
1. Private day, only your group  
2. Lisbon **or** Sintra start  
3. Story-led local guide  
4. Optional Goodfoot  
5. Theatre/convertible as colour only  

## Highest-impact Home findings
| Issue | Live signal | Suggestion direction |
|-------|-------------|----------------------|
| Generic H1 | EASY SINTRA | Private Sintra days, told properly |
| CAPS / typos | TOTTALY, FOLOW, REGENARATION, MAKE´S | Sentence case + corrected Goodfoot copy |
| Duplicate claim | hero.claim + claim_dup | One craft line; empty sugg on dup = remove |
| Wrong market promo | R$ 200 PT-BR block | EUR multi-stop WhatsApp CTA |
| Broken CTAs | FROM / VASCO DA LAMA only | Named next steps |
| Footer chrome | ABOUT US scrape / Odoo leftover | Clean about + contacts; hide chrome |

## Bot review
Session redo on Home (or new session) should now show **19 open** on `/` and pending work on other pages. Accept/edit suggestions; do not apply to production until verify is green on staging.
