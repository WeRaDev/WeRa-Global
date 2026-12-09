# WeRa Hosting v3 — ops baseline, G1 delta, InCity recommendation

Document status: **Ops note** (architecture alignment + recommended sequence)  
Date: **2026-11-14**  
Authorization: **None** — does not approve production changes, merges, ACL edits, or restores  
Labels: **observed** = G1 facts; **decided** = owner v3 direction; **proposed** = ops recommendation pending owner confirmation

## 1. Purpose

Bridge three artifacts so implementation work follows the **simplest approved direction** without re-litigating withdrawn designs:

| Artifact | Role |
|----------|------|
| `Resources/Documents/Research/WeRa_Hosting_Shared_Odoo_Platform_v3.md` | **Current architecture baseline** (v3.0, 14 Nov 2026) |
| `ops/g1-inventory-frank-odoo-2026-11-13.md` | **Observed** Frank inventory (partial §12.1 discovery) |
| `Resources/Documents/Research/WeRa_Hosting_Final_Research_and_Architecture.md` | **Historical** v2 separate-stack research — superseded as default |

This note states:

1. What v3 decided.
2. How G1 already matches or diverges.
3. What **not** to build.
4. **Proposed** wave plan, including **InCity stays separate in wave 1**.
5. Remaining discovery and release gates.

## 2. Decided baseline (v3)

**Decided (owner):**

- **One shared Odoo environment and one shared database** for participating companies/websites (v3 D01).
- Separation via **multi-company + multi-website**, tested server-side — not menu hiding alone (v3 D02, D04).
- **Shared** upgrade, maintenance, and full-database recovery lifecycle accepted (v3 D03).
- **Native single backend** preferred over separate fleet portal / per-client runtimes for initial design (v3 D05).
- **Client confidentiality remains mandatory**; operational coupling does not imply shared private data (v3 §3.3, D04).
- **Client exit** = assessed separation/migration project, not a ready-made standalone DB handoff (v3 D08).
- **Filantropiasolar** outside initial consolidation (v3 D07).
- **SolarCity** remains agent governance authority; no platform-wide bot admin (v3 D10).
- Production restructuring still needs **separate explicit approval** (v3 D11).

**Explicitly withdrawn as default (v2):**

- Separate client DB/runtime/filestore/release as the baseline for unrelated clients.
- Independent per-client application upgrade/restore as a platform promise.
- Separate infrastructure-management portal as a day-one requirement.
- Fonseca **extraction/split** as the primary migration (that was the v2 gap-analysis default).

## 3. Observed state (G1 summary)

Host **Frank** (`wera-ss-pt-sn-1`) already serves public HTTPS via Cloudflare Tunnel.

### 3.1 Deployable units

| Unit | Port | Database | Shape vs v3 |
|------|------|----------|-------------|
| `unit-wera-sites` | `127.0.0.1:8070` | `wera_sites` (~218 MB) + filestore `/data/wera-sites/filestore` (~595 MB) | **Already shared multi-company / multi-website platform core** |
| `unit-incity-site` | `127.0.0.1:8073` | `incity_site` (~43 MB) + volume `incity_site_odoo_data`; spare `incity_ref` | **Separate stack** — not yet in shared DB |
| Filantropia on Frank | `8069` | none live | **Absent**; tunnel route stale |

Runtime (both live Odoo units): `filantropia-odoo:19.0` / `Odoo Server 19.0-20260908`; PostgreSQL **16.15**.

### 3.2 Companies and websites already on shared core (`wera_sites`)

| Logical brand | G1 anchors | Public edge |
|---------------|------------|-------------|
| WeRa Global | website_id **2**, domain `www.wera.global` | Yes → 8070 |
| Fonseca Gardens | website_id **5**, company_id **3**; domain string defect `…pt3/` | Yes → 8070 |
| Inteligente (B2B) | website_id **11**, `www.inteligente.site` | Yes → 8070 |
| Human Center secondary | website_id **10**, `inteligente.work` | **No** Frank tunnel map found |
| Residue | websites 1,3,4,6–9,12 (odoo.com leftovers, pallets, empty Filantropia row) | No / cleanup |

