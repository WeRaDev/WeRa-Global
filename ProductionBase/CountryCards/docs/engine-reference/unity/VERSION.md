# Unity Engine — Version Reference (`CountryCards`)

| Field | Value |
|-------|-------|
| **Engine Version** | Unity 2022.3 LTS (`2022.3.62f1`, revision `4af31df58517`) |
| **Installed locally** | `NOT DETERMINED` — `Unity` editor binary and `dotnet` CLI are not installed in this CLI environment (`NOT ASSESSED` for local C# compile) |
| **Source of pin** | `client/CountryCards.Unity/ProjectSettings/ProjectVersion.txt` (inherited from `ycarowr/UiCard`) |
| **Target UI stack** | UGUI (`Canvas`, `GraphicRaycaster`, `PhysicsRaycaster`, `TextMeshPro`) via `Tools.UI.Card` |

## Version Guardrails (Prevent Hallucinated Unity 6 APIs)
Because newer training/docs cover Unity 6 (`6000.x`), agents touching `client/CountryCards.Unity/` MUST stay strictly compatible with **Unity 2022.3 LTS**:
1. **NO Unity 6-only APIs:** Do not emit `EntityId` (use `GetInstanceID()` if needed), `Awaitable` (`UnityEngine.Awaitable` arrived in 2023.1+/6.0 — use `IEnumerator` coroutines or `Task` carefully on main thread), or Unity 6 UI Toolkit runtime data binding (`INotifyBindablePropertyChanged` / `DataBinding` in UXML).
2. **Preserve `UiCard` UGUI + Collider Architecture:** `UiCardComponent` relies on `BoxCollider2D`/`Collider` hit-testing and disables card colliders during `Drag` so `UiBaseDropZone` underneath receives raycasts. Do NOT replace `UiBaseDropZone` with Unity 6 UI Toolkit pointers without an explicit ADR.
3. **Wire-Format `JsonUtility` Contract:** Unity `2022.3` built-in `JsonUtility` binds by **exact public field name** and does not deserialize top-level arrays or dictionaries. All DTOs in `Assets/Scripts/CountryCards/CountryCardModels.cs` must match `src/export_uicard_data.py` JSON wrapper objects (`cards`, `classes`, `us_deck`, `ru_deck`, `ui_card_parameters`).
4. **Never Hand-Edit Scene/Prefab/Asset GUIDs Blindly:** Do not alter `.meta` GUIDs or hand-edit `.unity`/`.prefab` YAML if Unity Editor is open. When Unity Editor is absent (`NOT ASSESSED`), keep existing `fileID`/`guid` links untouched and restrict edits to `Assets/Scripts/CountryCards/*.cs` and `Assets/Resources/CountryCards/*.json`.
5. **Input System Check:** `UiCard` uses `UnityEngine.Input` / `IMouseInput` (`Tools.UI.Card`) out of the box in `2022.3.62f1`. Do not introduce `UnityEngine.InputSystem` calls unless `com.unity.inputsystem` is verified in `client/CountryCards.Unity/Packages/manifest.json`.
6. **Hot-Path & GC Hygiene:** Cache `GetComponent` references in `Awake()`, avoid LINQ/allocations inside `Update()`, and use `== null` (not `is null`) for UnityEngine `Object` null checks.
