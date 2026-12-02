# -*- coding: utf-8 -*-
"""Apply runs: Tier A (page fields) + Tier B (view text replace) + checklist fallback."""

import logging

from markupsafe import Markup, escape

from odoo import api, fields, models
from odoo.exceptions import UserError

from .apply_engine import (
    INCITY_APPLY_REGISTRY,
    default_meta_field_for_anchor,
    replace_matched_text,
    resolve_page_field_name,
    texts_equal,
)
from .text_utils import normalize_text as _norm

_logger = logging.getLogger(__name__)

# Module registry (InCity defaults). Keys: "{website_code}:{anchor_key}"
APPLY_REGISTRY = dict(INCITY_APPLY_REGISTRY)

AUTO_APPLY_PARAM = "inteligente_content_matrix.auto_apply_enabled"


class CopywritingApplyRun(models.Model):
    _name = "copywriting.apply.run"
    _description = "Content Matrix Apply Run"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "id desc"

    name = fields.Char(compute="_compute_name", store=True)
    website_id = fields.Many2one(
        "copywriting.website", required=True, ondelete="cascade", index=True
    )
    page_ids = fields.Many2many(
        "copywriting.page",
        "copywriting_apply_run_page_rel",
        "run_id",
        "page_id",
        string="Pages scope",
        help="Empty = all active pages",
    )
    user_id = fields.Many2one(
        "res.users",
        required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
    )
    date_run = fields.Datetime(readonly=True)
    dry_run = fields.Boolean(
        default=True,
        help="Dry-run plans auto writes and builds checklist. "
        "Uncheck + Manager confirm to execute.",
    )
    auto_apply = fields.Boolean(
        string="Auto apply (Tier A/B)",
        default=True,
        help="When enabled, use website_page_field / ir_ui_view_replace when mapped. "
        "When disabled, every row stays manual checklist.",
    )
    manager_confirm = fields.Boolean(
        string="I confirm apply to live site",
        help="Required when dry_run is disabled. Affirms Manager reviewed planned diffs.",
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("ok", "OK"),
            ("warn", "Warnings"),
            ("error", "Error"),
        ],
        default="draft",
        required=True,
        tracking=True,
    )
    line_ids = fields.One2many(
        "copywriting.apply.line", "run_id", string="Lines", copy=False
    )
    checklist_html = fields.Html(readonly=True)
    log_text = fields.Text(readonly=True)
    count_total = fields.Integer(readonly=True)
    count_checklist = fields.Integer(readonly=True)
    count_auto = fields.Integer(string="Auto planned/done", readonly=True)
    count_skipped = fields.Integer(readonly=True)
    count_blocked = fields.Integer(readonly=True)

    def get_base_url(self):
        self.ensure_one()
        base = (self.website_id.base_url or "").rstrip("/") if self.website_id else ""
        if base:
            return base
        return self.env["ir.config_parameter"].sudo().get_param("web.base.url") or ""

    @api.depends("website_id", "date_run", "state", "dry_run")
    def _compute_name(self):
        for rec in self:
            mode = "dry" if rec.dry_run else "apply"
            parts = [
                "apply",
                mode,
                rec.website_id.code or "site",
                fields.Datetime.to_string(rec.date_run) if rec.date_run else "draft",
                rec.state or "draft",
            ]
            rec.name = " / ".join(parts)

    def _auto_apply_globally_enabled(self):
        val = (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(AUTO_APPLY_PARAM, "True")
        )
        return str(val).lower() in ("1", "true", "yes", "y")

    def _scope_pages(self):
        self.ensure_one()
        if self.page_ids:
            return self.page_ids.filtered("active").sorted(lambda p: (p.sequence, p.id))
        return self.website_id.page_ids.filtered("active").sorted(
            lambda p: (p.sequence, p.id)
        )

    def _eligible_sections(self):
        self.ensure_one()
        pages = self._scope_pages()
        sections = pages.mapped("section_ids").filtered(
            lambda s: s.active
            and s.status in ("approved", "updated")
            and s.apply_method != "none"
            and (s.content_final or "").strip()
        )
        return sections.sorted(
            lambda s: (s.page_id.sequence, s.page_id.id, s.sequence, s.id)
        )

    def _registry_entry(self, section):
        key = "%s:%s" % (section.website_id.code or "", section.anchor_key or "")
        return dict(APPLY_REGISTRY.get(key) or {})

    def _resolve_plan(self, section):
        """Return method, note, and registry conf for a section."""
        conf = self._registry_entry(section)
        method = conf.get("method") or section.apply_method or "manual_checklist"
        note = conf.get("note") or section.apply_target or ""

        if not self.auto_apply or not self._auto_apply_globally_enabled():
            if method in ("website_page_field", "ir_ui_view_replace"):
                method = "manual_checklist"
                note = (note + " [auto disabled -> checklist]").strip()
            return method, note, conf

        # Infer Tier A for meta rows even if section still says checklist
        if method == "manual_checklist":
            field = default_meta_field_for_anchor(section.anchor_key, section.role)
            if field:
                method = "website_page_field"
                conf = dict(conf, field=field, method=method)
                note = note or "Inferred meta field %s" % field
            elif section.dom_id and section.apply_method == "ir_ui_view_replace":
                method = "ir_ui_view_replace"
                conf = dict(conf, method=method, dom_id=section.dom_id)
                note = note or "Section dom_id replace"

        return method, note, conf

    @api.model
    def apply_one_section(self, section, execute=True):
        """Apply a single approved/updated section (bot/session decide path).

        Returns dict status/msg/diff. Does not require a full apply.run wizard.
        Respects global auto-apply param; Tier A/B only.
        """
        section.ensure_one()
        if section.status not in ("approved", "updated"):
            return {"status": "blocked", "msg": "Section not approved/updated", "diff": ""}
        if not (section.content_final or "").strip():
            return {"status": "blocked", "msg": "No content_final", "diff": ""}
        if section.apply_method == "none":
            return {"status": "skipped", "msg": "apply_method=none", "diff": ""}
        # ephemeral run context for helpers
        run = self.new(
            {
                "website_id": section.website_id.id,
                "dry_run": not execute,
                "auto_apply": True,
                "manager_confirm": True,
                "user_id": self.env.user.id,
            }
        )
        if not run._auto_apply_globally_enabled():
            return {
                "status": "blocked",
                "msg": "Global auto apply disabled (%s)" % AUTO_APPLY_PARAM,
                "diff": "",
            }
        method, note, conf = run._resolve_plan(section)
        if method == "website_page_field":
            res = run._plan_website_page_field(section, conf, execute=execute)
        elif method == "ir_ui_view_replace":
            res = run._plan_view_replace(section, conf, execute=execute)
        else:
            return {
                "status": "skipped",
                "msg": "manual_checklist — open Apply run or edit live",
                "diff": "",
            }
        if execute and res.get("status") == "done":
            try:
                self.env["ir.qweb"].clear_caches()
            except Exception:
                pass
            # lightweight audit via section chatter
            section.message_post(
                body=Markup(
                    "<p><b>Auto-apply on decide</b></p><p>%s</p>"
                    % escape(res.get("msg") or "")
                ),
                message_type="notification",
                subtype_xmlid="mail.mt_note",
            )
        return res


    def action_build_checklist(self):
        for rec in self:
            rec.dry_run = True
            rec._build_or_apply(execute=False)
        return True

    def action_run_apply(self):
        for rec in self:
            if rec.dry_run:
                rec._build_or_apply(execute=False)
            else:
                if not self.env.user.has_group(
                    "inteligente_content_matrix.group_manager"
                ):
                    raise UserError("Only managers can run non-dry apply.")
                if not rec.manager_confirm:
                    raise UserError(
                        "Check \"I confirm apply to live site\" before leaving dry-run."
                    )
                if rec.auto_apply and not rec._auto_apply_globally_enabled():
                    raise UserError(
                        "Auto apply is disabled by system parameter %s. "
                        "Set it to True or uncheck Auto apply (checklist-only)."
                        % AUTO_APPLY_PARAM
                    )
                rec._build_or_apply(execute=True)
        return True

    def action_rollback_from_snapshots(self):
        """Restore ir.ui.view arches + page fields from first DONE line snapshots.

        For each view id touched by this run, uses the earliest line snapshot
        (pre-first-write for that view). Manager only.
        """
        import base64
        import re

        if not self.env.user.has_group("inteligente_content_matrix.group_manager"):
            raise UserError("Only managers can rollback apply runs.")

        View = self.env["ir.ui.view"].sudo()
        for rec in self:
            if rec.dry_run:
                raise UserError("Dry-run has no live writes to roll back.")
            done = rec.line_ids.filtered(
                lambda l: l.status == "done" and (l.snapshot_arch or "").strip()
            ).sorted(lambda l: l.id)
            if not done:
                raise UserError("No snapshots on done lines for this run.")

            by_view = {}
            field_restores = []
            for line in done:
                note = line.note or ""
                m = re.search(r"(?:Updated|Plan) view (\d+)", note)
                if m and line.apply_method == "ir_ui_view_replace":
                    vid = int(m.group(1))
                    by_view.setdefault(
                        vid,
                        {
                            "arch": line.snapshot_arch,
                            "line_id": line.id,
                            "anchor": line.anchor_key,
                        },
                    )
                elif line.apply_method == "website_page_field":
                    field_restores.append(line)

            log = ["Rollback from apply run %s" % rec.id]
            # Backup current broken arches
            for vid, info in by_view.items():
                v = View.browse(vid)
                if not v.exists():
                    log.append("missing view %s" % vid)
                    continue
                cur = rec._read_view_arch(v)
                self.env["ir.attachment"].sudo().create(
                    {
                        "name": "pre_rollback_view_%s_run_%s.xml" % (vid, rec.id),
                        "type": "binary",
                        "datas": base64.b64encode((cur or "").encode("utf-8")),
                        "res_model": "ir.ui.view",
                        "res_id": vid,
                        "mimetype": "text/xml",
                        "description": "Arch before rollback of apply run %s" % rec.id,
                    }
                )
                rec._write_view_arch(v, info["arch"])
                log.append(
                    "restored view %s from line %s (%s) len=%s"
                    % (vid, info["line_id"], info["anchor"], len(info["arch"] or ""))
                )

            for line in field_restores:
                sec = line.section_id
                if not sec:
                    continue
                conf = rec._registry_entry(sec)
                field_name = resolve_page_field_name(
                    conf.get("field")
                    or default_meta_field_for_anchor(sec.anchor_key, sec.role)
                )
                wp = rec._find_odoo_website_page(sec.page_id)
                if not wp or not field_name or field_name not in wp._fields:
                    log.append(
                        "skip field restore %s (page/field missing)" % (sec.anchor_key,)
                    )
                    continue
                wp.sudo().write({field_name: line.snapshot_arch or ""})
                log.append(
                    "restored %s.%s from snapshot" % (sec.anchor_key, field_name)
                )

            try:
                self.env["ir.qweb"].clear_caches()
            except Exception:
                pass
            note = "\n".join(log)
            rec.message_post(
                body=Markup(
                    "<p><b>Rollback from snapshots</b></p><pre>%s</pre>"
                    % escape(note)
                ),
                message_type="notification",
                subtype_xmlid="mail.mt_note",
            )
            rec.write(
                {
                    "log_text": ((rec.log_text or "") + "\n\n" + note).strip(),
                    "state": "warn",
                }
            )
        return True

    def _find_odoo_website_page(self, matrix_page):
        Page = self.env.get("website.page")
        if Page is None:
            return self.env["website.page"]
        url = matrix_page.url or "/"
        if not url.startswith("/"):
            url = "/" + url
        domain = [("url", "=", url)]
        odoo_ws = matrix_page.website_id.website_id
        pages = Page.sudo().search(domain)
        if odoo_ws and pages:
            scoped = pages.filtered(
                lambda p: not p.website_id or p.website_id == odoo_ws
            )
            if scoped:
                pages = scoped
        return pages[:1]

    def _read_view_arch(self, view):
        arch = view.arch_db
        if isinstance(arch, dict):
            arch = arch.get("en_US") or next(iter(arch.values()), "")
        return arch or getattr(view, "arch", "") or ""

    def _write_view_arch(self, view, arch):
        try:
            view.sudo().write({"arch_db": arch})
        except Exception:
            view.sudo().write({"arch": arch})

    def _iter_candidate_views(self, matrix_page, dom_id, css_class=None):
        views = self.env["ir.ui.view"].sudo()
        wp = self._find_odoo_website_page(matrix_page)
        if wp and wp.view_id:
            views |= wp.view_id
        clauses = []
        if dom_id:
            clauses.append(("arch_db", "ilike", 'id="%s"' % dom_id))
            clauses.append(("arch_db", "ilike", "id='%s'" % dom_id))
        if css_class:
            clauses.append(("arch_db", "ilike", css_class))
        if clauses:
            domain = clauses[0] if len(clauses) == 1 else []
            if len(clauses) > 1:
                # OR-chain: ['|','|', a, b, c]
                domain = ["|"] * (len(clauses) - 1) + clauses
            extra = self.env["ir.ui.view"].sudo().search(domain, limit=25)
            views |= extra
        return views

    def _plan_website_page_field(self, section, conf, execute=False):
        field_key = (
            conf.get("field")
            or resolve_page_field_name(section.apply_target)
            or default_meta_field_for_anchor(section.anchor_key, section.role)
        )
        field_name = resolve_page_field_name(field_key) or field_key
        if not field_name:
            return {
                "status": "blocked",
                "msg": "No page field mapping",
                "diff": "",
                "snapshot": False,
            }
        wp = self._find_odoo_website_page(section.page_id)
        if not wp:
            return {
                "status": "blocked",
                "msg": (
                    "website.page not found for url %s "
                    "(link copywriting.website.website_id?)"
                    % (section.page_id.url or "/")
                ),
                "diff": "",
                "snapshot": False,
            }
        if field_name not in wp._fields:
            return {
                "status": "blocked",
                "msg": "Field %s missing on website.page" % field_name,
                "diff": "",
                "snapshot": False,
            }
        current_val = wp[field_name] or ""
        final_val = section.content_final or ""
        expect = section.content_current or ""
        if expect.strip() and not (
            texts_equal(current_val, expect) or texts_equal(current_val, final_val)
        ):
            if (current_val or "").strip():
                return {
                    "status": "blocked",
                    "msg": (
                        "Live %s does not match content_current (drift). "
                        "Update fact or paste manually."
                    )
                    % field_name,
                    "diff": _diff_text(current_val, final_val),
                    "snapshot": current_val,
                }
        if texts_equal(current_val, final_val):
            return {
                "status": "done" if execute else "todo",
                "msg": "Already live on %s" % field_name,
                "diff": _diff_text(current_val, final_val),
                "snapshot": current_val,
            }
        if execute:
            wp.sudo().write({field_name: final_val})
            return {
                "status": "done",
                "msg": "Wrote website.page.%s" % field_name,
                "diff": _diff_text(current_val, final_val),
                "snapshot": current_val,
            }
        return {
            "status": "todo",
            "msg": "Plan write website.page.%s" % field_name,
            "diff": _diff_text(current_val, final_val),
            "snapshot": current_val,
        }

    def _plan_view_replace(self, section, conf, execute=False):
        dom_id = (conf.get("dom_id") or section.dom_id or "").strip().lstrip("#")
        css_class = (conf.get("css_class") or "").strip()
        if not dom_id and not css_class:
            return {
                "status": "blocked",
                "msg": "No dom_id for view replace",
                "diff": "",
                "snapshot": False,
            }
        selector = conf.get("selector")
        multipart = conf.get("multipart", True)
        views = self._iter_candidate_views(section.page_id, dom_id, css_class=css_class)
        if not views:
            return {
                "status": "blocked",
                "msg": "No ir.ui.view candidates (page or #%s)" % (dom_id or css_class),
                "diff": "",
                "snapshot": False,
            }

        last_err = "dom_id not found in candidate views"
        for view in views:
            arch = self._read_view_arch(view)
            if not arch:
                continue
            if dom_id and dom_id not in arch and not (
                css_class and css_class in arch
            ):
                continue
            if not dom_id and css_class and css_class not in arch:
                continue
            result = replace_matched_text(
                arch,
                dom_id=dom_id or css_class,
                old_text=section.content_current or "",
                new_text=section.content_final or "",
                selector=selector,
                multipart=multipart,
                css_class=css_class or None,
                scope=conf.get("scope") or "dom",
            )
            if not result.get("ok"):
                last_err = result.get("message") or last_err
                continue
            new_arch = result["arch"]
            diff = result.get("diff_snippet") or ""
            if execute:
                self._write_view_arch(view, new_arch)
                return {
                    "status": "done",
                    "msg": "Updated view %s (#%s) — %s"
                    % (view.id, dom_id, result.get("message")),
                    "diff": diff,
                    "snapshot": arch,
                }
            return {
                "status": "todo",
                "msg": "Plan view %s (#%s) — %s"
                % (view.id, dom_id, result.get("message")),
                "diff": diff,
                "snapshot": arch,
            }

        return {
            "status": "blocked",
            "msg": last_err,
            "diff": "",
            "snapshot": False,
        }

    def _build_or_apply(self, execute=False):
        self.ensure_one()
        sections = self._eligible_sections()
        self.line_ids.unlink()
        Line = self.env["copywriting.apply.line"]
        log = []
        checklist_parts = [
            "<h2>Apply plan — %s</h2>"
            % escape(self.website_id.name or self.website_id.code or ""),
            "<p>Mode: <b>%s</b>. Auto: <b>%s</b>. "
            "Tier A = website.page fields; Tier B = ir.ui.view text under #dom_id; "
            "else manual paste checklist.</p>"
            % (
                "EXECUTE" if execute else "DRY-RUN",
                "on"
                if self.auto_apply and self._auto_apply_globally_enabled()
                else "off",
            ),
        ]
        counts = {
            "total": 0,
            "checklist": 0,
            "auto": 0,
            "skipped": 0,
            "blocked": 0,
        }
        current_page = False

        for section in sections:
            counts["total"] += 1
            method, note, conf = self._resolve_plan(section)
            page = section.page_id
            if page != current_page:
                if current_page:
                    checklist_parts.append("</ol>")
                current_page = page
                checklist_parts.append(
                    "<h3>%s <code>%s</code></h3>"
                    % (escape(page.name or ""), escape(page.url or ""))
                )
                checklist_parts.append("<ol>")

            diff = ""
            snapshot = False
            status = "todo"
            msg = note or ""

            if method == "manual_checklist":
                status = "done" if execute else "todo"
                counts["checklist"] += 1
                msg = msg or "Paste final via Website Editor"
                if execute:
                    section._create_version_snapshot(
                        event="apply",
                        note="manual apply marked on run %s" % self.id,
                    )
            elif method == "website_page_field":
                plan = self._plan_website_page_field(section, conf, execute=execute)
                status = plan["status"]
                msg = plan["msg"]
                diff = plan.get("diff") or ""
                snapshot = plan.get("snapshot")
                if status == "blocked":
                    counts["blocked"] += 1
                else:
                    counts["auto"] += 1
                    if execute and status == "done":
                        section._create_version_snapshot(
                            event="apply",
                            note="auto field apply run %s" % self.id,
                        )
            elif method == "ir_ui_view_replace":
                plan = self._plan_view_replace(section, conf, execute=execute)
                status = plan["status"]
                msg = plan["msg"]
                diff = plan.get("diff") or ""
                snapshot = plan.get("snapshot")
                if status == "blocked":
                    counts["blocked"] += 1
                else:
                    counts["auto"] += 1
                    if execute and status == "done":
                        section._create_version_snapshot(
                            event="apply",
                            note="auto view replace run %s" % self.id,
                        )
            else:
                status = "blocked"
                counts["blocked"] += 1
                msg = "Unknown apply method %s" % method

            Line.create(
                {
                    "run_id": self.id,
                    "section_id": section.id,
                    "page_id": page.id,
                    "apply_method": method,
                    "apply_target": note or section.apply_target,
                    "content_final": section.content_final,
                    "status": status,
                    "note": msg,
                    "diff_text": diff or False,
                    "snapshot_arch": snapshot if isinstance(snapshot, str) else False,
                }
            )
            log.append(
                "%s | %s | %s | %s"
                % (status, section.anchor_key, method, (msg or "")[:120])
            )
            diff_html = ""
            if diff:
                diff_html = (
                    '<pre style="white-space:pre-wrap;background:#eef6ff;'
                    'padding:8px;font-size:12px;">%s</pre>' % escape(diff)
                )
            checklist_parts.append(
                "<li><b>%s</b> [<code>%s</code>] "
                "method=<code>%s</code> → <b>%s</b><br/>"
                '<pre style="white-space:pre-wrap;background:#f6f6f6;padding:8px;">%s</pre>'
                "%s%s</li>"
                % (
                    escape(section.name or ""),
                    escape(section.anchor_key or ""),
                    escape(method),
                    escape(status),
                    escape(section.content_final or ""),
                    ("<i>%s</i>" % escape(msg)) if msg else "",
                    diff_html,
                )
            )

        if current_page:
            checklist_parts.append("</ol>")

        if not sections:
            checklist_parts.append(
                "<p><i>No eligible sections "
                "(need status approved/updated, apply_method != none, non-empty final).</i></p>"
            )
            state = "warn"
        elif counts["blocked"] and not (counts["checklist"] + counts["auto"]):
            state = "error"
        elif counts["blocked"]:
            state = "warn"
        else:
            state = "ok"

        self.write(
            {
                "date_run": fields.Datetime.now(),
                "state": state,
                "checklist_html": "\n".join(checklist_parts),
                "log_text": "\n".join(log),
                "count_total": counts["total"],
                "count_checklist": counts["checklist"],
                "count_auto": counts["auto"],
                "count_skipped": counts["skipped"],
                "count_blocked": counts["blocked"],
            }
        )
        summary = (
            "<p><b>Apply run (%s)</b></p>"
            "<ul>"
            "<li>Eligible: %s</li>"
            "<li>Checklist rows: %s</li>"
            "<li>Auto rows: %s</li>"
            "<li>Blocked: %s</li>"
            "</ul>"
            % (
                "execute" if execute else "dry-run",
                counts["total"],
                counts["checklist"],
                counts["auto"],
                counts["blocked"],
            )
        )
        partner = self.user_id.partner_id
        if partner:
            self.message_subscribe(partner_ids=partner.ids)
        self.message_post(
            body=Markup(summary),
            message_type="notification",
            subtype_xmlid="mail.mt_note",
        )
        return True


def _diff_text(old, new):
    return "- %s\n+ %s" % (_norm(old)[:300], _norm(new)[:300])


class CopywritingApplyLine(models.Model):
    _name = "copywriting.apply.line"
    _description = "Content Matrix Apply Line"
    _order = "id"

    run_id = fields.Many2one(
        "copywriting.apply.run", required=True, ondelete="cascade", index=True
    )
    section_id = fields.Many2one("copywriting.section", ondelete="set null", index=True)
    page_id = fields.Many2one("copywriting.page", ondelete="set null", index=True)
    anchor_key = fields.Char(related="section_id.anchor_key", store=True)
    apply_method = fields.Char()
    apply_target = fields.Char()
    content_final = fields.Text()
    status = fields.Selection(
        [
            ("todo", "Todo"),
            ("done", "Done"),
            ("blocked", "Blocked"),
            ("skipped", "Skipped"),
        ],
        default="todo",
        required=True,
    )
    note = fields.Char()
    diff_text = fields.Text(string="Planned diff")
    snapshot_arch = fields.Text(
        string="Pre-apply snapshot",
        help="Field value or view arch before execute (for audit/rollback).",
    )
