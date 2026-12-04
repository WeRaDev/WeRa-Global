# CLAUDE.md
Compatibility shim pointing to canonical repository governance (`AGENTS.md`).

- **Canonical instructions:** Read `AGENTS.md` (and `WARP.md` / `SOUL.md` for governance and content ethics).
- **Project configuration:** Read `project.yaml` (`modes.rigor: minimal`, `modes.automation: guided`, `features.read_guard_kb: 40`).
- **Playable brief:** Read `design/game-brief.md` before changing gameplay or `UiCardParameters`.
- **Session memory:** Read only the `<!-- STATUS -->` and `<!-- CHECKPOINT -->` blocks of `production/session-state/active.md` first after compaction or `/clear`.
- **Token-saving probes:** Prefer `python -m src.studio_probe status|coverage|balance|sections` over whole-file reads of large YAML or KnowledgeBase files.
- **Unity pin:** Read `docs/engine-reference/unity/VERSION.md` (`Unity 2022.3.62f1`) before writing Unity C#.
