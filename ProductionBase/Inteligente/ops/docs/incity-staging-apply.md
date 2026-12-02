# InCity staging (public access)

## Public URL
**https://incity-staging.wera.global**

Login: https://incity-staging.wera.global/web/login?db=incity_site_staging

> Use the **hyphen** hostname. `incity.staging.wera.global` is **not** usable on free Cloudflare Universal SSL (`*.wera.global` covers one label only, not `a.b.wera.global`).

## Layout on Frank

| Role | DB | Container | Bind | Public |
|------|-----|-----------|------|--------|
| Production | `incity_site` | `incity-site-odoo` | `127.0.0.1:8073` | https://www.invisiblecity.site/ |
| Staging | `incity_site_staging` | `incity-site-odoo-staging` | `127.0.0.1:8074` | https://incity-staging.wera.global |

Tunnel: Frank `filantropia-cloudflared-frank`  
Config: `/home/wera-admin/cloudflared-frank/config.yml`  
DNS: CNAME `incity-staging` → `1264ee64-….cfargotunnel.com` (proxied)

## Start / stop staging Odoo

```bash
cd /home/wera/incity-site/compose
docker compose -f docker-compose.yml -f docker-compose.staging.yml up -d odoo-staging
docker compose -f docker-compose.yml -f docker-compose.staging.yml stop odoo-staging
```

## Apply test flow

1. Open staging backend at the public URL above.
2. Content Matrix dry-run / execute **on staging only**.
3. Visual check Home (header/footer/H1).
4. Verify run against staging `base_url`.
5. Then production.

## Refresh staging DB from prod

See host `/home/wera/incity-site/ops-docs/STAGING.md`. After every DB clone:

1. **Filestore sync** (staging DB expects `filestore/incity_site_staging/`; a bare clone leaves it empty and breaks images):

```bash
docker exec -u root incity-site-odoo bash -c \
  'rm -rf /var/lib/odoo/filestore/incity_site_staging && \
   cp -al /var/lib/odoo/filestore/incity_site /var/lib/odoo/filestore/incity_site_staging && \
   chown -R odoo:odoo /var/lib/odoo/filestore/incity_site_staging'
# if cp -al fails (cross-device): use cp -a
```

2. **Asset stubs**: `docker-compose.staging.yml` must mount the same `../asset-stubs/...` paths as production. Without them, Odoo serves an ~851-byte error CSS (`Could not get content for website/.../000.scss`) and the site looks unstyled.

3. Re-set `web.base.url` / website domain / matrix `base_url` to `https://incity-staging.wera.global`.

4. Clear compiled assets and hit Home so bundles rebuild. Expect `web.assets_frontend.min.css` **~800KB+** (prod ~900KB), not ~851 bytes.

```bash
docker exec -i incity-site-odoo-staging odoo shell -c /etc/odoo/odoo.conf -d incity_site_staging --no-http <<'PY'
Att=env["ir.attachment"].sudo()
Att.search(["|",("url","ilike","/web/assets/"),("name","ilike","assets_")]).unlink()
env.cr.commit()
PY
curl -sL "http://127.0.0.1:8074/?db=incity_site_staging" >/dev/null
```
