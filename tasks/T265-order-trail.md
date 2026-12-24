---
id: T265
title: Show the way of the orders, and spare what is being converted
status: review
implementer: claude
reviewer: claude
branch: claude/T265-order-trail
depends_on: [T256, T255, T258]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, unreal/scripts/ue/check_hud.py, content/mechanics-map/**]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: play with it, and decide the range (card combat/attack-range)
---

## Goal

From the owner's first match in Unreal (2026-12-24): an order must be seen on
the ground, a chain of orders with Shift must show its way, and soldiers must
not attack a base that their hero is converting.

## Requirements

1. A click that gives an order leaves a short mark where it goes, coloured by
   the kind of order.
2. While Shift is held, a light dashed line shows the way of the selected units
   through all their orders, with a mark at each, along the real path.
3. Shift also queues Convert, Hold and spells (they dropped the queue).
4. Units, towers and buildings do not choose by themselves a building that
   their side is converting. An attack order of the player still counts.
5. The cards are in `content/mechanics-map/`, with links.
6. Check the range of the Tower and the Crossbow against WBC2 and report. No
   value changes without the owner.

## Acceptance checks

- [x] Tests that failed before and pass after, for 2, 3 and 4.
- [x] Pictures of the mark and of the way in the real map.

## Implementer report

`WarHud::Routes` works out the stops, `AWarScreen::PaintRoutes` and `PaintMarks`
draw them; `UWarEconomy::IsBeingTaken` is asked by `UWarCombat::Worth`, so it
holds for every fight a unit or tower begins by itself. New tests
`Combat.SparesConverted`, `Hud.Routes` and more in `Hud.Screen.Orders`, all
failing first. Pictures: `HUD_TRAIL=1 unreal/scripts/check_hud.sh <folder>`.

Range: the values equal WBC2 (Tower 12, Crossbow 10; one cell more to strike).
One cell is 2 m, so 26 m and 22 m from edge to edge. The view makes it look
larger: see the question on the card. Nothing was changed.

Not done: Alt in front of the queue, Shift+Esc; a conversion still waiting in
the queue does not spare its target; the way is not shown to a network client.

## Review

No independent critic has reviewed it.
