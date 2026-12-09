# G1 Inventory — Frank Odoo hosting (WeRa Hosting)

Document status: **Observed inventory** (read-only discovery)  
Gate: **G1 Inventory** from `Resources/Documents/Research/WeRa_Hosting_Final_Research_and_Architecture.md` §12.2  
Authority: read-only investigation only; **no production change authorized by this file**  
Host alias: **Frank** = TRL4 lab machine  
Primary collector window: **2026-11-13** (UTC), refreshed during G1 write-up  
`last_verified_at`: **2026-11-13**

## 1. Scope and method

### In scope

- Live Odoo application stacks on Frank
- Domain → tunnel → origin → database → filestore mapping
- Versions, custom modules, multi-website/company layout
- Edge (Cloudflare Tunnel) configuration ownership and drift
- Residue (exited containers, spare DBs, import leftover websites)

### Out of scope

- Password/secret values (paths only)
- Filantropia production on other hosts (only Frank-side residue)
- Odoo Online Inteligente pilot DB (separate commercial path; not on Frank)
- Capacity sizing, RPO/RTO, commercial entitlements (G2–G4)
- Restore drills or migrations (G5–G6)

### Method

- SSH as `wera@wera-ss-pt-sn-1.tailfb390c.ts.net` (BatchMode)
- `docker ps` / `docker inspect` / `docker image inspect`
- `psql` via stack DB containers (metadata only)
- Local Host-header `curl` to loopback origins and public HTTPS probes
- File reads of compose/odoo.conf/cloudflared configs with secret redaction

### Evidence confidence

| Class | Confidence | Notes |
|-------|------------|-------|
| Container names, ports, image tags | High | Direct docker inspect |
| Website/company rows | High | Direct SQL |
| Public HTTPS 200 | High | External curl at inventory time |
| Compose/config on disk | High | File read |
| Historical ownership of import leftovers | Low | Inferred from names/domains only |
| Backup completeness | Not assessed | No backup system inventory in G1 |

---

## 2. Host profile (Frank)

| Field | Observed value |
|-------|----------------|
| Hostname | `wera-ss-pt-sn-1` |
| Tailscale DNS | `wera-ss-pt-sn-1.tailfb390c.ts.net` |
| Role | TRL4 lab + **live public website edge** |
| CPU | 4 cores (`nproc`) |
| RAM | ~15 GiB total (not the older 8 GiB class note alone) |
| Root FS `/` | ~93 GiB total, ~36% used at check |
| Data FS `/data` | ~96 GiB total, ~37% used at check |
| Operator SSH user (policy) | `wera` (not `wera-admin` for routine agent SSH) |
| Docker | Active; multiple City-of-Light + Odoo workloads colocated |

**Placement note (D05):** Frank is already a de facto production placement for multiple public brands. Research still treats capacity/recovery validation as conditional — G1 does not close G2/G5.

---

## 3. Tenant and workload identity table

Stable **tenant_id** values below are inventory keys (not yet provisioned in a management plane).

| tenant_id | Display name | Classification | Commercial boundary | Hosting unit today |
|-----------|--------------|----------------|---------------------|--------------------|
| `t-wera-global` | WeRa Global | Provider / umbrella brand site | WeRa | **Shared** `unit-wera-sites` |
| `t-fonseca-gardens` | Fonseca Gardens | **Unrelated client** | Client | **Shared** `unit-wera-sites` |
| `t-inteligente-site` | Inteligente (Human Center B2B site) | Provider consultancy site | Inteligente Razão | **Shared** `unit-wera-sites` |
| `t-inteligente-work` | Human Center (`inteligente.work`) | Provider site (secondary) | Inteligente | **Shared** `unit-wera-sites` (DB only; edge unclear) |
| `t-incity` | InvisibleCity / InCity | **Unrelated client** | Client (Vasco da Lama / Invisible City Tours) | **Dedicated** `unit-incity-site` |
| `t-filantropia` | FilantropiaSolar | Separate project | Filantropia | **Not live on Frank 8069**; tunnel residue only |
| `t-legacy-import-*` | WERA Capital, GL0RY, pallets, imported rows | Residue | Unknown / import | Inside `unit-wera-sites` DB |

