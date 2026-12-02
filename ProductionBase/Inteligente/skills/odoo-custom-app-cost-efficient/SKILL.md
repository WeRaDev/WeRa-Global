---
name: odoo-custom-app-cost-efficient
description: Cost-efficient Odoo 19 custom app patterns for Inteligente (Content Matrix, Discuss bots, website apply/verify). Use when extending inteligente_content_matrix, building operator bots, or shipping website content automation on Frank/InCity.
---

# name
odoo-custom-app-cost-efficient

# intent
Ship Inteligente Odoo custom apps with minimal rework by reusing the Content Matrix session patterns: inventory → unique location → decision bot → gated apply.

# trigger_conditions
- Working under `ProductionBase/Inteligente/odoo_addons/`
- Content Matrix, matrix bot, apply/verify, staging on Frank
- User asks for Odoo custom app features for consultancy/client brochure sites

# required_inputs
- Target addon path and Odoo host (usually Frank `incity-site`)
- Whether change is inventory, bot UX, apply engine, or ops/staging
- Prod vs staging DB names and public hostnames

# procedure
1. Read `odoo_addons/inteligente_content_matrix/` and `ops/docs/incity-*.md` before coding.
2. Prefer extending existing models (`copywriting.*`, matrix bot) over new apps.
3. Location changes: update live arch field ids + matrix `dom_id` + `data/seeds/incity_location_map_p0.json` together; registry loads the seed.
4. Bot UX: keep combined decide card; every option must be a valid session transition; add regression tests with `refresh_matrix_on_start=False`.
5. Apply: use `apply_one_section` for decide-path; bulk via apply.run dry-run on staging first.
6. Deploy: rsync models/views/data → `-u inteligente_content_matrix` → restart/recreate odoo → public GET probe.
7. Staging: filestore sync + asset-stub mounts + `incity-staging.wera.global` (not multi-label free SSL hosts).

# validation
- Module version bumped in `__manifest__.py` and README if needed
- Targeted tests pass on free http port
- Public HTML contains new `dom_id`s; matrix shared-dom map empty for Tier B rows
- Bot Accept shows live-apply note when flags enabled (or skip note for checklist)

# expected_outputs
- Code + seed + ops doc updates
- Deploy evidence (commands, probes)
- Residual risks (checklist-only chrome, CDN cache)

# failure_modes
- Duplicate `website.footer_custom` / header keys hide arch edits
- Shared parent `dom_id` reintroduces mixed facts
- Stale workers after rsync without recreate
- Auto-apply without unique target corrupts views

# handoff_notes
- Global skill `odoo-custom-module-dev` holds generic rules; this skill is Inteligente-specific.
- Next workstreams: P1 capture-from-editor, bulk one-pass apply, fuller nav/menu apply via `website.menu`.
