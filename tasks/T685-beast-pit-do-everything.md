---
id: T685
title: Beast Pit of the Orcs, from the four sides to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T685-beast-pit-do-everything
depends_on: [T633, T665, T667]
area: [art, gameplay]
scope: [content/art/orcs/beast-pit/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/beast-pit/**, unreal/scripts/**, unreal/NOTES.md, content/ui/pictures/**, tasks/T685-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Beast Pit, all that is left: stages, 3D, construction film, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/beast-pit`.

## Decisions

- One solid written by script with the kit of the Orcs (T667): `art/models/orcs/buildings/beast_pit.py`. No Tripo, no credit: sides, stages,
  light model and work come from the same pieces and cannot disagree.
- 14 x 12 x 8 m in the model (`art/pipeline/styles/orcs.md`), half of it in the match. The ground of the match has no holes: the pit is a ring
  wall of earth, low in front and high behind, as on the approved sheet.

## Reuse list (before the pieces are drawn, and in the place of Tripo)

| Part | Proposal | From |
|---|---|---|
| Horns and tusks, 16 | reuse | `horn()` of `art/models/orcs/buildings/kit/kit.py` with its picture `horn` (Orchold, `orcs/orchold model/light@v003`) |
| Short posts with rope, 9 | reuse | `log()` and `rope()` of the kit; end grain `logend` |
| Boulders, stones of the ramp and at the feet of the dens | reuse | `stone()`, `stones()` of the kit |
| Dark weathered stubs in front on the right | adapt | `horn()` with the picture `greylog` |
| Ring wall of earth | new by script | `heap()` is filled, `masonry()` straight and thin; this is a thick round ring with dens. Pictures `clay`, `mound` of the kit |
| Floor of the pit | adapt | the earth floor of `heap()`, uneven and highest at the wall |
| Body of the ramp under its stones | new by script | plain slope with the picture `stone` |
| Blue arches of the dens, 2 | adapt | the arch of blocks of `door()` in the kit, uneven, in the picture `blue` (team colour) |
| Iron chain between the posts | adapt | the link of `minotaurs/minotaur model/flail@v001` (`make_flail.py`), now `chain()` in the kit |
| Gnawed bones, old straw on the floor | new by script | pictures `bone`, `straw` |
| Scaffold, crane, load, stock of the site | reuse | `kit/site_orcs.py` |
| Hours of the pieces, shader code, export, film | reuse | `art/models/humans/buildings/` through `kit/run.py` |
| What a destroyed one leaves | new by script | `ruin()` of `beast_pit.py` through `kit/ruin.py`: `make_rubble.py` leaves loose shards of a building that is open above |
| Whole building from Tripo | no | the solid gives the same and no credit is spent |

The first list called arches and chain new; the reviewer refused that, both lines are as it said.

## Done and next

- Stages (sheets and sides): v002 refused (holes at the foot of the dens, upper logs on air), v003 approved. Card v001 approved at once.
- Models: v001 passed, but the solid changed after it; v002 refused (the straw was grey discs); v003, loose blades, approved, all four slots.
- After the first look in the match: broader flat cobbles on the ramp, and `b.dye` lifts the colour of the side on the dark arches (Unreal only). Models and film v004, approved.
- Film: v001 refused (dark panels through the wall, stakes out of the finished wall), v002 passed, v003 (new straw) approved.
- Checks of the solid: scaffold 0 touch, movement 0.02 mm, `check_backs.py` 18 of 82,387 rays, 10,364 triangles, at most 14,783 in the work.
- VFX: the Beast Pit has no attack and no spell (`content/balance/buildings/orcs.json`), so `vfx/attack` stays empty.
- In the game: `model/assembled` v001 approved at once. The ruin was not photographed in a match, only measured and tested.
- Remarks kept, none blocks: a slit of 5 cm under the top of the wall at both sides of the ramp, red-brown blades in the straw, the ramp of sharp stones where
  the concept has flat ones, at 0.07 of the work grass shows in the rising floor, the load of the crane brushes a stake at about 0.16 and 0.25.
- Unreal: `/Game/Warlords/BeastPit` in the primary checkout, 10,364 / 5,181 / 1,866 triangles, five simple shapes, its own ruin (6,037). In a real
  match of the Orcs a Kobold built it by true clicks (`key B`, card, ground); its page K shows Wolfrider, Basilisk, Wolfpack and Rabies. Pictures
  and film: `model/assembled` v001. Building by card and by key is covered for all Orc buildings in `WarOrcsTest.cpp`.
- Tests in the primary after the import: `Warlords.Game.Buildings` and `Warlords.Game.Orcs` all pass. The rest of `Warlords.Game`, with
  `Hud.Screen.Upgrade` (22 GB), was not run by this task. Hub: 414 pass.
