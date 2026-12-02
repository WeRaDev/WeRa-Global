# -*- coding: utf-8 -*-
"""Tier A/B apply helpers: meta field specs + surgical HTML text replace."""
from __future__ import annotations

import re
try:
    from .text_utils import normalize_text, split_multipart_text
except ImportError:  # plain unit test without package context
    from text_utils import normalize_text, split_multipart_text  # type: ignore

# ElementTree does not keep comments; website arch is HTML-ish QWeb.
# Prefer lxml when available (Odoo ships it).
try:
    from lxml import etree as LET
    from lxml import html as LHTML

    _HAS_LXML = True
except ImportError:  # pragma: no cover
    LET = None
    LHTML = None
    _HAS_LXML = False


def match_key(text):
    """Normalize for matching: NBSP, entities crumbs, punctuation-insensitive collapse."""
    if not text:
        return ""
    t = text.replace("\xa0", " ").replace("&nbsp;", " ").replace("\u00a0", " ")
    t = normalize_text(t).lower()
    # drop most punctuation so "Who is he?" matches "Who is he"
    t = re.sub(r"[^0-9a-zà-öø-ÿ\s]+", " ", t)
    return " ".join(t.split())


def texts_equal(a, b):
    return match_key(a) == match_key(b)


def text_soft_match(haystack, needle):
    """Exact normalized equality or containment either way (short CTA labels)."""
    h = match_key(haystack)
    n = match_key(needle)
    if not n or not h:
        return False
    if h == n:
        return True
    # Allow needle in haystack for nodes that wrap icons/extra spaces
    if len(n) >= 3 and n in h:
        return True
    # haystack fragment is a leading chunk of needle (split font tags)
    if len(h) >= 4 and h in n:
        return True
    return False


def expand_needles(old_text, multipart=True):
    """Needles that must ALL match (AND). Keep this list small.

    - Always: full normalized fact
    - Plus: explicit multipart pieces separated by " / " (matrix style)
    - Plus: ALLCAPS glued tour labels when the fact is a mash
    Sentence splits are handled as fallbacks inside replace_matched_text.
    """
    old_text = old_text or ""
    full = normalize_text(old_text)
    needles = []
    if full:
        needles.append(full)

    if multipart and re.search(r"\s[/·•|]\s", old_text or ""):
        for part in split_multipart_text(old_text):
            if part and part not in needles:
                needles.append(part)

    # ALLCAPS glued labels (CTA mash)
    for tok in re.findall(r"[A-Z]{6,}", old_text or ""):
        ordered = []
        rest = tok
        for w in ("INVISIBLE", "CLASSIC", "GRAND", "TOUR", "BOOK", "SINTRA"):
            if w in rest:
                ordered.append(w)
                rest = rest.replace(w, " ", 1)
        if len(ordered) >= 2:
            # replace full mash needle with labels + other clean ALLCAPS words
            needles = [n for n in needles if n != full and n != tok]
            for w in re.findall(r"\b[A-Z]{4,}\b", old_text or ""):
                if w not in ordered and w.isupper():
                    ordered.insert(0, w)
            for w in ordered:
                if w not in needles:
                    needles.append(w)

    out, seen = [], set()
    for e in needles:
        k = (e or "").lower()
        if not e or k in seen:
            continue
        if len(match_key(e)) < 3:
            continue
        # Drop unmatchable glued mash tokens (CLASSICGRANTOURBOOK)
        if (
            " " not in e
            and e.isupper()
            and len(e) >= 12
            and sum(1 for w in ("CLASSIC", "GRAND", "TOUR", "BOOK", "INVISIBLE") if w in e) >= 2
        ):
            continue
        seen.add(k)
        out.append(e)
    return out or ([full] if full else [])


def fallback_needles(old_text):
    """Optional alternate needles tried only if primary set fails (OR)."""
    old_text = old_text or ""
    alts = []
    if re.search(r"[?!.]", old_text):
        for piece in re.split(r"[?!.]+", old_text):
            part = normalize_text(piece)
            if not part:
                continue
            toks = part.split()
            if len(toks) >= 2 and toks[-1].isupper() and len(toks[-1]) >= 5:
                part = " ".join(toks[:-1])
            if part:
                alts.append(part)
    # significant 6+ char tokens as last resort singles
    return alts

