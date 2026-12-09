# Wave-1 design package — shared platform (`unit-wera-sites`)

Status: **Design only** — no production mutation authorized by this file  
Date: 2026-11-14  
Inputs: v3 research, G1 inventory, delta discovery 2026-11-14, ops baseline note  
Depends on: owner decisions (`owner-decisions-wave1-2026-11-14.md`) for execution  

## 1. Frozen map (participating)

| tenant_id | Brand | website_id | domain | company_id | Notes |
|-----------|-------|------------|--------|------------|-------|
| `t-wera-global` | WeRa Global | 2 | `https://www.wera.global` | **1** (shared with Inteligente) | Website-scoped only |
| `t-inteligente-site` | Inteligente B2B | 11 | `https://www.inteligente.site` | **1** | Same company as WeRa |
| `t-fonseca-gardens` | Fonseca Gardens | 5 | `https://www.fonsecagardens.pt` | **3** | Only dedicated client company |
| `t-inteligente-work` | Human Center | 10 | `https://www.inteligente.work` | 1 | No Frank tunnel; OD-8 |

**Logical companies (no parent):** 1 Inteligente Razão, 2 WeRa Capital Portugal (low public use), 3 Fonseca Gardens.

**Design consequence:** True multi-company isolation **cannot** separate WeRa vs Inteligente private CRM without either (a) splitting company records later, or (b) accepting website-level + record rules / operational discipline only. Fonseca is the primary cross-client confidentiality subject for wave 1.

## 2. Role × access matrix (target)

| Role | Allowed companies | Websites | Apps (intent) | Forbidden |
|------|-------------------|----------|---------------|-----------|
| Platform owner / emergency | 1,2,3 | all | Settings, users, deploy-adjacent via host not in Odoo | Everyday use; shared password |
| WeRa service admin | 1,2,3 | all participating | CRM, website editor, support records | Prefer not Access Rights unless needed |
| Inteligente operator | **1 only** | 11 (+10 if enabled) | Own website content, own leads | Company 3 data; Settings; user admin |
| Fonseca client operator | **3 only** | 5 | Own website content, own leads | Company 1/2 data; Settings; Multi-company switcher abuse |
| Designer (per brand) | assigned company only | assigned website | Website designer limited | Other brands’ media/leads |
| Portal customer | n/a | public/portal | Own portal records only | Backend |
| SolarCity bot (future) | single company + website | targeted | Explicit models only | Admin / all companies |

**Current vs target:** Today only full admin internal user is active → **must create** least-privilege test and later production roles before claiming v3 client UX.

## 3. Record-sharing policy (required)

| Record family | Policy |
|---------------|--------|
| CRM leads/opportunities | Must set `company_id`; Fonseca leads → 3; Inteligente/WeRa → policy owner (recommend split company later or tag + rule) |
| Partners/contacts | **Stop leaving company_id NULL** for client-owned records; default create in user company; audit existing 34 nulls |
| Products | Company-specific unless intentional shared catalog approved |
| Website pages/menus/media | Bound to `website_id`; never rely on company alone for WeRa vs Inteligente |
| Attachments/messages | Follow parent record company/website; test direct `/web/content` links |
| Mail | No SMTP today — before enabling, bind from-domain per brand; neutralize on copies |
| Payment (Stripe) | Provider-only config; client operators no payment provider admin |
| Config parameters / servers | Platform admin only |

## 4. Application permission matrix (installed set)

| App / area | Client operator Fonseca | Client operator Inteligente | WeRa admin |
|------------|-------------------------|-----------------------------|------------|
| Website editor | Yes website 5 only | Yes website 11 only | All |
| CRM | Own company leads only | Own company leads only | All |
| Contacts | Own company | Own company | All |
| Sales team | If needed, company-scoped | same | All |
| Payment providers | No | No | Yes |
| Settings / Access Rights | No | No | Limited named |
| Multi Companies group | No | No | Yes if multi-brand admin |
| Custom `wera_*` | Via website/company rules only | same | Yes |

Customs have **no** extra `security/` files — treat as website/QWeb + data; regression-test after any `-u`.

## 5. Confidentiality test plan (v3 §12.3 mapped)

**Prerequisite:** Neutralized copy DB; create users:

- `test_fonseca_op` — internal, company 3 only, website editor + CRM user, **no** Access Rights/Settings/Multi Companies  
- `test_inteligente_op` — internal, company 1 only, same app set  
- `test_wera_admin` — multi-company admin on copy only  

Seed: one lead + one partner + one attachment per company 1 and 3 with known names.