Custom modules on shared core: `wera_website`, `wera_sites_branding`, `wera_fonseca_site`.

### 3.3 InCity (separate)

- Domain `www.invisiblecity.site` → 8073.
- Addon `incity_community_shim`; themes include `theme_aviato` / `theme_common`.
- Own compose under `/home/wera/incity-site/`.

### 3.4 Edge and hygiene (observed defects)

- Canonical tunnel config: `/home/wera-admin/cloudflared-frank/config.yml`.
- Divergent partial copy: `/data/wera-sites/cloudflared/config.yml`.
- Dead origin: `odoo-frank.wera.global` → `127.0.0.1:8069`.
- Production conf weak spots: `workers = 0`; secrets in host conf/compose (paths only in inventory).

Full detail: `ops/g1-inventory-frank-odoo-2026-11-13.md`.

## 4. G1 delta vs v3 target diagram

v3 logical diagram places **WeRa + Inteligente + Fonseca + InvisibleCity** in **one** database.

| Participant | v3 diagram | G1 | Delta type |
|-------------|------------|-----|------------|
| WeRa Global | In shared DB | In `wera_sites` | **Config / cleanup** (not greenfield) |
| Inteligente.site | In shared DB | In `wera_sites` | **Config / cleanup** |
| Fonseca Gardens | In shared DB | In `wera_sites` | **Config / ACL / domain fix** — already co-tenanted |
| InvisibleCity | In shared DB | Separate unit | **Consolidation migration** or **dated exception** |
| Filantropia | Out of initial scope | Not live on Frank | **No consolidate**; edge residue only |
| Frank host | Candidate | Live public edge + City-of-Light colocated | Treat as **provisional production host**; still need capacity/recovery sign-off |
| Management plane | One Odoo backend | Same for shared core; second backend for InCity | Wave-1 accepts **two logins** if InCity excepted |
| `inteligente.work` | Not listed in v3 entities | In DB, no tunnel | **Scope decision** (live / retire / other host) |
| Legacy websites | Not listed | Present in DB | **Cleanup backlog** |

### 4.1 Interpretation

- For the **three brands on 8070**, v3 largely **ratifies existing topology**. Primary work is **confidentiality design, support, backup proof, hardening, residue removal** — not Fonseca database extraction.
- The only large structural migrate-to-shared-DB candidate is **InCity**.
- v2-style “split Fonseca to satisfy independent lifecycle” is **out of scope** unless a v3 §6.4 exception later requires stronger isolation than ACLs can provide.

## 5. Proposed operating model (wave plan)

### 5.1 Wave 0 — documentation alignment (this note)

**Proposed / in progress via docs only:**

- Treat v3 as architecture SoT.
- Treat G1 as partial discovery evidence for Frank Odoo edge.
- Retire v2 separate-stack default from active planning language.

### 5.2 Wave 1 — shared platform v1 = existing `unit-wera-sites` (**proposed**)

**In scope (participating):**

- Companies/websites: WeRa Global, Fonseca Gardens, Inteligente.site (and Inteligente company records as mapped).
- Single backend: `wera-sites-odoo` / DB `wera_sites`.
- Domains already on tunnel to 8070.

**Out of scope for wave 1 merge:**

- InCity data merge into `wera_sites` (**see §6**).
- Filantropia.
- Odoo Online Inteligente pilot DB (must not be conflated with Frank `wera_sites`).
- New bespoke hosting portal, cross-DB SSO, per-client PG/runtime split.

**Wave 1 workstreams (still need change approval per item):**

| ID | Workstream | Outcome |
|----|------------|---------|
| W1-A | Company/website/legal mapping freeze | Named map + owner of each domain |
| W1-B | Role + ACL + record-rule + sharing matrices | Per v3 §7; actual groups after inspection |
| W1-C | Confidentiality acceptance tests | v3 §12.3 with **named client-role accounts** |
| W1-D | Shared settings register | Mail, cron, integrations, assets, auth |
| W1-E | Full-platform backup + restore rehearsal | DB+filestore+release manifest; neutralized copy |
| W1-F | Edge hygiene | One tunnel SoT; 8069 disposition; Fonseca domain `pt3` fix |
| W1-G | Residue cleanup plan | Legacy websites, unused rows; no silent data loss |
| W1-H | Production hardening baseline | workers/resource limits, secret handling, `list_db`/proxy already partly OK |
| W1-I | Support design | Central WeRa support entry; not default public widget on client sites |
| W1-J | Commercial/edition check | Community vs Enterprise, seats, module licenses |
| W1-K | Owner parameters | RPO/RTO, maintenance windows, response hours, growth |