def _is_element(node):
    """True if node is a real element (not Comment/PI/Entity)."""
    if node is None:
        return False
    tag = getattr(node, "tag", None)
    return isinstance(tag, (str, bytes))


def _local_tag(tag):
    """Return local element name; safe for lxml Comment/PI (non-str tags)."""
    if tag is None:
        return ""
    # lxml Comment / ProcessingInstruction / EntityRef use callable tags
    if not isinstance(tag, (str, bytes)):
        name = getattr(tag, "__name__", None) or type(tag).__name__
        return str(name).lower()
    if isinstance(tag, bytes):
        tag = tag.decode("utf-8", errors="ignore")
    if "}" in tag:
        return tag.rsplit("}", 1)[-1]
    return tag


def _iter_text_nodes_lxml(el):
    """Yield (parent, attr_or_None, index_or_None, text) for editable text."""
    if not _is_element(el):
        return
    # element text
    if el.text and el.text.strip():
        yield el, "text", None, el.text
    for i, child in enumerate(list(el)):
        if _is_element(child):
            yield from _iter_text_nodes_lxml(child)
        if child.tail and child.tail.strip():
            yield el, "tail", i, child.tail


def _set_text_lxml(parent, kind, child_index, value):
    if kind == "text":
        parent.text = value
    elif kind == "tail":
        children = list(parent)
        if child_index is None or child_index >= len(children):
            return False
        children[child_index].tail = value
    else:
        return False
    return True


def _serialize_lxml(root):
    # body wrapper from fragment parse
    if _local_tag(root.tag) == "html":
        return LHTML.tostring(root, encoding="unicode", method="html")
    # fragment: lxml html.fragment_fromstring may return one element
    return LHTML.tostring(root, encoding="unicode", method="html")


def parse_arch(arch):
    """Parse website arch into lxml tree; return (root, kind)."""
    if not arch:
        raise ValueError("empty arch")
    text = arch if isinstance(arch, str) else str(arch)
    if not _HAS_LXML:
        raise RuntimeError("lxml is required for ir_ui_view_replace")
    stripped = text.strip()
    # Full documents vs QWeb fragments
    if stripped.lower().startswith("<!doctype") or stripped.lower().startswith("<html"):
        root = LHTML.document_fromstring(stripped)
        return root, "document"
    try:
        root = LHTML.fragment_fromstring(stripped, create_parent="div")
        return root, "fragment"
    except Exception:
        root = LHTML.fromstring(stripped)
        return root, "element"


def find_by_dom_id(root, dom_id, css_class=None):
    dom_id = (dom_id or "").strip().lstrip("#")
    if dom_id:
        found = root.xpath('//*[@id="%s"]' % dom_id.replace('"', ""))
        if found:
            return found[0]
        for el in root.iter():
            if not _is_element(el):
                continue
            eid = el.get("id")
            if eid and eid.strip() == dom_id:
                return el
    css_class = (css_class or "").strip()
    if css_class:
        for el in root.iter():
            if not _is_element(el):
                continue
            cls = el.get("class") or ""
            if css_class in cls.split():
                return el
    return None


def filter_scope(el, selector):
    """
    selector: None | tag name | css-ish "h1" | "a" | "h1,h2" | "text"
    Returns list of elements to search text within (always includes self if no selector).
    """
    if not _is_element(el):
        return []
    if not selector or selector in ("text", "*", "."):
        return [el]
    tags = [t.strip().lower() for t in selector.split(",") if t.strip()]
    out = []
    for node in el.iter():
        if not _is_element(node):
            continue
        if _local_tag(node.tag).lower() in tags:
            out.append(node)
    return out or [el]