### Alignment to research D01

| tenant_id | Separate DB | Separate Odoo runtime | Separate filestore | Separate release | D01 fit |
|-----------|-------------|----------------------|--------------------|------------------|---------|
| `t-incity` | Yes (`incity_site`) | Yes (`incity-site-odoo`) | Yes (volume `incity_site_odoo_data`) | Same image tag as WeRa; own compose | **Closest match** |
| `t-fonseca-gardens` | No | No | No | Shared | **Fail** |
| `t-wera-global` | No (shared with clients) | No | No | Shared | **Fail as isolated unit** |
| `t-inteligente-site` | No | No | No | Shared | **Fail as isolated unit** |
| `t-filantropia` | N/A on Frank live | N/A | N/A | N/A | **Absent / parked** |

---

## 4. Deployable units (technical)

### 4.1 `unit-wera-sites` — multi-website shared stack

| Field | Observed |
|-------|----------|
| Compose project path | `/data/wera-sites/compose/docker-compose.yml` |
| Compose project name | `wera-sites` |
| Odoo container | `wera-sites-odoo` |
| DB container | `wera-sites-db` |
| Odoo image | `filantropia-odoo:19.0` |
| Odoo image id | `sha256:204f9f00f120356b9f7ab83cca42f2bb8edd5550ceb7ee690c29dc78dcc8a155` |
| Odoo version string | `Odoo Server 19.0-20260908` |
| Postgres image | `postgres:16-alpine` |
| Postgres version | **16.15** |
| App database name | **`wera_sites`** (fixed in `odoo.conf`) |
| DB size | **~218 MB** (`pg_database_size`) |
| HTTP bind | **`127.0.0.1:8070` → container 8069** |
| Docker network | `wera-sites-net` (bridge) |
| Restart policy | `unless-stopped` (both services) |
| `odoo.conf` path | `/data/wera-sites/odoo.conf` → `/etc/odoo/odoo.conf:ro` |
| Addons path (host) | `/data/wera-sites/addons` → `/mnt/extra-addons:ro` |
| Filestore (host) | `/data/wera-sites/filestore` → `/var/lib/odoo` (**~595 MB** `du`) |
| PG data volume | `wera-sites_wera_sites_pg` |
| `list_db` | `False` |
| `proxy_mode` | `True` |
| `workers` | **`0`** (non multi-worker) |
| `max_cron_threads` | `1` |
| `db_name` | `wera_sites` |
| Secrets location | Plaintext in host `odoo.conf` + compose env (values **not** recorded here) |

#### Companies in `wera_sites`

| company_id | name | active |
|------------|------|--------|
| 1 | INTELIGENTE RAZÃO - UNIPESSOAL LDA | true |
| 2 | WeRa Capital Portugal | true |
| 3 | Fonseca Gardens | true |

#### Websites in `wera_sites`

| website_id | name | domain (as stored) | company_id | Maps to tenant_id | Public edge on Frank |
|------------|------|--------------------|------------|-------------------|----------------------|
| 1 | WERA Capital | `https://www.wera-capital.odoo.com` | (see live row) | `t-legacy-import-wera-capital` | No (odoo.com) |
| 2 | WeRa Global | `https://www.wera.global` | | `t-wera-global` | **Yes** → 8070 |
| 3 | GL0RY | `https://www.glory.odoo.com` | | `t-legacy-import-glory` | No |
| 4 | Imported Website | empty | | residue | No |
| 5 | Fonseca Gardens | `https://www.fonsecagardens.pt3/` | | `t-fonseca-gardens` | **Yes** → 8070 (see defect) |
| 6–9 | Pallet / Pallet 2 / Pallet 3 / pallet 3 | empty | | residue | No |
| 10 | Human Center | `https://www.inteligente.work` | | `t-inteligente-work` | **Not** in active Frank tunnel map |
| 11 | Human Center B2B | `https://www.inteligente.site` | | `t-inteligente-site` | **Yes** → 8070 |
| 12 | FilantropiaSolar | empty | | residue / cross-project | No dedicated edge |

