---
id: T146
title: Study a living terrain look in Unreal and shortlist paid packs
status: review
implementer: claude
reviewer: claude
branch: claude/T146-terrain-look
depends_on: [T143]
area: [art]
scope: [unreal/**, tasks/T146-terrain-look.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Play L_TerrainLook; judge the grounds; download the free Megascans (needs an Epic login).
---

## Goal

Owner request (2026-12-23): the terrain is ugly and dead. Wanted: grass that
moves, different kinds of ground, black soil for dead land, livelier parts
and small dirt trails, in Unreal 5. Paid packs are fine if a test convinces.
Reference: Game of Thrones: War for Westeros (look only).

## What makes the reference work

Official Steam screenshots (YouTube refused the download of the linked IGN
video, so only its public thumbnails were seen): dark desaturated ground,
clear zones of grass, black soil and trails with ragged edges, wet mud that
glints, short real grass, loose stones, side light.

## Result

`/Game/Warlords/Maps/L_TerrainLook`, CC0 Poly Haven textures plus our own
grass meshes. Build steps in `unreal/NOTES.md`.


### Second round (owner, 2026-12-23)

Lower grass, more kinds of ground, units lit from the front, better fps.

- Grounds: meadow, forest, desert, snow, swamp with pools, lake, black soil,
  joined by trails. Only grounds visible at a pixel are sampled.
- `RTSUnitLight`: a shadowless light on lighting channel 1, only units take
  it, and it turns with the camera. `UnitLightIntensity` on the camera
  component will need a lower value at night.
- Units took a new pose every third frame; removed in the third round.
- Frame time at 1920x1080 (RX 9060 XT, no other editor open):

| Scene | ms |
|---|---|
| 40 units, first round's tall grass | 12.9 |
| 40 units, now | 10.0 |
| - no grass at all | 8.4 |
| - all grass still / mix / all moving | 10.0-10.4 / 10.1 / 10.2 |
| 300 idle units, pose every frame | 30.3 |
| 300 idle units, every 3rd frame (removed) | 20.3 |
| 300 idle units, no animation at all | 12.1 |

The wind is not the cost; the units' bone animation is (CPU). The 22 ms
of the first round was measured with a second editor open.

### Third round (owner's Play test, 2026-12-23)

"As unidades ficam piscando, avançam e voltam." Two defects, both fixed:

- Forward and back: the dwarf's armature object became an extra top bone, so
  Unreal's root lock held the wrong bone and the walk clip carried the body
  2 m ahead and snapped it back. `lock_dwarf_root.py` removes the root track;
  `check_smooth.py`: worst body step was -6123 cm/s, now +156, never back.
- Blinking: `r.Shadow.RadiusThreshold` dropped the shadow of whole rows as
  their size on screen changed with each step. Zero in
  `DefaultScalability.ini`; `shadow_flicker.py`: largest jump 0.70 points,
  now 0.10.
- Every unit poses every frame again: 40 units 10.2 ms, 300 units 32.1 ms.
- Calmer ground ("exagerou um pouco no detalhe"): `DETAIL` 0.45 in
  `terrain_look_ground.ush` (1 = as before) reads textures blurrier and
  lowers bumps; about a third less grass. 40 units: 10.2 to 9.7 ms.
  `unreal/captures/t146-calmer-ground.jpg`, before above, after below.
- Priced, not changed (ms saved of 10): Lumen light bounce 1.1, soft sun
  shadow edges 0.4, ambient occlusion 0.4, reflections 0.2, grass shadows 0.

## Open

- Megascans not tested: the Fab download needs the owner's Epic login, and
  this engine has no Fab plugin.
- Animation on the GPU: T151.
- Only idle units were measured; no fight or marching army.
- Dwarves still need team colour.
- Units walk in this level (nav mesh built headless, the lake is blocked).
  `check_move.py` orders four units to swamp, desert, snow and dead soil:
  all four walk there.

## Paid packs (Fab listings read 2026-12-23, BRL before tax)

- Quixel Megascans mud and soil surfaces: listed free.
- World Forge Landscape Auto Material (5.3-5.9): R$169.72. Puddles, RVT.
  Hand-painted layers not mentioned; ask the seller.
- Advanced RVT Decals: R$67.85. Trails and mud patches; version not listed.
- Strong winds - Grasslands: R$28.24. Listed only for 5.2-5.6.
- Medieval Warzone Environment: R$356.49. Battlefield props; has a demo.
- No listing confirms Linux. Fab refunds need the pack never downloaded
  (14 days; from search excerpts of the policy).

## Review

No independent reviewer ran. Unit light and animation have automation tests; the ground is checked by pictures.
