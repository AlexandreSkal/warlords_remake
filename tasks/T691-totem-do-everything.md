---
id: T691
title: Totem of the Orcs, from the approved views to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T691-totem-do-everything
depends_on: [T633, T666, T667]
area: [art, gameplay]
scope: [content/art/orcs/totem/**, content/art/shared-parts.json, art/models/orcs/buildings/**, art/concepts/orcs/buildings/totem/**, content/ui/pictures/**, unreal/**, tasks/T691-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Totem, all that is left: stages, 3D, animation, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/totem`.

## Decisions

- One solid written by script with the kit of the Orcs (`art/models/orcs/buildings/totem.py`), as every Orc building: sides, stages, light
  model and work come from one place and cannot disagree. Only the skull is a model of its own.
- 6 x 5 x 12 m in the model, half of it in the match (`art/pipeline/styles/orcs.md`).
- Six horns at the foot, as `wbc2-details.md` and the approved sheet have them. The approved sides (`views/body` v001) show only four and hide
  the one at the front; the sheet decides.

## Reuse list

| Part | Proposal | From |
|---|---|---|
| Six horns at the foot, spikes of the neck | reuse | `kit.horn`, picture `horn` |
| Post | adapt | `kit.log` made thick, with cracks cut in; picture `wornlog` or `log` |
| Rope round the neck and round each spike | reuse | `kit.rope`, picture `rope` |
| Blue band | reuse | picture `blue` of the kit on a ring round the post |
| Stones, earth at the foot | reuse | `kit.stone`, `kit.heap` |
| Ogre skull: round high brain case, brow, open eye holes with a small ember, two rows of large teeth, long pointed chin | new, one Tripo model | `orcs/titan-orc model/standard@v002` has a skull with a low brain case, two horns, ears of bone, filled eyes, one row of teeth and no lower jaw or chin; made to be seen at 0.4 m, here it is 3.9 m high. The beast skulls of the kit (`skull.npz`, `ox_skull.npz`) are of an ox |
| Scaffold, crane, stock, work, export, film | reuse | `kit/site_orcs.py`, `art/models/humans/buildings/` |
| What a destroyed Totem leaves | reuse | `kit/ruin.py` with the same pieces |

## Done and next

| Part | State |
|---|---|
| Skull | one Tripo run (`make_ogre_skull.py` cuts it to 4,379 triangles, `ogre_skull.npz`), for the Bone Walls too |
| Solid, work, checks | light model 10,381 triangles (limit 15,000); at most 14,738 at once in the work; scaffold 0 touch; movement 0.02 mm; backs 10 of 27,981 rays |
| Sides | `views/body` refused twice (torn eye holes, a spike tip, loose sling; then the ragged edge of the brain case), v005 approved by the reviewer |
| Construction stages | stage 1 v003, stage 2 v004 approved; the slings had gone into the skull and the shoulder of the trunk |
| 3D, film of the work | film v002 refused (sling of the skull off the bone, one length of trunk too many); all v003 approved |
| Card | `picture/card` v001 approved, after a first painting was refused (spikes painted as ears), in the game |
| Effect | the lightning of the Titan, `lightning` in the library; ours is only where it leaves: the eyes of the skull, row `totem` in `leaves` of `missile-flight.json` |
| Unreal | `/Game/Warlords/Totem`: 10,381 / 5,190 / 1,868 triangles by distance, five simple shapes, work by `Progress`, own ruin, colour of the side on the band (lifted with `b.dye`, red was lost on the brown wood). `model/assembled` v001 approved by the reviewer |
| Lightning | `vfx/attack` v001 and `model/assembled` v002 refused: the beam crossed the skull at a target to the side, ended over a flier, and stopped in the air when it missed. Now a building's missile leaves along its own front, on the side of its target (third column of `leaves`, `UWarCombat::LeavesAt`, test `Orcs.Towers`, 24 directions); the beam ends in the chest as the clip shows it and stays there until it is gone (`URTSUnitRenderer::Chest`, `UWarEffects::Hold`, 2.7 microseconds a frame for each beam; the next versions, v002 and v003, were refused because the end stood still) or in the ground (`UWarEffects::BeamEnd`, test `Effects.Lightning`). The end holds for the Titans at fliers too. Damage, range and speed are as they were |
| Match | `vfx/attack` v003 and `model/assembled` v004 approved by the reviewer |
| Primary checkout | imported, built and tested: `Orcs`, `Effects`, `Combat`, `Buildings`, `Titan`, `RTSUnits.Renderer`, 106 ok; not run there: the other tests of the screen |
| Next | the owner looks at it in the game and marks the step `game` |

Remarks of the reviewers, not blocking: hair-thin slits at the neck between jaw and rope; the embers of the eyes are dim by day; the forehead burns to white
for a moment at each strike; the glow of the beam shows a straight edge on the cheek as it fades; the light on the ground shows one frame before the beam.
The frame time of a whole battle was not measured (`time_battle.sh` wants the machine for itself); only the new code was, 2.7 microseconds for each beam.
