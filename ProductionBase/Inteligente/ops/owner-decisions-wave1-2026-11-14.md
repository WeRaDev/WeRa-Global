# Owner decisions — WeRa Hosting wave 1

Status: **CONFIRMED** (owner sign-off 2026-11-17)  
Date: 2026-11-14; confirmed 2026-11-17  
Related: `v3-shared-platform-baseline-g1-delta-2026-11-14.md`, plan wave-1, HC-030  
Authorization: OD confirmations enable gated Phase 3–4 work under OD-9/10/11 rules. Each destructive live overwrite still needs explicit `CONFIRM DESTRUCTIVE`. Residue deletion (OD-12) waits until backup gate evidence exists.

## How to confirm

For each item, set `Status` to **Confirmed** and initial/date, or replace the proposed value. Until confirmed, implementers treat **Proposed** rows as planning defaults only.

## Decisions

| ID | Question | Proposed default | Status |
|----|----------|------------------|--------|
| OD-1 | Wave-1 participating unit | `unit-wera-sites` only (WeRa Global, Fonseca Gardens, Inteligente.site) | Confirmed |
| OD-2 | InCity disposition | Exception `EX-2026-11-INCITY-SEPARATE-UNIT` — keep `unit-incity-site` separate; review in ≤30 days | Confirmed |
| OD-3 | Fonseca split (v2-style) | **Rejected** under v3 baseline | Confirmed |
| OD-4 | RPO (shared platform) | 24h class until measured (aligns with Odoo daily backup guidance as floor, not SLA) | Confirmed 24h |
| OD-5 | RTO (shared platform full restore) | Best-effort &lt; 8h once restore path proven; unproven today | Confirmed A |
| OD-6 | Maintenance window | Announce ≥24h ahead for shared upgrades; emergency security ASAP | Confirmed |
| OD-7 | Support response hours | Business hours Europe/Lisbon weekdays until staffing defined | Confirmed |
| OD-8 | `inteligente.work` | **Ignore for edge** until product owner wants it public; keep DB row | Confirmed |
| OD-9 | Edge change approver | Owner (Mike) or designate | Confirmed Owner |
| OD-10 | ACL / production user change approver | Owner | Confirmed |
| OD-11 | Restore drill / DB copy approver | Owner; destructive needs explicit CONFIRM | Confirmed |
| OD-12 | Residue website deletion approver | Owner after backup gate | Confirmed |
| OD-13 | Growth expectation (12 months) | Current brands only; no new shared-DB client without ACL review | Confirmed |
| OD-14 | Commercial disclosure | Client/ops materials must state shared upgrade/restore and exit-as-project | Confirmed |

## Exception draft (OD-2)

If OD-2 confirmed:

| Field | Value |
|-------|-------|
| ID | `EX-2026-11-INCITY-SEPARATE-UNIT` |
| Subject | InvisibleCity / `unit-incity-site` |
| Waives | Wave-1 participation in shared `wera_sites` |
| Still required | Own backups, edge health, no shared credentials with core |
| Review by | **2026-12-17** (≤30 days from confirm) or before next major shared upgrade |

Owner signature / date: **2026-11-17 (Mike / owner)**

Confirmed values snapshot:
- OD-4 RPO = **24h** (option A); not a public SLA until daily job proven
- OD-5 RTO = **&lt; 8h best-effort** (option A) after first successful drill
- OD-9/10/11/12 approver = **Owner (Mike)**; no designate; destructive live restore requires `CONFIRM DESTRUCTIVE`; OD-12 only after backup gate

## Notes from discovery (inform decisions)

- No automated off-host backup pipeline proven; restore artifacts exist under work/ and odoo-app/backups (see delta discovery).
- Only one active full internal admin-style user on shared core (`marketing.fransis@gmail.com`); `mr.mike@wera.capital` inactive.
- No client-operator accounts scoped to Fonseca-only yet — confidentiality tests need **new test users**, not production role assumption.

---

## Elaborations (OD-3, OD-4, OD-5, OD-9 … OD-12)

### OD-3 — Fonseca split (v2-style) — **Confirmed: Rejected**

**What “Fonseca split” meant (v2 research)**

Under the withdrawn separate-client baseline, Fonseca Gardens would leave the shared `wera_sites` database and become its own deployable unit: own Odoo runtime, own PostgreSQL database, own filestore, own release pin, own backup/restore boundary—similar to how InCity already runs on `:8073`.

