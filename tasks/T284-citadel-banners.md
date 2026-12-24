---
id: T284
title: The banners of the Citadel show the colour of its side
status: done
implementer: claude
reviewer: claude
branch: claude/T284-citadel-banners
depends_on: [T278]
area: [art, gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/**, unreal/scripts/ue/import_building.py, unreal/NOTES.md, unreal/captures/**, tasks/T284-citadel-banners.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24, after T278: dye the flags of the Citadel model too.

## Requirements

1. The banners take the colour of the side. The blue looks as painted; not the
   washed cloth of the units, which turns brown in the light of the torch.
2. A converted Citadel changes them. The anvil and the pale hem stay.
3. The finished house and the building site both show it.

## Acceptance checks

- [x] Tests that fail before: the model carries the colour; a change of side changes it.
- [x] A picture of a red and a blue Citadel in `L_Match`.

## Implementer report

- `ARTSBuilding::SetBanners` hands the colour to the material; `UWarBuilding::Show`
  calls it, also after a change of side. `import_building.py --look` is new.
- Failed before, pass after: `Warlords.RTSBuilding.Work`, `Warlords.Game.Buildings.Banners`.
- Picture: `unreal/captures/t284-citadel-banners.jpg`. The site was looked at too.
- Left as it was: the blue iron ring of the roof, and the two plain flags in front.
  No independent reviewer ran.
