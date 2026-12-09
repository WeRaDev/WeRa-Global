#!/usr/bin/env bash
# Paired DB+filestore backup for unit-wera-sites (RPO 24h target).
# Runs as wera; no secrets printed.
set -euo pipefail
TS=$(date -u +%Y%m%dT%H%M%SZ)
ROOT=/home/wera/backups/wera-sites
BK="$ROOT/$TS"
LOG=/home/wera/backups/logs/wera-sites-backup.log
KEEP_DAYS=7
mkdir -p "$BK" "$(dirname "$LOG")"
exec >>"$LOG" 2>&1
echo "==== START $TS ===="
docker image inspect filantropia-odoo:19.0 --format "{{.Id}}" >"$BK/image-id.txt" || true
docker exec wera-sites-odoo bash -lc "odoo --version 2>/dev/null || true" >"$BK/odoo-version.txt" || true
cp -a /data/wera-sites/compose/docker-compose.yml "$BK/docker-compose.yml" 2>/dev/null || true
sed -E "s/^(admin_passwd|db_password).*/\\1 = ***REDACTED*/" /data/wera-sites/odoo.conf >"$BK/odoo.conf.redacted" 2>/dev/null || true

docker exec wera-sites-db pg_dump -U odoo -d wera_sites -Fc -f /tmp/wera_sites.dump
docker cp wera-sites-db:/tmp/wera_sites.dump "$BK/wera_sites.dump"
docker exec wera-sites-db rm -f /tmp/wera_sites.dump

docker run --rm \
  -v /data/wera-sites/filestore:/var/lib/odoo:ro \
  -v "$BK":/out \
  alpine:3.20 \
  tar -C /var/lib/odoo -czf /out/filestore.tar.gz .

sha256sum "$BK/wera_sites.dump" "$BK/filestore.tar.gz" | tee "$BK/SHA256SUMS"
python3 - << PY
import json, pathlib, datetime
bk = pathlib.Path("$BK")
manifest = {
  "captured_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
  "host": "wera-ss-pt-sn-1",
  "unit": "unit-wera-sites",
  "database": "wera_sites",
  "artifacts": sorted(p.name for p in bk.iterdir() if p.is_file()),
  "rpo_target_hours": 24,
  "retention_days": $KEEP_DAYS,
}
(bk / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(manifest)
PY
# retention: delete dated dirs older than KEEP_DAYS (not edge-hygiene)
find "$ROOT" -mindepth 1 -maxdepth 1 -type d -name "20*" -mtime +$KEEP_DAYS -print -exec rm -rf {} +
echo "==== END $TS size=$(du -sh "$BK" | awk "{print \$1}") ===="
# age marker for monitoring
echo "$TS" > "$ROOT/LATEST"
