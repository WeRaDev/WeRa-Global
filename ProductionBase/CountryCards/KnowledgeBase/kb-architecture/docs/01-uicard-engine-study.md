# UiCard Engine Technical Study (`ycarowr/UiCard`)

**Upstream:** `https://github.com/ycarowr/UiCard` (branch `master`, commit `6e95449`, Unity `2022.3.62f1`, MIT License)  
**evidence_status:** verified (from direct inspection of upstream C# sources, prefabs, and `UiCardParameters.asset`)

## 1. Purpose and Scope
`UiCard` is a lightweight Unity UI presentation and interaction framework for hand-based CCGs (Hearthstone, MTG Arena, Slay the Spire). It deliberately models **card spatial presentation, hand fanning, hover zoom, drag-to-drop zones, draw/discard motions, and live designer tuning**, leaving **turn/combat/effect rules** to an external game controller (as demonstrated in the author's companion MVC repo `ycarowr/SimpleCardGame`).

## 2. Core Modules & Runtime Architecture

| Subsystem | Key Types | Responsibility |
|---|---|---|
| **Parameters** | `UiCardParameters` (`ScriptableObject`) | Designer-tunable visual & timing curves (`Assets/Resources/UiCardParameters.asset`) |
| **Card Entity** | `IUiCard`, `UiCardComponent` | Holds Unity components (`Collider`, `Rigidbody`, `IMouseInput`, `SpriteRenderer[]`), 3 motion drivers, and `UiCardHandFsm` |
| **Card FSM** | `UiCardHandFsm` -> `BaseStateMachine` | Stack-based state machine managing `Idle`, `Hover`, `Drag`, `Draw`, `Discard`, `Disable` |
| **Motion Drivers** | `UiMotionMovementCard`, `UiMotionRotationCard`, `UiMotionScaleCard` | Per-frame `Vector3.Lerp` / `Quaternion.RotateTowards` interpolation with completion callbacks (`OnFinishMotion`) |
| **Piles** | `UiCardPile`, `UiPlayerHand`, `UiCardGraveyard` | Observable collections (`OnPileChanged(IUiCard[])`) managing parenting, selection, and discard transitions |
| **Hand Layout** | `UiPlayerHandBender`, `UiPlayerHandSorter` | Parabolic fan-arc positioning + Z-layer stacking (`OffsetZ = -1`) |
| **Drop Zones** | `UiBaseDropZone`, `UiZoneHand`, `UiZoneBattleField` | Raycast drop targets listening to `IMouseInput.OnPointerUp` |
| **Input Bridge** | `UiMouseInputProvider` (`IMouseInput`) | Wraps Unity `EventSystem` pointer/drag interfaces; requires `PhysicsRaycaster` on `Camera.main` |

## 3. Exact `UiCardParameters` Baseline (`UiCardParameters.asset`)
- `disabledAlpha`: `0.5`
- `hoverHeight`: `1.0`, `hoverRotation`: `false` (snaps hovered rotation to `0`), `hoverScale`: `1.3`, `hoverSpeed`: `15`
- `height` (arc bend drop): `0.12`, `spacing`: `0` (note: C# property setter negates input `spacing = -value` and `SetDefaults()` sets `-2`), `bentAngle`: `20`
- `rotationSpeed`: `20`, `rotationSpeedP2`: `500`, `movementSpeed`: `4`, `scaleSpeed`: `8`
- `startSizeWhenDraw`: `0.05`, `discardedSize`: `0.5`

## 4. Hand Bending & Hover Math (`UiPlayerHandBender` & `UiCardHover`)
1. `fullAngle = -parameters.BentAngle`, `anglePerCard = fullAngle / cards.Length`, `firstAngle = -(fullAngle / 2) + fullAngle * 0.1f`.
2. `pivotLocationFactor = pivot.CloserEdge(...)` returns `+1` for bottom player (P1) and `-1` for top enemy (P2), mirroring fan arc and flipping P2 cards by `zAxisRot = 180`.
3. For card `i`:
   - `angleTwist = (firstAngle + i * anglePerCard) * pivotLocationFactor`
   - `xPos = (pivot.x - handWidth / 2) + i * (CardWidth + Spacing) + CardWidth / 2`
   - `yPos = pivot.y - |angleTwist| * parameters.Height * pivotLocationFactor`
   - Cards in `IsDragging` or `IsHovering` are skipped so layout updates don't snap active user interactions back into the fan.
4. `UiCardHover` snaps hovered Y near the closer screen edge (`edgeY + (halfCardHeight + HoverHeight) * edgeFactor`), flattens Z rotation when `HoverRotation == false`, boosts `sortingOrder` to `LayerToRenderTop (1)`, and restores cached transform values on exit.

## 5. Card FSM Lifecycle & Raycast Trick
- **Draw -> Idle:** `UiCardPile.AddCard()` calls `card.Draw()`, shrinking scale to `startSizeWhenDraw (0.05)` while moving from `deckPosition` to hand slot; when `Movement.OnFinishMotion` fires, `UiCardDraw` calls `Handler.Enable()` -> `UiCardIdle`.
- **Select -> Drag (Critical Raycast Insight):** `UiCardComponent.Select()` blocks P2 cards (`if (!IsPlayer) return`), calls `Hand.SelectCard(this)` which runs `DisableCards()` (disabling colliders on all cards in hand so raycasts pass *through* them), and then pushes `UiCardDrag` (clearing alpha fade while keeping the card's collider disabled!). When the player releases the mouse button over `UiZoneBattleField` or `UiZoneHand`, Unity's `PhysicsRaycaster` hits the drop zone collider underneath the dragged card and calls `PlaySelected()` or `Unselect()`.

## 6. Architectural Gaps & How CountryCards Extends `UiCard`
`UiCard` handles visual hand UX well, but a Hearthstone-2014 game needs 5 extensions built *on top of* `Tools.UI.Card`:
1. **Card Data Binding (`CountryCardModels` + `CountryCardView`):** `UiCardComponent` only has visual sprites, no `id`, `cost`, `attack`, `health`, `type`, `keywords`, or meme flavor. CountryCards binds compiled JSON (`cards.json`) from `data/cards/*.yaml` to each `UiCardComponent`.
2. **Mana Affordability Gating:** `UiCardComponent.Disable()` currently only activates during selection. CountryCards calls `Disable()` / `Enable()` whenever `card.cost > player.mana` (or board is full for minions), preventing illegal plays while preserving hover-inspect if desired.
3. **Minion Board Zone vs Graveyard Routing:** Upstream `UiPlayerHand.PlayCard()` immediately sends every played card into `UiCardGraveyard` (`Discard`). In CountryCards, `CountryZoneBattleField` routes **spells** to resolution + graveyard, **weapons** to the hero weapon slot, and **minions** onto a 7-slot **`CountryBoardZone`**!
4. **Combat & Targeting Reticle:** `UiCard` has no board-minion-to-target targeting or `TauntWall` enforcement. CountryCards pairs `UiCard` interactions with the deterministic rules state (`src/simulate_match.py` in Python/Web, and `CountryMatchController` in Unity).
5. **Memory/Pooling Note:** Upstream README warns each card carries a 6-state FSM instance (`UiCardHandFsm`), so match scenes should pre-warm or reuse card GameObjects via the included `Patterns.GenericPrefabPooler` for long sessions.
