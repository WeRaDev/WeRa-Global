# WeRa Hosting — service limitations (wave 1)

Status: Draft for internal/commercial alignment  
Architecture: Shared Odoo multi-company / multi-website (`v3`)  
Platform unit: Frank `unit-wera-sites` (and optional separate InCity unit)

## What we provide

- One Odoo backend for participating WeRa / Inteligente / Fonseca websites (wave 1).  
- HTTPS sites on assigned domains via Cloudflare Tunnel.  
- Named administrator access for provider staff.  
- Client operator access **only after** roles are configured and confidentiality tests pass.

## What clients and operators must accept

1. **Shared maintenance** — upgrades, downtime, and full-database recovery apply to the whole participating platform, not one brand alone.  
2. **Recovery** — standard recovery is full platform restore (database + files together). Restoring “only one client” is not a promised product feature.  
3. **Exit** — leaving the platform is an assessed separation/migration project. A full database dump is not a client deliverable (it contains other parties’ data).  
4. **Confidentiality** — enforced by company/website configuration and access rights, tested periodically — not by separate servers per client in wave 1.  
5. **WeRa vs Inteligente** — currently share the same Odoo company record; website branding differs, but CRM-level separation between those two brands is limited until a future redesign.  
6. **Fonseca** — has a dedicated company record; still lives in the same database and upgrade/restore cycle.  
7. **InCity** — may remain on a separate Odoo unit (exception); that means a second admin login until consolidated.  
8. **Odoo Online moves** — custom modules may block or reduce Online portability; compatibility is assessed case by case.  
9. **Host** — Frank also runs other services; infrastructure incidents can affect multiple products.  
10. **No SLA numbers** in this draft until owner sets RPO/RTO and support hours.

## Provider commitments (target after wave-1 gates)

- Documented backup method and at least one restore rehearsal.  
- Change control for shared settings and edge routing.  
- No silent weakening of client data boundaries to “make demos work.”
