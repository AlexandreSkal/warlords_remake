---
id: T290
title: Arrow trails and the owner's decisions on blood and bodies
status: review
implementer: claude
reviewer: claude
branch: claude/T290-arrow-trails
depends_on: [T280]
area: [gameplay, hub]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/**, unreal/scripts/**, content/effects/**, hub/public/pages/effects.js, hub/e2e/**]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch the arrow films at /game/effects and try Blood in the pause menu
---

## Goal

The owner (2026-12-24) accepted the five suggestions of T280 and asked for the
arrow trail.

## Requirements

1. A thin pale line behind arrows and bolts.
2. Blood: "some" by default, none, some or much in the pause menu, remembered.
3. The dead lie 30 seconds, at most 200, once their cost is known.
4. Daemons bleed black, spiders green. No bodies in pieces.

## Acceptance checks

- [x] Tests of trail, colours, bodies, menu and sleeping dead failed first and pass now.
- [x] The whole suite `Warlords` passes, the match of two computers with it.
- [x] Films watched.

## Implementer report

- Trail: one instance for a whole flight, `M_FxTrail`, `fx_trail_place.ush`.
- 200 bodies cost 3 to 8 ms a frame at first: the engine went on ticking the
  dead. `URTSUnitMovement` now puts them to sleep; after that the difference is
  lost in the noise of a busy machine (`unreal/scripts/ue/time_bodies.py`).
- For the rules a dead unit still leaves the match after 6 seconds; only its
  figure stays. With both at 30 seconds the match of two computers did not end.
- The effects took 0.02 ms a frame of the game thread with 400 units fighting.
- Not measured on a quiet machine, nor with 1,600 units.
- Quasit and Spider have no model yet: their colours are filmed on plain figures.

## Review

Own review only; no independent critic has seen it.