**What rejection means in practice**

| Keep (wave 1+) | Do not do |
|----------------|-----------|
| Fonseca stays company_id **3** / website_id **5** inside `wera_sites` | Extract Fonseca to a new compose stack “for isolation purity” |
| Confidentiality via multi-company + website ACLs and tests (design package T1–T12) | Promise independent Fonseca-only full-DB restore |
| Shared upgrades/restores with WeRa + Inteligente | Treat Fonseca maintenance as zero-impact on other brands |
| Exit = assessed separation project if they leave hosting | Hand them a raw `wera_sites` dump |

**Why rejected (aligned with v3)**

- Owner priority is one native backend, not per-client stacks.
- Fonseca is already co-tenanted; split is the expensive migration, not the status quo.
- v3 accepts shared lifecycle; split would reintroduce v2 cost without owner demand.

**What rejection does *not* waive**

- Mandatory client confidentiality (D04 / tests).
- Least-privilege Fonseca operator (company 3 only)—still required.
- Future **exception** if ACLs cannot safely allow client self-service (v3 §6.4): then split or provider-operated-only is reconsidered with a new OD—not silent.

**Revisit triggers**

- Confidentiality tests fail and cannot be fixed without Settings-level client rights.
- Contract or regulation requires independent restore/upgrade.
- Fonseca (or insurer) demands dedicated DB in writing.

**Owner action:** Already **Confirmed Rejected**. No further choice unless a revisit trigger fires.

---

### OD-4 — RPO (Recovery Point Objective) for shared platform

**Definition**

**RPO** = maximum acceptable **data loss** measured in time: if disaster hits at time T, backups may only be guaranteed as fresh as T − RPO.

Example: RPO **24h** means up to one day of leads, page edits, and filestore uploads may be gone after restore from the last good backup.

**Scope (wave 1)**

- Applies to the **full** shared unit: DB `wera_sites` + filestore `/data/wera-sites/filestore` (+ release manifest).
- **Not** a per-brand RPO. One failed/missed backup affects WeRa, Fonseca, and Inteligente together.
- InCity (separate unit) needs its **own** RPO decision later; not covered by OD-4 unless you explicitly extend it.

**Proposed default: 24h class**

| Element | Meaning |
|---------|--------|
| Target | At least one successful paired DB+filestore capture per calendar day |
| Floor | Matches common Odoo “daily backup” guidance as a **minimum design floor**, not a public SLA |
| Until measured | Do not publish “RPO 24h” to clients until an automated job has **proven** successive daily successes |

**Options to confirm (pick one)**

| Option | RPO | Ops implication | Fit |
|--------|-----|-----------------|-----|
| A (proposed) | **24 hours** | Daily off-host backup; monitor “backup age &lt; 24h” | Default for small multi-brand site platform |
| B | **12 hours** | Twice-daily capture; more I/O/storage | If same-day lead loss is painful |
| C | **4 hours** | Frequent dump or continuous WAL-style approach; higher complexity | Only if justified; fights “simplest” path |
| D | **Best effort / undefined** | No numeric promise; internal target still daily | Honest while pipeline unbuilt—**must not** imply SLA |

**What you must also decide when confirming OD-4**

1. **Off-host destination** (another machine, encrypted object storage)—same-disk copies do not satisfy serious RPO.
2. **Retention** (e.g. 7 dailies + 4 weeklies)—separate from RPO but required for restore choice.
3. **Who is alerted** if backup is missing or older than RPO (ties OD-7 later).

**Evidence gate:** OD-4 becomes “operational” only after backup method in `wave1-design-package` §7 runs successfully on a schedule. Until then status stays **Proposed** even if you pick a number.

**Owner action:** Choose A/B/C/D (or custom hours); set Status=Confirmed; note destination preference if known.

---

### OD-5 — RTO (Recovery Time Objective) for shared platform full restore

**Definition**

**RTO** = maximum acceptable **downtime** to restore service after a declared restore-from-backup incident: from decision-to-restore until participating public sites and admin login are usable again.

**Scope (wave 1)**

- **Full-platform** restore only (entire `wera_sites` + filestore), not surgical single-client restore.
- Includes: bring-up of Odoo+DB on target, DNS/tunnel still pointing at healthy origin, smoke checks (login + Host-header homepages for active brands).
- **Excludes:** redesign, ACL cleanup, content rebuild from scratch, InCity unit, City-of-Light non-Odoo services (unless same host failure—then multi-product RTO is worse and out of OD-5 alone).

