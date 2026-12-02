# -*- coding: utf-8 -*-
"""Unit tests for Tier A/B apply_engine (no live website required)."""
from odoo.tests import TransactionCase, tagged

from odoo.addons.inteligente_content_matrix.models.apply_engine import (
    INCITY_APPLY_REGISTRY,
    default_meta_field_for_anchor,
    replace_matched_text,
    resolve_page_field_name,
)


@tagged("post_install", "-at_install")
class TestApplyEngine(TransactionCase):
    def test_registry_has_home_and_meta(self):
        self.assertIn("incity:home.meta.description", INCITY_APPLY_REGISTRY)
        self.assertEqual(
            INCITY_APPLY_REGISTRY["incity:home.meta.description"]["method"],
            "website_page_field",
        )
        self.assertEqual(
            INCITY_APPLY_REGISTRY["incity:home.hero.h1"]["method"],
            "ir_ui_view_replace",
        )
        self.assertEqual(
            INCITY_APPLY_REGISTRY["incity:home.hero.h1"]["dom_id"], "home-hero"
        )

    def test_meta_field_helpers(self):
        self.assertEqual(
            resolve_page_field_name("meta_description"), "website_meta_description"
        )
        self.assertEqual(
            default_meta_field_for_anchor("home.meta.description", "meta"),
            "website_meta_description",
        )

    def test_replace_h1_under_dom_id(self):
        html = (
            '<div><section id="home-hero"><h1>OLD HERO</h1>'
            "<p>sub</p><a>BOOK</a></section></div>"
        )
        result = replace_matched_text(
            html,
            dom_id="home-hero",
            old_text="OLD HERO",
            new_text="NEW HERO LIVE",
            selector="h1",
        )
        self.assertTrue(result["ok"], result)
        self.assertIn("NEW HERO LIVE", result["arch"])
        self.assertNotIn("OLD HERO", result["arch"])
        self.assertIn("BOOK", result["arch"])

    def test_replace_multipart_masters(self):
        html = (
            '<section id="home-masters">'
            "<h2>ENTERTAINED BY MASTERS</h2>"
            "<h2>OF ENTERTAINMENT</h2>"
            "</section>"
        )
        result = replace_matched_text(
            html,
            dom_id="home-masters",
            old_text="ENTERTAINED BY MASTERS / OF ENTERTAINMENT",
            new_text="Entertained by masters of storytelling",
            selector="h1,h2,h3",
            multipart=True,
        )
        self.assertTrue(result["ok"], result)
        self.assertIn("Entertained by masters of storytelling", result["arch"])

    def test_replace_missing_current_blocks(self):
        html = '<section id="home-hero"><h1>Something else</h1></section>'
        result = replace_matched_text(
            html,
            dom_id="home-hero",
            old_text="OLD HERO",
            new_text="NEW",
            selector="h1",
        )
        self.assertFalse(result["ok"])
        self.assertIn("not found", result["message"])

    def test_apply_run_resolve_incity_meta(self):
        Website = self.env["copywriting.website"]
        Page = self.env["copywriting.page"]
        Section = self.env["copywriting.section"]
        site = Website.create(
            {"name": "InCity", "code": "incity", "base_url": "https://example.test"}
        )
        page = Page.create(
            {"website_id": site.id, "name": "Home", "url": "/", "sequence": 10}
        )
        sec = Section.create(
            {
                "page_id": page.id,
                "name": "Meta",
                "anchor_key": "home.meta.description",
                "role": "meta",
                "content_current": "old meta",
                "content_final": "new meta final",
                "status": "approved",
                "apply_method": "manual_checklist",
            }
        )
        run = self.env["copywriting.apply.run"].create(
            {"website_id": site.id, "dry_run": True, "auto_apply": True}
        )
        method, _note, conf = run._resolve_plan(sec)
        self.assertEqual(method, "website_page_field")
        self.assertEqual(conf.get("field"), "website_meta_description")
