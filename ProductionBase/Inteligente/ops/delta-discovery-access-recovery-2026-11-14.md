# Delta discovery — access, integrations, recovery (Frank shared core)

Document status: **Observed** (read-only)  
Collected: **2026-11-14** UTC on `wera-ss-pt-sn-1`  
Scope: `wera_sites` / `unit-wera-sites` primarily; light InCity note  
Secrets: **not** recorded  

Extends: `g1-inventory-frank-odoo-2026-11-13.md`  
Baseline: `WeRa_Hosting_Shared_Odoo_Platform_v3.md` §12.1 gap fill  

## 1. Companies

| id | name | parent_id | active |
|----|------|-----------|--------|
| 1 | INTELIGENTE RAZÃO - UNIPESSOAL LDA | null | true |
| 2 | WeRa Capital Portugal | null | true |
| 3 | Fonseca Gardens | null | true |

No parent/branch hierarchy configured.

## 2. Websites (company mapping)

| id | name | domain (2026-11-14) | company_id |
|----|------|---------------------|------------|
| 2 | WeRa Global | `https://www.wera.global` | 1 |
| 5 | Fonseca Gardens | `https://www.fonsecagardens.pt` | **3** |
| 11 | Human Center B2B | `https://www.inteligente.site` | 1 |
| 10 | Human Center | `https://www.inteligente.work` | 1 |
| 1,3,4,6–9,12 | legacy / empty | various / empty | mostly 1 |

**Note:** G1 (2026-11-13) recorded Fonseca domain with `pt3` typo; **2026-11-14 probe shows corrected** `https://www.fonsecagardens.pt`. Re-verify if drift returns.

**Structural issue:** WeRa Global (website 2) and Inteligente.site (website 11) both use **company_id = 1** (Inteligente Razão). Multi-company separation does **not** separate WeRa brand vs Inteligente brand at company layer — only website layer. Fonseca is the only public brand with a dedicated company (3).

`web.base.url` = `https://www.inteligente.site` (single base URL for multi-website DB — expected friction for mail/links).

## 3. Users (shared core)

### 3.1 Internal (`share=false`)

| id | login | active | default company | Allowed companies (rel) | Groups (en_US) |
|----|-------|--------|-----------------|-------------------------|----------------|
| (system) | `__system__` | n/a | — | — | Access Rights, Administrator, Multi Companies, Editor and Designer, … |
| | `marketing.fransis@gmail.com` | **true** | 1 | **1,2,3** | Access Rights, Administrator, Multi Companies, Editor and Designer, Internal User, Role/Administrator, Allowed, Creation |
| | `mr.mike@wera.capital` | **false** | 2 | 1,2 (from rel sample) | Access Rights, Administrator, Multi Companies, Editor and Designer, … (no Internal User row in sample) |

**Implication:** There is **no** least-privilege WeRa service admin vs Fonseca-only client operator today. The only active internal human is a **full platform administrator** with all companies.

### 3.2 Portal / public (high level)

- Several `share=true` portal users default company 1 (e.g. guest-like emails observed).
- Public users exist per website/company pattern (including company 2 and 3 public users).
- Portal users are **not** a substitute for backend client operators (v3 E05).

### 3.3 InCity (light)

| login | active | notes |
|-------|--------|-------|
| `saintvasco@googlemail.com` | true | Primary named user on `incity_site` |
| plus system/public | | 4 users total |

Separate DB — no shared login with `wera_sites`.

## 4. Record ownership / sharing signals

| Model | Observation |
|-------|-------------|
| `res_partner` | **37** total; **34** with `company_id` NULL; **3** set — **default sharing risk high** |
| `crm_lead` | company 1: 10; company 3: 1; null: 2 |
| `product_template` | company 1: 1; null: 3 |
| Multi-company `ir_rule` | Standard company rules present (partner, user, product, accounting samples) |
| Custom module security XML/CSV under addons | **None found** — customs rely on core rules + website scoping |

## 5. Installed modules (33)

Includes: `base`, `web`, `website`, `website_crm`, `website_mail`, `website_partner`, `crm`, `sales_team`, `mail`, `payment` (+ Stripe enabled among providers), customs `wera_website`, `wera_sites_branding`, `wera_fonseca_site`, and supporting deps.

**Edition signal:** Community-style image + customs; Stripe payment provider enabled. No Enterprise-only module names asserted in installed list. Commercial entitlement still owner/contract (not proven here).

## 6. Integrations

| Area | Finding |
|------|---------|
| Outgoing `ir_mail_server` | **0 rows** — no SMTP server configured in DB |
| Mail aliases | Present (standard Odoo aliases) |
| `mail.catchall` / default from | Not fully enumerated; base URL is inteligente.site |
| Payment | **Stripe** state enabled; others disabled/test (e.g. COD test) |
| Cron | Many jobs; email queue manager and some message jobs active; fetchmail and many marketing/accounting jobs inactive |
| Custom security | No extra ACL files in addons tree |

## 7. Recovery artifacts (not a managed backup service)

| Location | Content (observed) | Assessment |
|----------|-------------------|------------|
| `/data/wera-sites/work/restore-20261016T125249Z` | ~930M restore workdir | Ad-hoc restore residue (Oct 2026) |
| `/home/wera/odoo-app/backups/*.sql.gz` / `*.dump` | ~18–19M dumps (e.g. pre_wera_global, pre_wera_website Jul 2026) | Point-in-time manual dumps; **may be old DB name `wera` not `wera_sites`** |
| Filestore archive tiny (~20B listed) | Incomplete filestore backup signal | **Not** valid DB+filestore pair evidence |
| Cron system backups of platform | No clear scheduled off-host job found in quick search | **Gap** |
| InCity | Not fully inventory of backup schedule | Gap |

**Conclusion:** Artifacts exist; **no demonstrated current automated remote backup + paired filestore + restore rehearsal** for `wera_sites`. Wave-1 backup gate is **open**.

## 8. Confidentiality readiness (preliminary)

| Control | Status |
|---------|--------|
| Separate company for Fonseca | Present (id 3) |
| Separate company for WeRa vs Inteligente | **Absent** (both websites on company 1) |
| Client operator users with single-company ACL | **Absent** |
| Partner records company-scoped | **Mostly null company_id** — fail risk |
| Custom module ACL hardening | **None** |
| Admin everyday account least-privilege | **Fail** — single active admin is Settings-level |

## 9. Gaps still open after this delta

- Full portal user purpose/ownership interviews  
- Record-rule effectiveness tests (need test users)  
- Off-host backup destination and retention  
- Legal entity vs company labels  
- SolarCity contract  
- InCity backup/ACL depth  
- Whether Stripe live keys are production (do not export)

## 10. Evidence method

SSH `wera@wera-ss-pt-sn-1`, `docker exec` psql on `wera-sites-db` / `incity-site-db`, filesystem `find`/`ls`/`du`. No secret values copied to git.