**Proposed default: best-effort &lt; 8h once proven**

| Element | Meaning |
|---------|--------|
| &lt; 8h | Aspirational ceiling **after** one timed restore rehearsal exists |
| Best-effort | Not a contractual SLA until you say so under OD-14/commercial |
| Unproven today | No measured wall-clock restore of current `wera_sites`+filestore pair on record as wave-1 gate |

**Options to confirm (pick one)**

| Option | RTO | Implication |
|--------|-----|-------------|
| A (proposed) | **&lt; 8 hours** best-effort after first successful drill | Reasonable for manual restore on Frank-class host |
| B | **&lt; 4 hours** | Requires practiced runbook, pre-staged images/volumes, possibly standby ports |
| C | **&lt; 24 hours** | More honest before automation; lower pressure |
| D | **Undefined / best effort** | No number; drill still required before claiming readiness |

**Dependencies**

- Restore rehearsal (Phase 4) **measures** actual duration → may force OD-5 revision (if drill takes 14h, do not keep advertising 8h).
- Host failure that also kills tunnel/DNS/City stack can exceed Odoo-only RTO; document “Odoo app RTO” vs “whole Frank RTO” if needed.
- **Never** use “restore over live to fix one client” as the RTO path without multi-brand impact approval (v3 §9.2).

**Owner action:** Choose A/B/C/D; Status=Confirmed; accept that first drill may rewrite the number.

---

### OD-9 — Edge change approver

**What counts as an “edge change”**

Any change that affects how the public internet reaches Odoo (or fails closed), including:

- Cloudflare Tunnel config (`config.yml`), credentials rotation, container recreate of `filantropia-cloudflared-frank`
- Ingress hostnames, origin ports (`8070` / `8073` / `8069`), `httpHostHeader` rewrites
- DNS records for `wera.global`, `fonsecagardens.pt`, `inteligente.site`, `invisiblecity.site`, and `*.wera.global` aliases
- Declaring/moving canonical config path (SoT vs `/data/wera-sites/cloudflared/` stale copy)
- TLS/certificate interventions at Cloudflare that change routing behavior

**What is not OD-9 alone**

- Pure Odoo website content edits
- ACL/user changes (OD-10)
- DB dump/restore (OD-11)
- Residual website row deletion inside Odoo (OD-12)

**Proposed approver**

| Role | Who |
|------|-----|
| Primary | **Owner (Mike Ananyin)** |
| Optional designate | Name a deputy only if written here (e.g. on-call engineer)—empty = no deputy |

**Approval bar (minimum)**

1. Written go (chat/email/ticket) citing HC-029 / design package §8 steps E1–E6.  
2. Pre-probe list of public URLs.  
3. Rollback: previous `config.yml` hash + how to revert container mount.  
4. Post-probe evidence stored under `ops/` or agreed evidence path.  
5. Approver identity + timestamp in the change record.

**Agent/automation rule**

- Agents **must not** edit live tunnel/DNS without OD-9 approver’s explicit go for that change.  
- Read-only inspection of edge config remains allowed when the user asks for discovery.

**Owner action:** Confirm primary = Mike; optionally name designate; Status=Confirmed.

---

### OD-10 — ACL / production user change approver

**What counts as an ACL / production user change**

On **live** `wera_sites` (and live InCity if in scope):

- Creating/modifying/deleting internal or portal users
- Changing passwords/API keys/OAuth for production accounts
- Group membership (especially Access Rights, Settings, Administration, Multi Companies, Website Editor)
- Allowed companies / default company on users
- Record rules, access rights (`ir.model.access`), security categories edits
- Installing modules that ship new security files or widen access
- Granting client “operator” rights on production after tests

**What is not OD-10 alone**

- Edits on an **isolated neutralized copy** used only for T1–T12 (still need OD-11 if copy involves prod data extract)
- Read-only SQL listing of users/groups (discovery)
- Edge routing (OD-9)

**Why this gate exists**

Delta discovery: only active full admin is `marketing.fransis@gmail.com` with all companies + Access Rights. Mistaken “fix access” grants are the main way to break v3 confidentiality.

**Proposed approver:** **Owner (Mike)** only, until a security-trained deputy is named.

**Approval bar (minimum)**