**Wave 1 success definition (proposed):**

- Client operator test accounts for Fonseca and Inteligente cannot access each other’s private records by UI, URL, search, export, or API (tested).
- WeRa admins use named accounts with explicit allowed companies.
- Documented full restore rehearsal exists; incident policy forbids one-client fix via blind shared restore without multi-client impact review.
- Edge defects from G1 closed or explicitly accepted with owner sign-off.
- Service limitations (shared upgrade/restore/exit-as-project) written for internal/commercial use.

### 5.3 Wave 2 — InCity disposition (**proposed default: exception, not merge**)

See §6. Only after wave 1 confidentiality + backup gates, reconsider merge if dual-backend cost dominates.

### 5.4 Wave 3 — optional platform growth

- Provider-only commercial refinements inside shared DB.
- SolarCity company/website-scoped integration when contract exists.
- Filantropia inclusion review.
- Selective-recovery procedure **study** (v3: evaluate, do not promise).
- Stronger isolation **exception** environments only if stop conditions fire.

## 6. InCity recommendation (**proposed**)

### 6.1 Recommendation

**Keep `unit-incity-site` as a dated, explicit exception to the v3 “all clients in one DB” diagram for wave 1.**

Rationale:

1. **v3 priority is one backend and simplicity.** The shared core already gives one backend for WeRa + Fonseca + Inteligente. Forcing InCity merge adds the hardest migration first.
2. **G1 already matches a safe separate unit** (own DB, runtime, filestore, port, modules).
3. **v3 §6.4** allows separate client environment when isolation, lifecycle, or contract justifies it — document it rather than merge by diagram inertia.
4. **Merge cost:** module/theme differences, filestore coalesce, identity/record collision, dual public cutover, full multi-client regression — high blast radius on a live shared DB that already hosts other brands.
5. **Confidentiality testing** is cheaper and clearer on the existing three-company DB before importing a fourth brand’s history.

### 6.2 Exception record (draft — needs owner confirmation)

| Field | Proposed value |
|-------|----------------|
| Exception ID | `EX-2026-11-INCITY-SEPARATE-UNIT` |
| Subject | `t-incity` / `unit-incity-site` |
| Baseline waived | Participation in shared `wera_sites` database for wave 1 |
| Still required | Confidentiality within InCity unit; backups; edge correctness; no cross-unit credential sharing |
| Admin UX impact | Second Odoo backend login for InCity operations |
| Revisit triggers | Client demands single provider backend; ACL model proven; paid consolidation project; or separate unit operationally unaffordable |
| Expiry / review | Review within 90 days or before next major shared-platform upgrade, whichever first |
| Non-goal | Silently weakening InCity or shared-core isolation |

### 6.3 If owner instead mandates InCity merge

Do **not** start cutover without:

1. Wave 1 confidentiality tests green on current shared core.
2. Isolated merge rehearsal on a **non-production** copy.
3. Module/theme compatibility plan (`incity_community_shim`, themes).
4. Filestore + attachment integrity plan.
5. Explicit multi-brand maintenance window and rollback (shared DB rollback affects WeRa/Fonseca/Inteligente).
6. Production-change approval (v3 D11).

## 7. What not to do

