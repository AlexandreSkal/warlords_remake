---
id: T156
title: Show selection as rings on the ground, without text
status: review
implementer: claude
reviewer: claude
branch: claude/T156-selection-rings
depends_on: [T146]
area: [gameplay, art]
scope: [unreal/**, tasks/T156-selection-rings.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Play L_TerrainLook, select one, some and all units, and judge the rings.
---

## Goal

Owner request (2026-12-23): selecting units prints "selected" on each one.
No text, however many are selected, and show selection as Game of Thrones:
War for Westeros does.

## What the reference does

Seen in the official Steam trailer: a thin off-white ring on the ground under
each soldier; rings that overlap merge into one outline; no text. Heroes have
an ornate ring and each squad one small health bar.

## Result

- No "selected" text and no "SELECTED: N" counter. The drag box stays.
- One ring per selected unit, merged where they overlap, not painted over
  bodies, at least about two pixels wide at any zoom.

## Validation

- Test `Warlords.RTSSelection.Rings` failed on a stub, passes now, with the
  two older tests.
- `check_selection.py`: 40 of 40, 9 of 9 and 0 selected; pictures looked at,
  also while walking.
- `ring_shimmer.py`: 31.9 % of ring pixels jumped between frames before the
  jitter fix, 1.2 % after (0.2 % for the same pixels without rings).
- Frame time: 40 units 8.7 ms, selected 9.1 ms; 300 units 29.9 ms, selected
  30.6 ms.

## Out of scope

Hero ring, squad health bar, squad panel and the red ring on enemies: they
need squads, health and teams in the Unreal project.