**Defect (observed):** website_id **5** domain string ends with **`pt3/`** rather than `pt/`. Public site still returned HTTP 200 via tunnel `httpHostHeader: www.fonsecagardens.pt` at inventory time; DB domain field is inconsistent and should be corrected under change control.

#### Custom modules (installed)

| Technical name | Version | Path |
|----------------|---------|------|
| `wera_website` | 19.0.1.1.0 | `/data/wera-sites/addons/wera_website` |
| `wera_sites_branding` | 19.0.1.4.0 | `/data/wera-sites/addons/wera_sites_branding` |
| `wera_fonseca_site` | 19.0.1.1.0 | `/data/wera-sites/addons/wera_fonseca_site` |

#### Other notable installed apps (subset)

`crm`, `sales_team`, `website`, `website_crm`, `website_mail`, `website_partner`

#### Module state counts (`ir_module_module`)

| state | count |
|-------|------:|
| installed | 33 |
| uninstallable | 4 |
| uninstalled | 1525 |

Edition signal: **Community-style** runtime image with custom addons; no Enterprise edition claim verified in G1.

#### Website rewrites (active)

| website_id | active rewrite count |
|------------|---------------------:|
| 2 (WeRa Global) | 10 |
| 5 (Fonseca Gardens) | 1 |
| NULL (global) | **0** active |

Total rewrite rows: 12 (11 active with website_id set). **Good:** no active global (`website_id IS NULL`) rewrites at inventory time. Still validate path collisions per brand after module installs.

---

### 4.2 `unit-incity-site` — dedicated client-shaped stack

| Field | Observed |
|-------|----------|
| Project path | `/home/wera/incity-site/` |
| Compose path | `/home/wera/incity-site/compose/docker-compose.yml` |
| Odoo container | `incity-site-odoo` |
| DB container | `incity-site-db` |
| Odoo image | `filantropia-odoo:19.0` (same digest as WeRa unit) |
| Odoo version | `Odoo Server 19.0-20260908` |
| Postgres | `postgres:16-alpine`, server **16.15** |
| HTTP bind | **`127.0.0.1:8073` → 8069** |
| App DB (live) | **`incity_site`** (~43 MB) |
| Spare/ref DB | **`incity_ref`** (~35 MB) — placeholder website “My Website” |
| `odoo.conf` | `/home/wera/incity-site/odoo.conf` |
| Addons host path | `/home/wera/incity-site/addons` (ro mount) |
| Custom addon | `incity_community_shim` **19.0.1.0.0** |
| Filestore volume | Docker volume **`incity_site_odoo_data`** → `/var/lib/odoo` |
| PG volume | `incity-site_incity_site_pg` (compose name may appear as `incity_site_pg` in file) |
| Themes installed (subset) | `theme_aviato` 19.0.1.0.0, `theme_common` 19.0.1.1, plus website_* |
| Extra mounts | Asset stubs (ro) noted on inspect |
| Secrets | Plaintext in conf/compose on host (not recorded) |

#### Website in `incity_site`

| website_id | name | domain | tenant_id |
|------------|------|--------|-----------|
| (live row) | INVISIBLECITY.SITE | `https://www.invisiblecity.site` | `t-incity` |

---

### 4.3 Filantropia / port 8069 (non-live on Frank)

| Field | Observed |
|-------|----------|
| Loopback `127.0.0.1:8069` | **No listener** at inventory |
| Tunnel hostname | `odoo-frank.wera.global` → `http://127.0.0.1:8069` with `httpHostHeader: filantropiasolar.pt` |
| Historical containers | Exited Filantropia/Nextcloud-related Odoo containers present in `docker ps -a` |
| Volumes residue | `nextcloud-app_odoo_data`, `nextcloud-app_odoo_db_data` |
| Research narrative | Filantropia runs on **another machine** — Frank tunnel entry is **stale or standby** |

---

### 4.4 Staging / other compose on host (not primary public edge)