def replace_matched_text_regex(arch, *, dom_id, old_text, new_text, selector=None, multipart=True):
    """Fallback replace without lxml: operate inside the first element with id=dom_id."""
    new_text = new_text if new_text is not None else ""
    old_text = old_text or ""
    dom_id = (dom_id or "").strip().lstrip("#")
    if not dom_id or not arch:
        return {
            "ok": False,
            "arch": arch,
            "message": "missing dom_id or arch",
            "replacements": [],
            "diff_snippet": "",
        }
    # Find opening tag with this id
    open_re = re.compile(
        r"(<([a-zA-Z0-9:-]+)\b[^>]*\bid\s*=\s*[\"']%s[\"'][^>]*>)"
        % re.escape(dom_id),
        re.I,
    )
    m = open_re.search(arch)
    if not m:
        return {
            "ok": False,
            "arch": arch,
            "message": "dom_id not found: #%s" % dom_id,
            "replacements": [],
            "diff_snippet": "",
        }
    start = m.start()
    tag = m.group(2)
    # naive scan for matching close tag depth
    i = m.end()
    depth = 1
    tag_re = re.compile(r"</?([a-zA-Z0-9:-]+)\b[^>]*>", re.I)
    end = None
    for tm in tag_re.finditer(arch, i):
        tname = tm.group(1)
        raw = tm.group(0)
        if raw.startswith("</"):
            if tname.lower() == tag.lower():
                depth -= 1
                if depth == 0:
                    end = tm.end()
                    break
        elif not raw.endswith("/>"):
            if tname.lower() == tag.lower():
                depth += 1
    if end is None:
        # self-contained until next sibling-ish: use rest of string limited
        end = len(arch)
    block = arch[start:end]
    needles = split_multipart_text(old_text) if multipart else [normalize_text(old_text)]
    if not needles and normalize_text(old_text):
        needles = [normalize_text(old_text)]
    replacements = []
    new_block = block
    if not needles:
        return {
            "ok": False,
            "arch": arch,
            "message": "content_current empty; regex fallback needs a fact to match",
            "replacements": [],
            "diff_snippet": "",
        }
    parts_new = (
        split_multipart_text(new_text)
        if multipart and len(needles) > 1 and "/" in (old_text or "")
        else None
    )
    if parts_new and len(parts_new) != len(needles):
        parts_new = None
    for idx, needle in enumerate(needles):
        # prefer inside selector tags if provided
        replaced = False
        tags = []
        if selector and selector not in ("text", "*", "."):
            tags = [t.strip() for t in selector.split(",") if t.strip() and t.strip() != "lead"]
        patterns = []
        if tags:
            for t in tags:
                patterns.append(
                    re.compile(
                        r"(<%s\b[^>]*>)(.*?)(</%s>)" % (re.escape(t), re.escape(t)),
                        re.I | re.S,
                    )
                )
        else:
            patterns.append(re.compile(r"(>)([^<>]+?)(<)", re.S))

        def _try_sub(pattern, text, repl_value):
            def repl(mo):
                nonlocal replaced
                if replaced:
                    return mo.group(0)
                mid = mo.group(2)
                if text_soft_match(mid, needle):
                    replaced = True
                    if normalize_text(mid).lower() == normalize_text(needle).lower():
                        return mo.group(1) + repl_value + mo.group(3)
                    return mo.group(1) + re.sub(
                        re.escape(needle), repl_value, mid, count=1, flags=re.I
                    ) + mo.group(3)
                return mo.group(0)

            return pattern.sub(repl, text)

        repl_value = (
            parts_new[idx]
            if parts_new
            else (new_text if idx == 0 or len(needles) == 1 else "")
        )
        for pat in patterns:
            before = new_block
            new_block = _try_sub(pat, new_block, repl_value)
            if replaced or new_block != before:
                if replaced:
                    replacements.append({"old": needle, "new": repl_value})
                    break
        if not replaced:
            # global text replace inside block once
            pat = re.compile(re.escape(needle), re.I)
            if pat.search(new_block):
                new_block, n = pat.subn(repl_value, new_block, count=1)
                if n:
                    replacements.append({"old": needle, "new": repl_value})
                    replaced = True
        if not replaced:
            return {
                "ok": False,
                "arch": arch,
                "message": "current text not found under #%s (%s): %s"
                % (dom_id, selector or "any", needle),
                "replacements": replacements,
                "diff_snippet": _diff_snippet(replacements),
            }
    out = arch[:start] + new_block + arch[end:]
    return {
        "ok": True,
        "arch": out,
        "message": "replaced %s node(s) [regex]" % len(replacements),
        "replacements": replacements,
        "diff_snippet": _diff_snippet(replacements),
    }


