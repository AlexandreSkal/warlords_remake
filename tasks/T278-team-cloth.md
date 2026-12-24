---
id: T278
title: The cloth of a unit shows the colour of its side
status: done
implementer: claude
reviewer: claude
branch: claude/T278-team-cloth
depends_on: []
area: [art, gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/**, unreal/scripts/ue/import_light_unit.py, unreal/NOTES.md, tasks/T278-team-cloth.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: in a test match he played blue and his units had a washed
blue, as he wants it. The red enemies wore blue cloth too. The clothes must
show the colour of the side.

## Context

- Confirmed: `M_LightUnit` had one `TeamColor` for every unit, and the drawing
  on the GPU never learned the side. Only plain shapes, flags and the minimap
  used `AWarSide::Colour`.
- One mesh is one batch for all sides, so the colour goes with each instance.

## Requirements

1. The blue stays exactly as it is.
2. Every other side has a cloth as washed as the blue, in its own hue.
3. Both ways of drawing (GPU and a unit's own mesh) show it.
4. No extra batch for each side.

## Acceptance checks

- [x] Tests that fail before: an instance carries its colour, own meshes too;
      a unit of the match wears the cloth of its side.
- [x] A picture of both sides in `L_Match`.

## Implementer report

- `URTSUnitClips::SetCloth` holds the colour; `URTSUnitRenderer::Dye` gives it to
  the instance and to the unit's own mesh; `UWarUnit::BeginPlay` takes it from
  its side. `M_LightUnit` reads it.
- Failed before, pass after: `Warlords.RTSUnits.Renderer`, `Warlords.Game.Base.Start`.
  All 105 tests pass.
- Picture of both sides in `L_Match`: `unreal/captures/t278-team-cloth.jpg`.
- Not checked in a picture: green, yellow, and `warlords.GpuUnits 0`.
- Not done: the flags of the Citadel model. No independent reviewer ran.