| Path | Note |
|------|------|
| `/data/city-of-light/compose/odoo-staging/docker-compose.yml` | City staging reference; not the public multi-site edge |
| Shared image name `filantropia-odoo:19.0` | Build lineage shared across units — release independence is organizational, not automatic |

---

## 5. Edge inventory (Cloudflare Tunnel)

### 5.1 Runtime edge

| Field | Observed |
|-------|----------|
| Container | `filantropia-cloudflared-frank` |
| Image | `cloudflare/cloudflared:2025.8.1` |
| Compose | `/home/wera-admin/cloudflared-frank/docker-compose.yml` |
| Config (live mount) | `/home/wera-admin/cloudflared-frank/config.yml` |
| Network mode | `host` |
| Restart | `unless-stopped` |
| Tunnel UUID | `1264ee64-e380-40d2-991e-6b76dfe55960` |
| Credentials file | Present beside compose (path only; no secret in repo) |
| Protocol | http2, edge-ip-version 4, ha-connections 2 |
| Default catch-all | `http_status:503` (fail closed) |

### 5.2 Ingress map (live config)

| Public hostname | Origin | Forced Host header | tenant_id / unit |
|-----------------|--------|--------------------|------------------|
| `odoo-frank.wera.global` | `http://127.0.0.1:8069` | `filantropiasolar.pt` | `t-filantropia` (**dead origin**) |
| `www.invisiblecity.site` | `http://127.0.0.1:8073` | `www.invisiblecity.site` | `t-incity` / `unit-incity-site` |
| `invisiblecity.site` | 8073 | `www.invisiblecity.site` | `t-incity` |
| `invisiblecity.wera.global` | 8073 | `www.invisiblecity.site` | `t-incity` alias |
| `www.invisiblecity.wera.global` | 8073 | `www.invisiblecity.site` | `t-incity` alias |
| `www.wera.global` | `http://127.0.0.1:8070` | `www.wera.global` | `t-wera-global` / shared unit |
| `wera.global` | 8070 | `www.wera.global` | `t-wera-global` |
| `www.inteligente.site` | 8070 | `www.inteligente.site` | `t-inteligente-site` |
| `inteligente.site` | 8070 | `www.inteligente.site` | `t-inteligente-site` |
| `inteligente.wera.global` | 8070 | `www.inteligente.site` | alias |
| `www.fonsecagardens.pt` | 8070 | `www.fonsecagardens.pt` | `t-fonseca-gardens` |
| `fonsecagardens.pt` | 8070 | `www.fonsecagardens.pt` | `t-fonseca-gardens` |
| `fonseca.wera.global` | 8070 | `www.fonsecagardens.pt` | alias |
| `gardens.wera.global` | 8070 | `www.fonsecagardens.pt` | alias |

**Not mapped on live Frank tunnel (but present in DB):** `inteligente.work` / `www.inteligente.work`.

### 5.3 Config drift

| File | SHA-256 | Lines | Role |
|------|---------|------:|------|
| `/home/wera-admin/cloudflared-frank/config.yml` | `41eb27823e60a3780103d9cf43d3b2de3432b7e953d6408c60ba0cafdaa0e228` | 91 | **Canonical live** (includes InCity) |
| `/data/wera-sites/cloudflared/config.yml` | `8c79c13dbffed24ce4976a6775c5fc92ed7f3df491c51a53b3217fd229502dea` | 52 | Partial twin (no InCity); **do not apply blindly** |

Both reference the **same tunnel UUID**. Operator risk: editing the wrong file or restarting a second cloudflared with the partial config.

### 5.4 Probe results at inventory time

**Loopback Host probes**

| Origin | Host | HTTP |
|--------|------|------|
| 8070 | `wera.global`, `www.wera.global`, `fonsecagardens.pt`, `www.fonsecagardens.pt`, `inteligente.site`, `www.inteligente.site` | **200** |
| 8070 | `invisiblecity.site` | 303 (wrong unit; expected) |
| 8073 | `www.invisiblecity.site`, `incity.site` | **200** |
| 8069 | bare | **unreachable** |