def replace_matched_text(
    arch, *, dom_id, old_text, new_text, selector=None, multipart=True, css_class=None, scope="dom"
):
    """
    Replace text under #dom_id (or first element with css_class).

    Returns dict:
      ok, arch, message, replacements (list of {old, new}), diff_snippet
    """
    new_text = new_text if new_text is not None else ""
    old_text = old_text or ""
    if not _HAS_LXML:
        return replace_matched_text_regex(
            arch,
            dom_id=dom_id,
            old_text=old_text,
            new_text=new_text,
            selector=selector,
            multipart=multipart,
        )
    try:
        root, kind = parse_arch(arch)
    except Exception as err:
        # fall back
        fb = replace_matched_text_regex(
            arch,
            dom_id=dom_id,
            old_text=old_text,
            new_text=new_text,
            selector=selector,
            multipart=multipart,
        )
        if fb.get("ok"):
            return fb
        return {
            "ok": False,
            "arch": arch,
            "message": "parse error: %s" % err,
            "replacements": [],
            "diff_snippet": "",
        }

    target = find_by_dom_id(root, dom_id, css_class=css_class)
    if target is None and scope != "page":
        return {
            "ok": False,
            "arch": arch,
            "message": "dom_id not found: #%s" % (dom_id or css_class or ""),
            "replacements": [],
            "diff_snippet": "",
        }
    if scope == "page" or target is None:
        # Whole arch root (homepage mash labels often live outside the mapped section id)
        target = root

    # Prefer selector scopes; always also try whole target block as fallback scope
    scopes = filter_scope(target, selector)
    if target not in scopes:
        scopes = list(scopes) + [target]

    needles = expand_needles(old_text, multipart=multipart)
    replacements = []
    used_nodes = set()

    def node_key(parent, kind, idx):
        return (id(parent), kind, idx)

    parts_new = split_multipart_text(new_text) if multipart and "/" in (old_text or "") else None
    if parts_new and len(parts_new) == len(needles) and len(needles) > 1:
        new_parts = parts_new
    else:
        new_parts = None

    remaining = list(enumerate(needles)) if needles else []

    def value_for(ord_i):
        if new_parts and ord_i < len(new_parts):
            return new_parts[ord_i]
        if len(needles) == 1:
            return new_text
        return new_text if ord_i == 0 else ""

    # Pass 1: single text-node soft match
    for scope in scopes:
        if not remaining:
            break
        nodes = list(_iter_text_nodes_lxml(scope))
        for parent, kind, idx, raw in nodes:
            key = node_key(parent, kind, idx)
            if key in used_nodes or not remaining:
                continue
            matched_i = None
            for i, (ord_i, needle) in enumerate(remaining):
                if text_soft_match(raw, needle):
                    matched_i = i
                    break
            if matched_i is None:
                continue
            ord_i, needle = remaining.pop(matched_i)
            value = value_for(ord_i)
            if match_key(raw) != match_key(needle):
                # try literal then match_key-insensitive slice
                pattern = re.compile(re.escape(needle), re.I)
                if pattern.search(raw or ""):
                    value = pattern.sub(value, raw, count=1)
            _set_text_lxml(parent, kind, idx, value)
            used_nodes.add(key)
            replacements.append({"old": raw, "new": value})

    # Pass 2: cross-node span — consecutive nodes whose concat contains needle
    if remaining:
        for scope in scopes:
            if not remaining:
                break
            nodes = [
                (p, k, i, t)
                for (p, k, i, t) in _iter_text_nodes_lxml(scope)
                if node_key(p, k, i) not in used_nodes and (t or "").strip()
            ]
            still = []
            for ord_i, needle in remaining:
                nkey = match_key(needle)
                if not nkey:
                    continue
                found = False
                for start in range(len(nodes)):
                    acc = ""
                    end = start
                    while end < len(nodes) and nkey not in match_key(acc):
                        acc = (acc + " " + (nodes[end][3] or "")).strip()
                        end += 1
                        if len(match_key(acc)) > len(nkey) + 40 and nkey not in match_key(acc):
                            # overshot without match
                            break
                    if nkey not in match_key(acc):
                        continue
                    # replace span [start, end)
                    value = value_for(ord_i)
                    for j in range(start, end):
                        p, k, i, raw = nodes[j]
                        key = node_key(p, k, i)
                        if key in used_nodes:
                            continue
                        if j == start:
                            _set_text_lxml(p, k, i, value)
                            replacements.append({"old": acc, "new": value})
                        else:
                            _set_text_lxml(p, k, i, "")
                            replacements.append({"old": raw, "new": ""})
                        used_nodes.add(key)
                    found = True
                    break
                if not found:
                    still.append((ord_i, needle))
            remaining = still

    # Pass 3: element full-text match under selector scopes
    if remaining:
        still = []
        for ord_i, needle in remaining:
            nkey = match_key(needle)
            hit = False
            for scope in scopes:
                if not _is_element(scope):
                    continue
                for el in list(scope.iter()):
                    if not _is_element(el):
                        continue
                    try:
                        full = " ".join(el.itertext())
                    except (ValueError, TypeError):
                        continue
                    if not nkey or nkey not in match_key(full):
                        continue
                    # If this element is "mostly" the needle, rewrite its text nodes
                    fkey = match_key(full)
                    if fkey != nkey and not (
                        len(nkey) >= 8 and nkey in fkey and len(fkey) < len(nkey) * 3
                    ):
                        continue
                    nodes = list(_iter_text_nodes_lxml(el))
                    nodes = [(p, k, i, t) for p, k, i, t in nodes if (t or "").strip()]
                    if not nodes:
                        continue
                    value = value_for(ord_i)
                    p0, k0, i0, raw0 = nodes[0]
                    _set_text_lxml(p0, k0, i0, value)
                    used_nodes.add(node_key(p0, k0, i0))
                    replacements.append({"old": full, "new": value})
                    for p, k, i, raw in nodes[1:]:
                        key = node_key(p, k, i)
                        if key in used_nodes:
                            continue
                        _set_text_lxml(p, k, i, "")
                        used_nodes.add(key)
                    hit = True
                    break
                if hit:
                    break
            if not hit:
                still.append((ord_i, needle))
        remaining = still

    if needles and remaining:
        if multipart:
            for alt in fallback_needles(old_text):
                if not alt:
                    continue
                trial = replace_matched_text(
                    arch,
                    dom_id=dom_id,
                    old_text=alt,
                    new_text=new_text,
                    selector=selector,
                    multipart=False,
                    css_class=css_class,
                    scope=scope,
                )
                if trial.get("ok"):
                    return trial
        missing = [n for _, n in remaining]
        return {
            "ok": False,
            "arch": arch,
            "message": "current text not found under #%s (%s): %s"
            % (dom_id, selector or "any", "; ".join(missing[:3])),
            "replacements": replacements,
            "diff_snippet": _diff_snippet(replacements),
        }

    if not needles:
        # empty content_current: replace first non-empty text node in scope if exactly one
        nodes = []
        for scope in scopes:
            nodes.extend(_iter_text_nodes_lxml(scope))
        nodes = [(p, k, i, t) for p, k, i, t in nodes if (t or "").strip()]
        if len(nodes) != 1:
            return {
                "ok": False,
                "arch": arch,
                "message": (
                    "content_current empty and %s text nodes under #%s; "
                    "refusing ambiguous replace"
                )
                % (len(nodes), dom_id),
                "replacements": [],
                "diff_snippet": "",
            }
        parent, kind, idx, raw = nodes[0]
        _set_text_lxml(parent, kind, idx, new_text)
        replacements.append({"old": raw, "new": new_text})

    if not replacements:
        return {
            "ok": False,
            "arch": arch,
            "message": "no text node updated under #%s" % dom_id,
            "replacements": [],
            "diff_snippet": "",
        }

    # Serialize: for fragment wrapper div, unwrap children if we wrapped
    if kind == "fragment" and _local_tag(root.tag) == "div" and root.get("id") is None:
        # reconstruct inner HTML
        parts = []
        if root.text:
            parts.append(root.text)
        for child in root:
            parts.append(LHTML.tostring(child, encoding="unicode", method="html"))
            if child.tail:
                parts.append(child.tail)
        new_arch = "".join(parts)
    else:
        new_arch = _serialize_lxml(root)

    return {
        "ok": True,
        "arch": new_arch,
        "message": "replaced %s node(s)" % len(replacements),
        "replacements": replacements,
        "diff_snippet": _diff_snippet(replacements),
    }


