# Claude Code Game Studios (`CCGS`) Cost-Effective Architecture Study

- **Upstream studied:** `https://github.com/Donchitos/Claude-Code-Game-Studios` (`v1.3.0`, MIT License, author Donchitos)
- **Goal for CountryCards:** Adopt the specific mechanisms that cut LLM token burn, prevent rework/hallucinations, and reach playable builds faster—without importing 49 unused role files or 75 generic multi-engine skills.

## Proven High-ROI Cost Drivers in CCGS
1. **Minimal rigor default + targeted overrides (`project.yaml`):**
   - CCGS measured `minimal` (1 brief, 0 min upfront overhead) vs `standard` (30 docs, 58 min before first game code) and found heavy upfront paperwork cost dramatically more while ranking lower in blind playtests.
   - CountryCards adopts `modes.rigor: minimal` + `docs.density: terse` as default, keeping `workflow_overrides.system_overrides` stricter only for `match-rules` (`standard`) and `card-balance` (`full`).
2. **Deterministic CLI probes instead of whole-file LLM reads (`src/studio_probe.py`):**
   - CCGS rule: *"The cheapest context saving is not summarising a document, it is not reading it at all."*
   - Deterministic scripts emit compact TSV/JSON facts (`status`, `coverage`, `balance`, `sections`, `read-check`, `web-check`) in <500 tokens instead of loading 261 YAML cards or 1,100-line Python files repeatedly.
3. **40 KB Read Guard (`.claude/hooks/validate-read.py` + `studio_probe read-check`):**
   - Refuses unbounded whole-file reads of large card catalogs or KB files (`>40 KB`) and returns line-numbered headings/card IDs so the next read targets only the needed range.
4. **Bounded Session Checkpoint (`production/session-state/active.md`):**
   - Splits machine-read `<!-- CHECKPOINT -->` (<25 lines, overwritten) from narrative history (rotated past 200 lines) so cold resume costs ~200 tokens instead of re-reading git history or full chat threads.
5. **Model Tier Routing (`auto-efficient` / `auto` / `auto-genius`):**
   - Read-only probes, formatting, and schema checks -> efficient/fast tier (`auto-efficient` / `haiku`).
   - Feature code, card authoring, balance tuning, UI -> standard/default tier (`auto` / `sonnet`).
   - Cross-system ADRs, phase gates, security audits -> high-reasoning tier (`auto-genius` / `opus`).
6. **Engine Version Pinning (`docs/engine-reference/unity/VERSION.md`):**
   - Pins exact `Unity 2022.3.62f1` (`UiCard` host) and `JsonUtility` wire constraints so agents do not hallucinate incompatible Unity 6 APIs.
7. **`card-battler` Feel & Keep-Pin Discipline (`design/game-brief.md` + `client/web/`):**
   - `Keep` pins link beloved feel parameters (`UiCardParameters`) to `data/ui_card_parameters.json` / `client/CountryCards.Unity/Assets/Resources/CountryCards/ui_card_parameters.json` so tuning passes never silently regress feel.
   - Playable web UI surfaces `read-any-card` hover keyword explanations, `telegraphed-intent` incoming enemy damage, and `one-at-a-time` action banners.
8. **Fail-Closed `NOT ASSESSED` Verification:**
   - Checks that cannot run (e.g., Unity Editor compile on a headless macOS box, or headless browser screenshot if Chromium is missing) explicitly report `NOT ASSESSED` with why—never fake green passes.

## What We Intentionally Did NOT Import
- 49 generic studio role prompts and 75 multi-engine (`Godot`/`Unreal`/`itch`/`steamcmd`) skills/templates: incompatible with WeRa Global's lean `AGENTS.md`/`SOUL.md` governance and `security/agents/components.lock.json`, and would bloat session context.