**Public HTTPS**

| URL | HTTP |
|-----|------|
| `https://wera.global/` | 200 |
| `https://www.fonsecagardens.pt/` | 200 |
| `https://inteligente.site/` | 200 |
| `https://www.invisiblecity.site/` | 200 |

---

## 6. Domain → full chain matrix (canonical G1 output)

| Domain / hostname | DNS/edge | Origin | Runtime | Database | Filestore | Primary owner (operational) | tenant_id |
|-------------------|----------|--------|---------|----------|-----------|-----------------------------|-----------|
| `wera.global` / `www.wera.global` | CF tunnel live | 127.0.0.1:8070 | `wera-sites-odoo` | `wera_sites` | `/data/wera-sites/filestore` | WeRa / platform | `t-wera-global` |
| `fonsecagardens.pt` / `www` | CF tunnel live | 8070 | same | same | same | Client ops via provider | `t-fonseca-gardens` |
| `inteligente.site` / `www` | CF tunnel live | 8070 | same | same | same | Inteligente Razão | `t-inteligente-site` |
| `inteligente.wera.global` | CF tunnel live | 8070 | same | same | same | Inteligente | `t-inteligente-site` |
| `fonseca.wera.global` / `gardens.wera.global` | CF tunnel live | 8070 | same | same | same | Fonseca via provider | `t-fonseca-gardens` |
| `invisiblecity.site` / `www` | CF tunnel live | 127.0.0.1:8073 | `incity-site-odoo` | `incity_site` | vol `incity_site_odoo_data` | InCity client + provider | `t-incity` |
| `invisiblecity.wera.global` / `www` | CF tunnel live | 8073 | same | same | same | InCity alias | `t-incity` |
| `inteligente.work` / `www` | **No Frank tunnel route found** | n/a on Frank edge | would be 8070 if routed | `wera_sites` website_id 10 | shared | Inteligente | `t-inteligente-work` |
| `odoo-frank.wera.global` | CF tunnel live | **8069 dead** | none | n/a | n/a | Filantropia residue | `t-filantropia` |
| `*.odoo.com` website rows | External Odoo Online-style domains in DB only | n/a | shared DB metadata | `wera_sites` | shared | cleanup candidates | legacy |

---

## 7. Dependency and coupling register

| Dependency | Couples | Impact |
|------------|---------|--------|
| Single DB `wera_sites` | WeRa + Fonseca + Inteligente (+ leftovers) | Shared backup/restore/upgrade/schema; multi-company record sharing risk (E02) |
| Single runtime `wera-sites-odoo` | Same brands | One restart/release affects all three public brands on 8070 |
| Shared image `filantropia-odoo:19.0` | WeRa unit + InCity unit | Image rebuild/tag move can affect both; compose pins tag not digest in file |
| Single tunnel UUID + one cloudflared | All public hostnames | Edge failure is multi-tenant; config edit is high blast radius |
| Host Frank resources | City-of-Light + Odoo + tunnel | Memory/disk pressure is shared; Nextcloud issues can contend |
| Custom addons on shared unit | Brand modules coexist | Module `-i/-u` can rewrite menus/homepages across websites |
| Dead 8069 route | Filantropia probe hostname | Public 5xx/timeout risk for that hostname only |

---

## 8. Security and production-control checklist (observed only)

| Control (from research / E01 spirit) | Status |
|--------------------------------------|--------|
| Loopback-only Odoo HTTP | **Pass** (8070, 8073) |
| Public DB port closed | **Pass** (no host 5432 listener observed) |
| `list_db = False` | **Pass** (WeRa conf) |
| `proxy_mode = True` | **Pass** (WeRa conf) |
| Unknown host fail-closed at tunnel | **Pass** (503 default) |
| Separate client filestore for InCity | **Pass** |
| Separate client filestore for Fonseca | **Fail** (shared) |
| Multi-worker production settings | **Fail / weak** (`workers = 0`) |
| Secrets not in git | **Pass for this repo artifact**; host files still plaintext |
| Canonical single tunnel config | **Fail** (two divergent files) |
| Live origin health for all tunnel routes | **Fail** (8069) |
| Public DB manager disabled | Likely via `list_db`; full manager posture not penetration-tested in G1 |

