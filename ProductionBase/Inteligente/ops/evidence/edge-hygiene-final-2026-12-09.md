# Edge hygiene final — 2026-12-09

Authority: Owner request to perform sudo-required edge hygiene and document final configuration.  
Elevation used: **Docker root mount** (`wera` ∈ `docker` group). Passwordless `sudo` remains unavailable; live canonical tunnel file was **not** rewritten.

## 1. Actions performed

| Step | Action | Result |
|------|--------|--------|
| E1 | Confirm SoT | `/home/wera-admin/cloudflared-frank/config.yml` + container `filantropia-cloudflared-frank` |
| E2 | Rename stale twin | `/data/wera-sites/cloudflared/config.yml` → `config.yml.stale-20261209T153836Z` |
| E2b | Pointer file | `/data/wera-sites/cloudflared/README.STALE.txt` written |
| E3 | Remove `odoo-frank`→8069 | **Skipped intentionally** — `filantropia-odoo` healthy on `127.0.0.1:8069`; public `odoo-frank.wera.global` **200** |
| E4 | Fonseca domain | website id 5 = `https://www.fonsecagardens.pt` |
| E5 | Public probes | All checked URLs **200** pre and post |
| E6 | Evidence | Host `/home/wera/backups/wera-sites/edge-hygiene-final-20261209T153836Z/` + this doc + `ops/evidence/edge-hygiene-final-20261209T153836Z/` |

**Not done:** No change to live `cloudflared` ingress YAML; no container recreate required for stale-twin rename (live tunnel does not mount that path).

## 2. Stale twin directory (after)

```
/data/wera-sites/cloudflared/
  README.STALE.txt
  config.yml.stale-20261209T153836Z   # former partial twin (sha256 was 8c79c13d…)
```

`config.yml` **absent** in that directory (operators must not point cloudflared here).

## 3. Canonical live configuration

| Field | Value |
|-------|--------|
| Path | `/home/wera-admin/cloudflared-frank/config.yml` |
| SHA-256 | `43c8e59e65af352aa85bc3734e41a8ee446ef1f7ccb3cde5cf12f3a9ed870f7c` |
| Credentials | `./credentials.json` (path only; not copied to git) |
| Compose | `/home/wera-admin/cloudflared-frank/docker-compose.yml` |
| Container | `filantropia-cloudflared-frank` |
| Restart | `unless-stopped` |
| Status (check) | running |

### Ingress map (final)

| Public hostname | Origin service |
|-----------------|----------------|
| `odoo-frank.wera.global` | `http://127.0.0.1:8069` (`httpHostHeader: filantropiasolar.pt`) |
| `www.invisiblecity.site` | `http://127.0.0.1:8073` |
| `invisiblecity.site` | `http://127.0.0.1:8073` |
| `invisiblecity.wera.global` | `http://127.0.0.1:8073` |
| `www.invisiblecity.wera.global` | `http://127.0.0.1:8073` |
| `www.wera.global` | `http://127.0.0.1:8070` |
| `wera.global` | `http://127.0.0.1:8070` |
| `www.inteligente.site` | `http://127.0.0.1:8070` |
| `inteligente.site` | `http://127.0.0.1:8070` |
| `www.fonsecagardens.pt` | `http://127.0.0.1:8070` |
| `fonsecagardens.pt` | `http://127.0.0.1:8070` |
| `inteligente.wera.global` | `http://127.0.0.1:8070` |
| `fonseca.wera.global` | `http://127.0.0.1:8070` |
| `gardens.wera.global` | `http://127.0.0.1:8070` |
| `incity-staging.wera.global` | `http://127.0.0.1:8074` |
| default | `http_status:503` |

### Origin listeners (loopback)

| Port | Role (containers) |
|------|-------------------|
| `127.0.0.1:8069` | `filantropia-odoo` |
| `127.0.0.1:8070` | `wera-sites-odoo` (shared multi-site) |
| `127.0.0.1:8073` | `incity-site-odoo` |
| `127.0.0.1:8074` | `incity-site-odoo-staging` |

## 4. Probe results (pre = post)

| URL | HTTP |
|-----|------|
| `https://wera.global/` | 200 |
| `https://www.fonsecagardens.pt/` | 200 |
| `https://inteligente.site/` | 200 |
| `https://www.invisiblecity.site/` | 200 |
| `https://odoo-frank.wera.global/` | 200 |
| `https://incity-staging.wera.global/` | 200 |

## 5. Policy notes

- **HC-029** stale-twin drift: **closed** for “two competing config.yml paths.”
- Nov 17 proposal to delete `odoo-frank` route: **superseded** while Filantropia runs on Frank 8069.
- Canonical config remains root-owned under `wera-admin` home; future ingress edits still need root/docker elevation and OD-9 change record.
- Stale twin pre-hash (for forensics): `8c79c13dbffed24ce4976a6775c5fc92ed7f3df491c51a53b3217fd229502dea`.

## 6. Artifact locations

| Location | Contents |
|----------|----------|
| Frank | `/home/wera/backups/wera-sites/edge-hygiene-final-20261209T153836Z/` |
| Repo | `ops/evidence/edge-hygiene-final-20261209T153836Z/` (selected copies) |
| This summary | `ops/evidence/edge-hygiene-final-2026-12-09.md` |
