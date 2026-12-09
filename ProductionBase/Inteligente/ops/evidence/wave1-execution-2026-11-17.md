# Wave-1 execution evidence — 2026-11-17

Authority: Owner confirmed OD file 2026-11-17 and directed proceed (backup + isolated restore + edge hygiene).  
**No** restore-over-live. **No** residue website deletion. **No** production ACL user changes.

## 1. Owner decisions

| Item | Result |
|------|--------|
| File | `ops/owner-decisions-wave1-2026-11-14.md` status **CONFIRMED** |
| InCity | `EX-2026-11-INCITY-SEPARATE-UNIT`, review by **2026-12-17** |
| RPO | **24h** (option A); SLA only after daily job proven |
| RTO | **&lt; 8h best-effort** (option A) |
| Approvers OD-9…12 | Owner (Mike); destructive needs `CONFIRM DESTRUCTIVE` |

## 2. Paired backup capture (OD-11)

| Field | Value |
|-------|--------|
| Host path | `/home/wera/backups/wera-sites/20261117T164359Z/` |
| Started (UTC) | 2026-11-17T16:43:59Z |
| Completed (UTC) | ~2026-11-17T16:46:04Z |
| `wera_sites.dump` | ~48 MiB (pg_dump `-Fc`); dump ~22s |
| `filestore.tar.gz` | ~211 MiB (docker alpine tar; host tar hit permission denied on sessions/addons) |
| Bundle size | ~258 MiB |
| Odoo | `Odoo Server 19.0-20260908` |
| Image | `sha256:204f9f00f120356b9f7ab83cca42f2bb8edd5550ceb7ee690c29dc78dcc8a155` |
| SHA256 dump | `93432eb01132ae018a0bcf625f75eefbb4ae42b1229ca79f46d97e8872b2828b` |
| SHA256 filestore | `e9cb1768557facccb9314581cd4ddee73029dc747beb5df7b048b0743af41285` |
| Off-host metadata | Copied to `ops/evidence/20261117T164359Z/` (manifest, hashes, redacted conf — **not** full dump/filestore blobs) |

**RPO note:** Authoritative pair currently lives on Frank under `/home/wera/backups/`. Same physical host as prod is **not** full off-host durability. Next step: copy dump+filestore to a second machine or object storage; then schedule daily job.

**Backup gate (for OD-12):** **Partial pass** — paired capture + hashes exist; automated daily + true off-host still open.

## 3. Isolated restore rehearsal (OD-11)

| Field | Value |
|-------|--------|
| Target | `/home/wera/wera-sites-restore-drill/` compose project |
| Ports | `127.0.0.1:8071` only (live remains `8070`) |
| DB restore | `pg_restore` into new volume `wera_sites_drill_pg`; `restore_ec=0` |
| Neutralize | crons deactivated (`UPDATE 84`); mail servers deleted (0 rows); payment/web.base.url SQL had quoting issues — **incomplete neutralize** |
| Duration | **~614 s (~10.2 min)** wall clock for this run (from drill restart segment; under OD-5 8h) |
| Drill Host probes | `www.wera.global` / `fonsecagardens.pt` / `inteligente.site` → **200** on `:8071` |
| Login page | **200** on `:8071/web/login` |
| Live after drill | `:8070` Host probes **200**; public HTTPS **200** for three brands |
| Destructive live overwrite | **Not performed** |

**RTO evidence:** First measured full restore path **≪ 8h** (~10 minutes app-level). Treat as one data point; production incident may add decision time, DNS, host failure.

**Drill left running** on Frank (`wera-sites-drill-*`) consuming RAM — stop when no longer needed:

```bash
ssh wera@wera-ss-pt-sn-1.tailfb390c.ts.net \
  'cd /home/wera/wera-sites-restore-drill/compose && docker compose down'
# optional: docker volume rm wera-sites-restore-drill_wera_sites_drill_pg
```

## 4. Edge hygiene (OD-9) — **partial**

| Step | Result |
|------|--------|
| E1 SoT path | Confirmed live mount: `/home/wera-admin/cloudflared-frank/config.yml` |
| Pre hash (live) | `41eb27823e60a3780103d9cf43d3b2de3432b7e953d6408c60ba0cafdaa0e228` |
| E2 Stale twin rename | **FAILED** — `wera` cannot `mv` `/data/wera-sites/cloudflared/config.yml` (permission); sudo needs TTY password |
| E3 Remove `odoo-frank`→8069 | **FAILED** write — config owned under `wera-admin`; sudo password required |
| Proposed config staged | `/home/wera/backups/wera-sites/edge-hygiene-20261117T165847Z/config.yml.proposed-no-odoo-frank` |
| E4 Fonseca domain | **OK** — website id 5 = `https://www.fonsecagardens.pt` |
| E5 Public probes | Pre/post: wera, fonseca, inteligente, invisiblecity → **200** |
| Cloudflared recreate | **Done** (`force-recreate`); `restart=unless-stopped`; **config unchanged** so recreate alone is no-op for routing |
| `odoo-frank.wera.global` | Still **502** (dead 8069 origin) — expected until route removed or origin restored |

### Owner sudo apply (remaining edge)

```bash
# as user who can sudo without agent
TS=20261117T165847Z
EV=/home/wera/backups/wera-sites/edge-hygiene-$TS
sudo cp -a /home/wera-admin/cloudflared-frank/config.yml \
  /home/wera-admin/cloudflared-frank/config.yml.bak-$TS
sudo cp "$EV/config.yml.proposed-no-odoo-frank" \
  /home/wera-admin/cloudflared-frank/config.yml
sudo mv /data/wera-sites/cloudflared/config.yml \
  /data/wera-sites/cloudflared/config.yml.stale-$TS
echo 'NON-LIVE. Canonical: /home/wera-admin/cloudflared-frank/config.yml' | \
  sudo tee /data/wera-sites/cloudflared/README.STALE.txt
cd /home/wera-admin/cloudflared-frank && sudo docker compose up -d --force-recreate
# re-probe publics + expect odoo-frank 404/1033/530 class not 502-to-dead-origin preference
```

## 5. Explicitly not done

- Production ACL / least-privilege client operators (OD-10) — needs separate change after copy tests T1–T12
- Confidentiality test suite on drill users
- Daily backup cron + true off-host replication
- Residue website deletion (OD-12)
- Restore-over-live
- Stopping drill stack (left up for inspection)

## 6. HC status suggestion

| ID | Status |
|----|--------|
| HC-030 | **Done** (ODs confirmed) |
| HC-031 | Design done; backup+restore **evidence partial**; confidentiality tests still open |
| HC-029 / HC-032 edge | **Blocked on sudo** for config write; probes green; staged fix ready |
| HC-032 backup/restore | **Backup + isolated restore done**; off-host copy of blobs recommended |

## 7. Live safety check (end of session)

| Check | Result |
|-------|--------|
| `wera-sites-odoo` :8070 | Up; Host 200 |
| Public HTTPS brands | 200 |
| Drill :8071 | Up; Host 200 |
| Tunnel container | Running unless-stopped |
