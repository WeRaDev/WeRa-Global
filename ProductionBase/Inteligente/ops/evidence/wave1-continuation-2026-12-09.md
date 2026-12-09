# Wave-1 continuation evidence — 2026-12-09

Authority: Owner “proceed with next” after Nov 17 OD confirmation and partial Phase 3–4.  
**No** restore-over-live. **No** residue deletion. **No** production ACL user creation this session (memory-tight host; tests documented as baseline + playbook).

## 1. Current Frank inventory delta (since 2026-11-17)

| Item | Nov 17 | Dec 9 |
|------|--------|-------|
| Restore drill stack | Left running / later exited | **Removed** (`docker compose down` + containers cleaned) |
| `filantropia-odoo` on `:8069` | Dead (odoo-frank 502) | **Up healthy** → public `odoo-frank.wera.global` **200** |
| Tunnel config | Hash `41eb2782…` (Nov 12 era) | Updated **2026-11-26** (InCity staging hostnames); still includes `odoo-frank`→8069 |
| Stale twin `/data/wera-sites/cloudflared/config.yml` | Still present (root) | **Still present** (sudo still required to rename) |
| Passwordless sudo | No | **No** (`sudo -n` fails) |
| Free RAM | ~3 GiB class earlier | ~2.7 GiB available; `col-llama-cpp` ~8 GiB |
| Public brands | 200 | **200** (wera, fonseca, inteligente, invisiblecity) |
| InCity | 8073 | 8073 + **staging 8074** + tunnel `incity-staging.wera.global` |
| OD-2 InCity exception review | Due 2026-12-17 | **8 days remaining** |

### Edge recommendation update

**Do not remove `odoo-frank`→8069 while Filantropia is live on Frank.**  
Nov 17 staged file `config.yml.proposed-no-odoo-frank` is **obsolete as a must-apply**. Keep route; still rename/disable the **stale twin** config under `/data/wera-sites/cloudflared/` when sudo is available so operators do not apply a partial config.

Owner sudo (stale twin only):

```bash
TS=$(date -u +%Y%m%dT%H%M%SZ)
sudo mv /data/wera-sites/cloudflared/config.yml \
  /data/wera-sites/cloudflared/config.yml.stale-$TS
echo 'NON-LIVE. Canonical: /home/wera-admin/cloudflared-frank/config.yml' | \
  sudo tee /data/wera-sites/cloudflared/README.STALE.txt
```

## 2. RPO automation (OD-4)

| Field | Value |
|-------|--------|
| Script (host) | `/home/wera/bin/wera-sites-backup.sh` |
| Repo copy | `ops/scripts/wera-sites-backup.sh` |
| Cron | `30 2 * * * /home/wera/bin/wera-sites-backup.sh` (user `wera`) |
| First automated run | **20261209T153121Z** `backup_ec=0` |
| Artifacts | dump 48M + filestore 211M + SHA256 + manifest |
| SHA256 dump | `5be2761a16d3c95daed9812e19d81fe9294590d89ae1ce523bfcbdac64c05a8a` |
| SHA256 filestore | `e1c3bd15852a36fba40254d3d61a238bfa2f06c45342cdb252f46e271f9fd8c5` |
| Retention | 7 days (`find … -mtime +7` on `20*` dirs) |
| Log | `/home/wera/backups/logs/wera-sites-backup.log` |
| Off-host metadata | `ops/evidence/20261209T153121Z/` |

**Still open for full OD-4 operational claim**

- True **off-host** blob copy (second machine / object storage). Blobs remain on Frank `/home`.
- Alert if `LATEST` age &gt; 24h (not wired).
- Nov 17 backup dir was removed by retention after successful Dec 9 run (expected).

## 3. Confidentiality baseline (read-only) — **not T1–T12 pass**

### 3.1 Users (active)

| Login | Internal | company_id | Allowed companies | Groups highlight |
|-------|----------|------------|-------------------|------------------|
| `marketing.fransis@gmail.com` | yes | 1 | **1,2,3** | Access Rights, Administrator, Multi Companies, Website Editor… |
| portal users (3) | no | 1 | 1 | portal |
| `public-user@company-3.com` | no | 3 | 3 | public |
| `public` | no | 1 | 1,2,3 | public multi-company |

**No** least-privilege Fonseca or Inteligente **internal** client operator exists.  
**T1–T12 cannot pass** until OD-10 creates scoped test/prod operators (preferably on a memory-safe drill host first).

### 3.2 Data sharing signals

| Model | Finding | Risk |
|-------|---------|------|
| `res_partner` | 37 total; **34 company_id NULL**; **0** on company 3 | High cross-company visibility for internal users with multi-company |
| `crm_lead` | c1=10, c3=1, null=2 | Partial company tagging |
| `website_page` | 77 pages; 8 with `website_id` NULL; brand pages mostly scoped | Website layer OK-ish; null pages need review |
| Partner company rule | `company_id parent_of company_ids` **OR company_id False** | **NULL company partners readable across companies** |
| CRM multi-company rule | `company_id in company_ids + [False]` | Null-company leads visible to all company users |
| CRM “All Leads” rule | `(1,'=',1)` present | Depends which groups get it — admin path is wide open |

### 3.3 T1–T12 status matrix

| Test | Status 2026-12-09 | Notes |
|------|-------------------|--------|
| T1–T6, T9–T12 (client op ACL) | **BLOCKED** | No scoped internal users; full UI suite deferred (host RAM ~2.7 GiB free with llama) |
| T7–T8 (public form company) | **NOT RUN** | Needs form post + observation; optional next with synthetic lead |
| Baseline governance | **FAIL / open** | Single full admin; partner nulls; no client ops |

**Next for T suite (when RAM allows or llama stopped temporarily)**

1. Recreate neutralized drill on `:8071` with mem limits.  
2. Create `test_fonseca_op` / `test_inteligente_op` on drill only.  
3. Run design-package T1–T12; file evidence.  
4. Only then OD-10 production operators.

## 4. OD-2 InCity exception — mid-review (due 2026-12-17)

| Field | Status |
|-------|--------|
| Exception | `EX-2026-11-INCITY-SEPARATE-UNIT` still appropriate |
| Live unit | `incity-site-odoo` `:8073` up 5d |
| Extra | **Staging** `incity-site-odoo-staging` `:8074` + tunnel `incity-staging.wera.global` |
| Merge into `wera_sites`? | **Not recommended** before confidentiality gates on shared core |
| Review action by 2026-12-17 | Confirm extend exception 90 days **or** charter merge project after T-suite |

## 5. Host safety end of session

| Check | Result |
|-------|--------|
| Public HTTPS core brands | 200 |
| Filantropia local+public via 8069/odoo-frank | 200 |
| Drill stack | Cleaned down |
| Daily backup cron | Installed + proven once |
| Live Odoo ACL users | Unchanged |

## 6. Suggested next owner actions

1. **Sudo:** rename stale cloudflared twin only (see §1).  
2. **Off-host:** copy `/home/wera/backups/wera-sites/$(cat LATEST)/{wera_sites.dump,filestore.tar.gz}` to a second machine.  
3. **Optional:** free ~3–4 GiB (pause llama) and authorize drill T1–T12.  
4. **By 2026-12-17:** sign OD-2 extend/merge decision.  