def _diff_snippet(replacements):
    if not replacements:
        return ""
    lines = []
    for item in replacements[:8]:
        o = normalize_text(item.get("old") or "")[:200]
        n = normalize_text(item.get("new") or "")[:200]
        lines.append("- %s" % o)
        lines.append("+ %s" % n)
    return "\n".join(lines)


# --- Tier A field mapping helpers -------------------------------------------------

# Logical field keys used in APPLY_REGISTRY / apply_target
META_FIELD_ALIASES = {
    "website_meta_description": "website_meta_description",
    "meta_description": "website_meta_description",
    "description": "website_meta_description",
    "website_meta_title": "website_meta_title",
    "meta_title": "website_meta_title",
    "title": "website_meta_title",
    "name": "name",
    "page_name": "name",
}


def resolve_page_field_name(field_key):
    key = (field_key or "").strip()
    return META_FIELD_ALIASES.get(key) or META_FIELD_ALIASES.get(key.lower())


def default_meta_field_for_anchor(anchor_key, role):
    """Infer Tier A field from anchor/role."""
    anchor = (anchor_key or "").lower()
    if role == "meta" or ".meta." in anchor or anchor.endswith(".meta.description"):
        if "title" in anchor:
            return "website_meta_title"
        return "website_meta_description"
    return None


