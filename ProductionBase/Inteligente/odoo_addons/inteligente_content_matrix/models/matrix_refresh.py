# -*- coding: utf-8 -*-
"""Refresh copywriting.section.content_current from live public HTML."""
from __future__ import annotations

import logging
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from odoo.addons.inteligente_content_matrix.models.apply_engine import (
    _is_element,
    _local_tag,
    filter_scope,
    find_by_dom_id,
    parse_arch,
)
from odoo.addons.inteligente_content_matrix.models.text_utils import (
    extract_meta_corpus,
    html_to_text,
    normalize_text,
)

_logger = logging.getLogger(__name__)

FETCH_TIMEOUT = 30
USER_AGENT = "InteligenteContentMatrixRefresh/1.0 (+https://www.inteligente.site)"


def fetch_html(url):
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html"})
    with urlopen(req, timeout=FETCH_TIMEOUT) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        raw = resp.read()
        status = getattr(resp, "status", 200)
    try:
        html = raw.decode(charset, errors="replace")
    except LookupError:
        html = raw.decode("utf-8", errors="replace")
    return status, html


def _public_url(website, page):
    base = (website.base_url or "").rstrip("/")
    if not base:
        return False
    path = page.url or "/"
    if not path.startswith("/"):
        path = "/" + path
    if path == "/":
        return base + "/"
    return base + path


def extract_meta_description(html):
    if not html:
        return ""
    for m in re.finditer(r"(?is)<meta\b([^>]*)/?>", html):
        attrs = {}
        for name, v1, v2, v3 in re.findall(
            r"""([^\s=]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""",
            m.group(1) or "",
            flags=re.I,
        ):
            attrs[name.lower()] = v1 or v2 or v3 or ""
        name = (attrs.get("name") or attrs.get("property") or "").lower()
        if name in ("description", "og:description", "twitter:description"):
            content = attrs.get("content") or ""
            if content.strip():
                return normalize_text(content)
    # fallback: whole meta corpus first chunk
    return normalize_text(extract_meta_corpus(html) or "")


def extract_dom_text(html, dom_id, css_class=None, selector=None, role=None):
    """Plain text under #dom_id, optionally narrowed by CSS-ish tag selector."""
    if not html:
        return ""
    try:
        root, _kind = parse_arch(html)
    except Exception:
        return ""
    el = find_by_dom_id(root, dom_id, css_class=css_class)
    if el is None or not _is_element(el):
        return ""

    # Prefer first matching selector tag (h1 / a / p …) so multi-row blocks stay distinct
    scopes = filter_scope(el, selector) if selector else [el]
    # role-based default if no selector match text
    role = (role or "").lower()
    role_tags = {
        "h1": ("h1",),
        "h2": ("h2", "h3"),
        "h3": ("h3", "h2"),
        "cta": ("a", "button"),
        "subhead": ("h2", "h3", "p"),
        "body": ("p",),
    }
    candidates = [s for s in scopes if _is_element(s)]
    if not candidates:
        candidates = [el]

    def _text(node):
        try:
            return normalize_text(" ".join(node.itertext()))
        except (ValueError, TypeError):
            return ""

    # If selector returned the block itself only, try role tags inside
    if len(candidates) == 1 and candidates[0] is el and role in role_tags:
        tags = role_tags[role]
        for node in el.iter():
            if not _is_element(node):
                continue
            if _local_tag(node.tag).lower() in tags:
                t = _text(node)
                if t:
                    return t

    # First non-empty candidate (selector order)
    for node in candidates:
        t = _text(node)
        if t:
            # Avoid returning the entire mega-block when we wanted a small tag
            if node is el and selector and "," not in (selector or ""):
                # single tag selector failed to find children — fall through
                continue
            if node is not el or not selector:
                return t
            # selector listed multiple tags but only block matched: still return block
            return t

    return _text(el)


def live_fact_for_section(html, section, registry_conf=None):
    """
    Best-effort live fact string for one section.

    Priority:
    1. meta description for meta rows
    2. #dom_id (+ selector / role) block text
    3. empty (caller should not wipe existing current)
    """
    registry_conf = registry_conf or {}
    role = (section.role or "").lower()
    anchor = (section.anchor_key or "").lower()
    is_meta = role == "meta" or ".meta." in anchor

    if is_meta:
        return extract_meta_description(html)

    dom_id = (section.dom_id or registry_conf.get("dom_id") or "").strip().lstrip("#")
    css_class = (registry_conf.get("css_class") or "").strip() or None
    selector = registry_conf.get("selector") or None
    if not dom_id and not css_class:
        return ""
    return extract_dom_text(
        html,
        dom_id,
        css_class=css_class,
        selector=selector,
        role=role,
    )


def refresh_sections_from_live(env, website, sections):
    """
    Update content_current on sections from public pages.

    Returns dict: updated, unchanged, skipped, errors (lists of anchor_key or notes).
    """
    from odoo.addons.inteligente_content_matrix.models.apply_engine import (
        INCITY_APPLY_REGISTRY,
    )

    result = {
        "updated": [],
        "unchanged": [],
        "skipped": [],
        "errors": [],
        "pages": 0,
    }
    if not website or not sections:
        return result

    # Group sections by page
    by_page = {}
    for sec in sections:
        if not sec.active:
            continue
        page = sec.page_id
        by_page.setdefault(page, env["copywriting.section"])
        by_page[page] |= sec

    for page, page_sections in by_page.items():
        url = _public_url(website, page)
        if not url:
            result["errors"].append(
                "No public base URL for website (set copywriting.website.base_url)"
            )
            break
        try:
            status, html = fetch_html(url)
        except (HTTPError, URLError, Exception) as exc:  # noqa: BLE001
            msg = "Fetch failed %s: %s" % (url, exc)
            _logger.warning(msg)
            result["errors"].append(msg)
            continue
        result["pages"] += 1
        if status and int(status) >= 400:
            result["errors"].append("HTTP %s for %s" % (status, url))
            continue

        for section in page_sections.sorted(lambda s: (s.sequence, s.id)):
            key = "%s:%s" % (website.code or "", section.anchor_key or "")
            conf = INCITY_APPLY_REGISTRY.get(key) or {}
            live = live_fact_for_section(html, section, conf)
            if not (live or "").strip():
                result["skipped"].append(section.anchor_key or section.display_name)
                continue
            old = normalize_text(section.content_current or "")
            new = normalize_text(live)
            if old == new:
                result["unchanged"].append(section.anchor_key or section.display_name)
                continue
            # Write fact only — leave interpretation/suggestion/final/status alone
            section.sudo().write({"content_current": live})
            result["updated"].append(section.anchor_key or section.display_name)

    return result
