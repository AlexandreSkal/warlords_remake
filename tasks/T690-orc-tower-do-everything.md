---
id: T690
title: Orc Tower of the Orcs, from the approved views to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T690-orc-tower-do-everything
depends_on: [T633, T665, T667]
area: [art, gameplay]
scope: [content/art/orcs/orc-tower/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/orc-tower/**, content/ui/pictures/**, unreal/NOTES.md, agents/with-ram.py, tasks/T690-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Orc Tower, all that is left: stages, 3D, animation, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/orc-tower`.

## Decisions

- One solid by script with the kit of the Orcs (T667), `art/models/orcs/buildings/orc_tower.py`: sides, stages, light model and work come from the
  same pieces and cannot disagree. No Tripo, no credits.
- 6.7 m wide at the foot, 14.1 m high in the model, half of it in the match. The sides of the finished tower (`views/body` v001) are approved.
- Seven horns, as `wbc2-details.md` and the corner view of the sheet; the straight front view of the sheet shows six.
- Stages at .175 and .337 of the work (`moments`): nothing is on its way then. Field stones and dug earth are there only during the work.

## Reuse list (no Tripo model is made)

| Part | Proposal | From |
|---|---|---|
| Wall of lumpy mud brick, tower and drum | adapt | `shaped_wall` of the kit (Shaman's Hut, T688), now also with given heights of the rows and upright holes; picture `mudwall` of the Prison (T687) |
| Brown foot | reuse | the same wall, `mudwall` darker |
| Seven horns | adapt | `horn` of the kit, more bent, with `rope` round the root and the upper half |
| Ends of beams | reuse | `log` of the kit, pictures `wornlog`, `logend` |
| Thick rope under the drum | reuse | `ring_tube` (Battleyard), thicker |
| Rivets, iron bands, bars, frame of the hatch | reuse | `strap`, `rivet` of the Prison, picture `oldiron` |
| Blue band | new by script | the faces of the wall themselves, lifted off it; picture `paint` (Shaman's Hut) |
| Rim of large bricks, plank floor with hatch, frames of door and windows, door leaf | new by script | boards and beams of the kit; windows and doors of Battleyard, Prison and Shaman's Hut (script pieces) have no frame of thick timber |
| Iron spike and beam in the hatch | reuse | `log` and `beam` of the kit |
| Field stones and dug earth of the work | reuse | `stone` of the kit, picture `mound`, as `earth` of the Goblin Tower |
| Scaffold, crane, load | reuse | `kit/site_orcs.py` |
| Stock | adapt | bricks and logs as the Prison, with horns |
| What a destroyed tower leaves | new by script | `ruin()` through `kit/ruin.py`, as Prison and Goblin Tower |

## Done and next

- Reuse check passed. Its remarks taken over: brown lumpy foot, no board joints in the blue, dark hatch, less orange wood.
- Card: first drawing approved, `picture/card` v001, in the game.
- Stages v001 refused (wall like field stones, a hard line at the foot, grain across the beams, horns of the stock like logs). v002: the wall is cut from
  the approved back view (`clodwall.png`), the foot goes over into it, grain along the beams, curved hollow horns, stock clear of the door.
- Stages v002 passed. Models: v001 (holes at the edge of the top floor) and v002 (slot beside the hatch, red wall inside the windows) refused, v003 passed.
  Film: v001 (load through the wall) and v002 (load through the horns of the stock) refused, v003 passed.
- Remarks left open: slivers of clay beside the door leaf, a thin gap under the ropes of the horns, gaps between the stock bricks, straight edges of the
  pale clay, brighter blue than the concept.
- Boulder: test `Orcs.TowerBoulder` failed first, then `"orc-tower": 60` in `boulders.shooters`.
- `vfx/attack` v001 refused: at a close target the boulder went through the wall. Test `Orcs.TowerRim` failed first; now `rims` in `boulders` of
  `content/effects/settings.json` says how far out and how high it is clear of the tower, and `UWarBoulders::Drawn` takes it over the horns and
  down outside the wall. Only what is seen: time, damage, speed, range and who is hit stay.
- `model/assembled` v001 refused: red was lost on the band. `b.dye` of the design (.55, .97): the painted wall is lighter than the shields the dye counts with, so more colour, not more light.
- The tips of the horns are closed since the Totem (T691): 6,247 triangles, 70 fewer than the approved v003, nothing else changed.
- `model/assembled` v002 passed. Left open: chips of the band turn grey-blue on a red tower, the cut top of the ruin is plain, windows are dark.
- `vfx/attack` v002 refused: at a target closer than 3 m the boulder went through the horns, which reach 2.1 m, and the test did not look there. The
  test now covers them (it failed first); `rims` has four values: past the horns, over them, below them, and how close it may come to the wall there.
- Primary checkout: OrcTower imported with its rubble; all of `Warlords.Game` passed there but `Hud.Screen.Upgrade`, which asks for 22 GB.
- `vfx/attack` v003 passed. Left open: below the horns the edge of the boulder may sink up to 11 cm into the frame of the door at a target at its very
  foot (`wall` 205 instead of 195 would clear it), and nobody is seen throwing.
- The primary checkout has the art and the last C++; every test of `Warlords.Game` passed there but `Hud.Screen.Upgrade`, not run: it asks for 22 GB.
- Waits for the owner: the step `game`.