1. Named users/groups/companies to change and business reason.  
2. Prefer proof on **copy** first for new client-operator patterns.  
3. Rollback: deactivate user / revert groups.  
4. No production client operator goes live until relevant confidentiality tests pass or residual risk is **written accepted**.  
5. Approver + timestamp in change record.

**Owner action:** Confirm approver; Status=Confirmed.

---

### OD-11 — Restore drill / DB copy approver

**What counts**

| Action | Risk | Confirm style |
|--------|------|----------------|
| `pg_dump` / filestore tar of production for off-host backup | Read-heavy; low mutation | OD-11 go |
| Create neutralized **copy** DB/stack from prod data | Data duplication; mail/payment leak if not neutralized | OD-11 go |
| Restore into **isolated** ports/host (rehearsal) | Safe if isolated; still resource impact on Frank | OD-11 go |
| Restore **over** live production volumes/DB | **Destructive** multi-brand outage + data loss window | OD-11 + explicit **`CONFIRM DESTRUCTIVE`** (or equivalent) from approver |
| `docker compose down -v`, volume rm, drop DB | Destructive | **`CONFIRM DESTRUCTIVE`** |

**Proposed approver:** **Owner (Mike)**; destructive restore-over-live always Owner, non-delegable unless OD text says otherwise.

**Mandatory conditions for any prod-data copy/drill**

1. Neutralize copy: disable crons that mail/pay; clear/block real SMTP; sandbox Stripe; test `web.base.url`.  
2. State target ports/paths so live `:8070` is not overwritten by mistake.  
3. Record start/end time (feeds OD-5).  
4. Off-host backup destination must not be “only the same disk as prod” for the **authoritative** backup set.  
5. Agents stop at the plan/commands if CONFIRM string missing for destructive steps.

**Owner action:** Confirm approver + that destructive live restore requires `CONFIRM DESTRUCTIVE`; Status=Confirmed.

---

### OD-12 — Residue website deletion approver

**What “residue” means**

Inside `wera_sites`, website rows (and related pages/menus/redirects) that are **not** wave-1 participating public brands, e.g. from G1/delta:

- Imported / pallet websites (empty domain)
- `*.odoo.com` leftover domains (WERA Capital, GL0RY, …)
- Empty FilantropiaSolar website row
- Other unpublished duplicates

**Participating sites (do not treat as residue)**

- website 2 WeRa Global, 5 Fonseca, 11 Inteligente.site  
- website 10 `inteligente.work` only if OD-8 still says keep—**unpublish ≠ delete** without OD-12

**Why a separate approver gate**

Deletion in Odoo can cascade (pages, views, menus, redirects, menu XML ids). Mistaken delete is hard to undo without backup (OD-4/11). v3/E04-style caution: uninstall/delete is not a cleanup toy.

**Rules**

1. **No residue deletion** until backup gate has a usable restore path (OD-4/11 progress)—at minimum a fresh paired dump+filestore after OD-11 approval.  
2. Prefer order: inventory → unpublish → archive naming → delete on copy first → delete on prod.  
3. Approver signs a **list of website ids/names** to remove, not a vague “clean leftovers.”  
4. Related `website_rewrite` / menus for those ids reviewed so globals are not broken.

**Proposed approver:** **Owner (Mike)**, only **after** backup gate acknowledgment in the same change request.

**Owner action:** Confirm approver + “after backup gate” constraint; Status=Confirmed.

---

## Confirmation checklist (these ODs)

| ID | Your choice | Status |
|----|-------------|--------|
| OD-3 | Rejected (no Fonseca split) | **Confirmed** |
| OD-4 | RPO = **24h** / option A | **Confirmed** 2026-11-17 |
| OD-5 | RTO = **&lt; 8h best-effort** / option A | **Confirmed** 2026-11-17 |
| OD-9 | Edge approver = **Owner (Mike)** (designate = none) | **Confirmed** |
| OD-10 | ACL/user approver = **Owner (Mike)** | **Confirmed** |
| OD-11 | Restore/copy approver = **Owner (Mike)** ; destructive = **Y** CONFIRM DESTRUCTIVE | **Confirmed** |
| OD-12 | Residue deletion approver = **Owner (Mike)** ; only after backup gate **Y** | **Confirmed** |

Owner sign-off date: **2026-11-17**

Proceed authority (2026-11-17): owner directed to confirm this file and proceed with wave-1 gated execution (backup + isolated restore drill + edge hygiene). No authority for restore-over-live or residue deletion until backup gate evidence is recorded.