def build_incity_apply_registry():
    """InCity apply registry driven by location map seed (P0)."""
    import json
    import os
    reg = {}
    seed_paths = [
        os.path.join(os.path.dirname(__file__), '..', 'data', 'seeds', 'incity_location_map_p0.json'),
        '/mnt/extra-addons/inteligente_content_matrix/data/seeds/incity_location_map_p0.json',
    ]
    locations = {}
    for path in seed_paths:
        path = os.path.abspath(path)
        if os.path.isfile(path):
            try:
                locations = (json.load(open(path, encoding='utf-8')).get('locations') or {})
                break
            except Exception:
                locations = {}
    if not locations:
        for prefix in ('home','contact','privacy','lisbon','sintra','intv','reviews','vasco'):
            reg['incity:%s.meta.description' % prefix] = {
                'method': 'website_page_field',
                'field': 'website_meta_description',
                'note': 'SEO meta description on website.page',
            }
        return reg
    for anchor, conf in locations.items():
        method = conf.get('apply_method') or 'manual_checklist'
        dom = (conf.get('dom_id') or '').strip()
        key = 'incity:%s' % anchor
        if method == 'website_page_field':
            reg[key] = {
                'method': 'website_page_field',
                'field': conf.get('field') or conf.get('apply_target') or 'website_meta_description',
                'note': 'SEO meta description on website.page',
            }
        elif method == 'ir_ui_view_replace' and dom:
            reg[key] = {
                'method': 'ir_ui_view_replace',
                'dom_id': dom,
                'multipart': True,
                'match_current': True,
                'scope': 'dom',
                'note': 'Surgical text replace under #%s' % dom,
            }
    return reg


INCITY_APPLY_REGISTRY = build_incity_apply_registry()