---

## 9. Gaps vs research baseline (for G2+ planning)

| Research item | Inventory conclusion |
|---------------|----------------------|
| D01 separate client units | **InCity only**; Fonseca/Inteligente/WeRa share one unit |
| D02 federated management plane | **Not present** (SSH + files) |
| D03 containers | **Present** |
| D04 per-client PostgreSQL | InCity yes; shared unit is one PG service multi-brand |
| D05 Frank conditional | **Already serving production HTTP** — validation still open |
| R01 cross-tenant isolation | Application-layer website separation only inside `wera_sites`; not DB-level for Fonseca |
| R02–R04 independent lifecycle | **Not met** for brands on 8070 |
| G1 complete? | **Yes for Frank live Odoo edge** with listed unknowns |
| G2 parameters (RPO/RTO/budget) | **Not collected** |
| G3 tooling selection | **Not done** |
| G4 commercial/Enterprise seats | **Not done** (Community signal only) |
| G5 restore proof | **Not done** |
| G6 change plan | **Not done** |

---

## 10. Open questions (owner / next discovery)

1. Is Fonseca contractually an **unrelated hosting client** requiring D01 split, or an accepted temporary shared-DB exception?
2. Should `inteligente.site` remain on the shared unit as **provider workload**, or become its own unit before client scale-out?
3. Where does **Filantropia** actually run now, and should `odoo-frank.wera.global` be removed or retargeted?
4. Is `inteligente.work` supposed to be public on Frank, elsewhere, or retired?
5. What is the **source of truth** git repo for `/data/wera-sites/addons` and InCity addons (branch/commit pin)?
6. Backup tool, schedule, off-host retention, and last successful restore date?
7. Who holds Cloudflare tunnel token/account ownership and DNS change authority per domain?
8. Odoo Online Inteligente pilot DB relationship to Frank `wera_sites` (must not be conflated)?

---

## 11. Recommended next gates (not authorized by this file)

1. **Owner decisions** on questions §10 (feeds G2 + exception register vs D01).
2. **Operational hygiene change plan** (separate approval): single cloudflared config source; fix/remove 8069 route; correct Fonseca domain `pt3` typo; document `inteligente.work`.
3. **G5 sample:** isolated backup of `incity_site` + filestore restore rehearsal (lowest coupling client unit).
4. **Design delta:** options to split `t-fonseca-gardens` (and optionally Inteligente) out of `wera_sites` with cutover/rollback — only after G2 parameters.

---

## 12. Portable path index (no secrets)

```
Frank host: wera-ss-pt-sn-1 / wera-ss-pt-sn-1.tailfb390c.ts.net
/data/wera-sites/compose/docker-compose.yml
/data/wera-sites/odoo.conf
/data/wera-sites/addons/{wera_website,wera_sites_branding,wera_fonseca_site}
/data/wera-sites/filestore
/data/wera-sites/cloudflared/config.yml          # partial; not canonical
/home/wera/incity-site/compose/docker-compose.yml
/home/wera/incity-site/odoo.conf
/home/wera/incity-site/addons/incity_community_shim
/home/wera-admin/cloudflared-frank/docker-compose.yml
/home/wera-admin/cloudflared-frank/config.yml    # canonical live edge
/home/wera-admin/cloudflared-frank/credentials.json  # secret material; do not copy to git
```

Research baseline:  
`ProductionBase/Inteligente/Resources/Documents/Research/WeRa_Hosting_Final_Research_and_Architecture.md`

---

## 13. Change log

| Date (UTC) | Event |
|------------|-------|
| 2026-11-13 | Initial G1 inventory written from live Frank read-only discovery |
| 2026-11-14 | Architecture baseline shifted to shared-platform **v3**; see `ops/v3-shared-platform-baseline-g1-delta-2026-11-14.md`. v2 separate-stack “D01 fail” framing is historical; G1 facts remain valid. |
