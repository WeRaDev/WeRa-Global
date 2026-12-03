# ADR 0002: Adopt `ycarowr/UiCard` (MIT) as CountryCards UI/Hand Engine

## Status
Accepted

## Date
2026-03-26

## Context
CountryCards has a frozen Hearthstone-2014-inspired ruleset (`ADR 0001`), a 261-card validated YAML catalog (including complete 25-card US Paladin, 25-card RU Warrior, and 153-card Global Neutral sets), and a deterministic Python match simulator (`src/simulate_match.py`). To ship an interactive client without reinventing Hearthstone-style curved hand layout, drag-and-drop card zones, hover zoom, and draw/discard transitions, we evaluated `https://github.com/ycarowr/UiCard`.

## Decision
- Vendor the MIT-licensed `ycarowr/UiCard` Unity 2022.3.62f1 engine cleanly under `client/CountryCards.Unity/` (excluding README preview GIFs and historical `.unitypackage` archives to keep repository weight small, and preserving `LICENSE` + `THIRD_PARTY_NOTICES.md`).
- Build a CountryCards C# integration layer (`Assets/Scripts/CountryCards/`) that consumes compiled JSON exports from our canonical YAML card database (`src/export_uicard_data.py`), adding card metadata binding, mana-affordability gating, and Minion-to-Board vs Spell-to-Graveyard routing on top of `Tools.UI.Card`.
- Also expose a live, zero-install playable browser client (`client/web/` + `src/serve_uicard_web.py`) implementing the exact `UiCardParameters` + `UiCardHandFsm` + `UiPlayerHandBender` + `DropZone` mechanics backed by the Python US-vs-RU rules engine, so developers without Unity Editor installed can test and tune the `UiCard` experience immediately.

## Alternatives considered
- **Build custom Unity UI from scratch:** Slows client iteration and duplicates solved hand-bending / FSM code.
- **Unity-only with no local runtime:** Blocks testing and gameplay verification on machines where Unity Editor is not installed.
- **Embed nested `.git` submodule for UiCard:** Prevents modifying/extending prefabs and resources cleanly inside the native repo.

## Consequences
### Positive
- Clean separation of concerns: YAML + Python remain canonical rules/balance truth; `UiCard` + C#/Web layers remain pure presentation/interaction consumers.
- Designer parameters (`UiCardParameters`) are shared across both Unity (`UiCardParameters.asset`) and the live web tuner.
- Full MIT attribution and third-party notices remain explicit.

### Negative
- Two client projections (Unity C# + Web JS runtime) must stay aligned via shared exported JSON schemas (`cards.json`, `ui_card_parameters.json`).
- Unity project compilation requires Unity 2022.3.62f1+ externally (not installed in the current CLI environment).

## Validation plan
- `python -m src.export_uicard_data` deterministically generates valid Unity JSON payloads from YAML.
- `python -m pytest -q` verifies card catalog integrity, exporter outputs, simulator rules, and web runtime API endpoints.
- Web runtime smoke test confirms drawing, hovering, dragging/playing US vs RU cards against the live rules engine.