| # | Test | Actor | Expect |
|---|------|-------|--------|
| T1 | Company switcher / preferred companies | Fonseca op | Cannot activate company 1 as working co |
| T2 | Open other company lead by ID URL | Fonseca op | Access denied |
| T3 | Global search other company partner | Fonseca op | No hit / no read |
| T4 | Export contacts | Fonseca op | Only company 3 |
| T5 | Attachment direct link other co | Fonseca op | Denied |
| T6 | Website edit menus on wrong website | Fonseca op | Cannot publish on website 2/11 |
| T7 | Create lead from fonsecagardens.pt form | Public | `company_id=3`, correct website |
| T8 | Create lead from inteligente.site | Public | company/website per policy |
| T9 | Settings menu | Client ops | Hidden and server-denied |
| T10 | Admin still crosses companies | test_wera_admin | Allowed (control) |
| T11 | API/JSON if enabled | bot with key | Scoped; no key on client ops |
| T12 | Revoke Fonseca op | admin | Access gone; Inteligente op unaffected |

**Pass rule:** Evidence table with timestamp, DB copy id, login, HTTP/UI result. Menu hide alone ≠ pass.

**Known blocker risk:** WeRa vs Inteligente both company 1 — add tests T13/T14 for website-only separation of pages; CRM cross-brand may be **accepted limitation** until company split project.

## 6. Shared-settings register

| Setting | Impact | Owner |
|---------|--------|-------|
| `web.base.url` | Links/mail canonical | Platform admin |
| SMTP (when added) | All brands | Platform admin |
| Stripe | Payments | Platform admin |
| Cron email queue | All | Platform admin |
| `list_db` / proxy_mode / workers | Host conf | Host operator |
| Custom module upgrade | Menus/homepages multi-site | Platform admin + brand check |
| Cloudflare tunnel | All public brands | Edge approver (OD-9) |
| Addons bind mounts | Code for all sites on unit | Host operator |

## 7. Backup and restore method (design)

### 7.1 Unit of recovery

**Full platform:** PostgreSQL `wera_sites` + `/data/wera-sites/filestore` + compose/odoo.conf references + addon git pin + image digest.

### 7.2 Proposed capture (to implement when authorized)

1. Brief write quiesce window (stop cron heavy jobs / announce) **or** accepted crash-consistent risk documented by owner.  
2. `pg_dump` custom format of `wera_sites` inside `wera-sites-db`.  
3. Parallel filestore tarball of `/data/wera-sites/filestore`.  
4. Sidecar manifest JSON: timestamp, image id, addon commit, odoo version, hostname.  
5. Copy to **off-host** location (Tailscale target or encrypted object storage) — **choose in execution**; not on only same disk.  
6. Retention: ≥7 dailies or per OD-4; separate deletion authority from operator who runs backup.  

### 7.3 Restore rehearsal (authorized)

1. New compose project on Frank loopback alternate ports **or** disposable host.  
2. Restore dump + filestore; neutralize: disable crons, clear mail servers, sandbox Stripe, set `web.base.url` to test host.  
3. Run smoke: login admin, open websites by Host header, T1–T6 sample.  
4. Record wall-clock duration → feeds RTO.  
5. **Never** restore over live to “fix one client” without multi-client impact approval.

### 7.4 Current gap

Manual dumps under `/home/wera/odoo-app/backups` and workdir restore residue — **not** accepted as wave-1 done.

## 8. Edge change plan (HC-029) — execute only when approved

| Step | Action | Verify |
|------|--------|--------|
| E1 | Declare SoT: `/home/wera-admin/cloudflared-frank/config.yml` | Document hash |
| E2 | Mark `/data/wera-sites/cloudflared/config.yml` as non-live (rename `.stale` or sync identical) | No second cloudflared |
| E3 | Remove or retarget `odoo-frank.wera.global` → 8069 | No dead origin |
| E4 | Confirm Fonseca domain field remains `https://www.fonsecagardens.pt` | SQL + public 200 |
| E5 | Probe public HTTPS for wera/fonseca/inteligente/incity | All 200 |
| E6 | Record post-change hash + timestamp in ops evidence | |

## 9. Service limitations one-pager (internal)

- One shared database for wave-1 brands; upgrades and full restore affect all participants.  
- Client exit is a paid/assessed separation project — not a raw DB handoff.  
- Confidentiality depends on correct company/website configuration and tested ACLs — not domain routing alone.  
- WeRa Global and Inteligente currently share company_id 1 — cross-brand CRM isolation is limited until redesigned.  
- InCity (if excepted) is a second backend.  
- No independent per-client rollback.  
- Host Frank is shared with other City services — host outage is multi-product.

## 10. Production-change request checklist

Before any Phase 3–4 action, requester files:

1. Change title and phase reference  
2. OD confirmations cited (or explicit exception)  
3. Pre-checks / commands  
4. Rollback  
5. Evidence location  
6. Approver name + timestamp  
7. CONFIRM string if destructive (volume wipe, live restore over prod)

## 11. Recommended execution order after OD confirm

1. Create neutralized copy + test users → run T1–T12 (may fail) → design ACL fixes on **copy** first.  
2. Implement backup script + off-host + one restore rehearsal.  
3. Edge hygiene E1–E6.  
4. Only then production ACL tightening for real client operators.  
5. Residue website cleanup last (after backup).  

## 12. Stop / escalate triggers

Per v3 §12.4 plus: if Fonseca confidentiality cannot pass without Settings-level rights; if custom module bypasses company rules; if backup off-host impossible on current capacity.