| Anti-pattern | Why |
|--------------|-----|
| Split Fonseca out of `wera_sites` “to match old v2 D01” | Contradicts v3; maximizes work against owner simplicity goal |
| Merge InCity into `wera_sites` without rehearsal and approval | Highest-risk change; not required for wave 1 simplicity |
| Hand full `wera_sites` dump to a leaving client | Contains other parties’ data (v3 §10) |
| Restore full shared DB to fix one client without impact review | Multi-client write loss / contamination (v3 §9.2) |
| Grant client operators Settings / multi-company all access for convenience | Breaks D04 |
| Rely on website domain routing alone for confidentiality | v3 §5.2 |
| Put WeRa hosting support chat on all public client pages by default | v3 §8.1 |
| Conflate Odoo Online pilot DB with Frank `wera_sites` | Different systems |
| Treat this ops note as production authorization | v3 D11 |

## 8. Discovery gap list (G1 complete ≠ v3 §12.1 complete)

Still thin or missing after G1 (delta discovery only):

| Category | Gap |
|----------|-----|
| Access | Users, groups, allowed companies, record rules, existing sharing |
| Apps | Per-installed-app privacy behavior (CRM, website, mail, customs) |
| Integrations | Mail, payments, bookings, webhooks, cron targets |
| Recovery | Backup tool, off-host retention, last restore evidence |
| Commercial | Edition entitlement, seats, third-party licenses |
| Owner params | RPO/RTO, downtime tolerance, budget, growth |
| SolarCity | Written targeting/credential/audit contract |
| Legal entities | Accounting parent/branch vs logical labels |
| Test env | Protected neutralized duplicate of shared platform |
| InCity access | Same ACL discovery if kept separate |

## 9. Release gates (mapped)

| Gate | Meaning under v3 + this note |
|------|------------------------------|
| Architecture direction | **Done** — v3 owner decision |
| G1 inventory (Frank Odoo edge) | **Done** — ops inventory |
| InCity exception or merge choice | **Proposed** exception — needs owner confirm |
| Confidentiality matrices + tests | **Open** — wave 1 release gate |
| Full backup/restore rehearsal | **Open** — wave 1 release gate |
| Edge hygiene | **Open** — change-controlled (HC-029) |
| Owner RPO/RTO/capacity | **Open** |
| Commercial check | **Open** |
| Production change approval | **Per change** — never implied by docs |

Stop conditions remain those in v3 §12.4 (unsafe client self-service, bypass modules, undemonstrated recovery, capacity/contract failure, exit exposing other clients, SolarCity over-privilege, custom security defeating simplicity).

## 10. Suggested implementation sequence

```text
1) Owner confirms: wave-1 scope = unit-wera-sites; InCity = EX-... or merge mandate
2) Delta discovery: ACL/users/sharing/backup/commercial (read-only)
3) Design package: matrices + test plan + backup method + edge change plan
4) Approve and execute edge hygiene + domain typo (low coupling) under change control
5) Build neutralized test copy; run confidentiality tests; fix gaps or narrow client self-service
6) Full restore rehearsal; document incident rules
7) Only then consider InCity merge project (if not excepted)
```

## 11. Backlog cross-reference

| Task | Disposition under v3 |
|------|----------------------|
| HC-028 G1 inventory | Done; evidence for this note |
| HC-029 Edge hygiene | Still valid under shared platform |
| HC-030 (old) D01 split decision | **Retarget** — v3 accepted shared DB; replace split language with owner params + InCity exception/merge + confidentiality gates |
| New work | Confidentiality matrix + tests; backup rehearsal; InCity exception sign-off |

## 12. Document control

| Field | Value |
|-------|-------|
| Authors context | Derived from v3 research + G1 inventory + 2026-11-14 alignment review |
| Secret policy | No credentials; path references only |
| Next update when | Owner confirms InCity exception/merge; or after ACL discovery pack lands |
| Wave-1 execution 2026-11-14 | Phase 0 draft + Phase 1 discovery + Phase 2 design filed under `ops/`; Phase 3–4 not started (no prod auth) |

### Related paths

```
ProductionBase/Inteligente/Resources/Documents/Research/WeRa_Hosting_Shared_Odoo_Platform_v3.md
ProductionBase/Inteligente/Resources/Documents/Research/WeRa_Hosting_Final_Research_and_Architecture.md  # historical
ProductionBase/Inteligente/ops/g1-inventory-frank-odoo-2026-11-13.md
ProductionBase/Inteligente/ops/README.md
```
