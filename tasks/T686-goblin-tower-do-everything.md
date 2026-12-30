---
id: T686
title: Goblin Tower of the Orcs, from the approved views to the Unreal game
status: done
implementer: claude
reviewer: owner
branch: claude/T686-goblin-tower-do-everything
depends_on: [T633, T667]
area: [art, gameplay]
scope: [content/art/orcs/goblin-tower/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/goblin-tower/**, content/ui/pictures/**, unreal/NOTES.md, tasks/T686-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Goblin Tower, all that is left: stages, 3D, animation, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/goblin-tower`.

## Decisions

- One solid written by script with the kit of the Orcs (`art/models/orcs/buildings/kit/`, T667), as every Orc building: it gives the sides, the
  stages, the light model and the work, so that they cannot disagree. No Tripo, no credits.
- Size: 8 x 8 x 15 m in the model, half of it in the match (`art/pipeline/styles/orcs.md`).
- The finished tower stands on bare feet, without stones. Earth and wedge stones of the foundation are there only during the work.

## Reuse list

| Part | Proposal | From |
|---|---|---|
| Logs, pointed tips, rope, rails | reuse | `kit.log`, `kit.rope` |
| Blue shield with the sign | adapt: a wider iron boss and a rusty rim | `kit.shield` |
| Old shield, pale and black wedges | new by script | its two drawings are cut from the approved `views/body/v001/back.png`; no shield made so far looks like it |
| Beast skull | adapt: head of the staff cut free, muzzle longer, mouth and eyes opened, ivory horns; a second skull of the kit, that of the Orchold is unchanged | `minotaurs/horned-skull model/staff@v001`, `kit/make_skull.py ... ox` -> `kit/ox_skull.npz` |
| Earth and wedge stones of the work | reuse | `kit.heap`, `kit.stone` |
| Platforms, hatch, ladder | new by script | boards and poles of the kit |
| Scaffold, crane | reuse | `kit/site_orcs.py`; the crane lifts logs here |
| Stock | adapt | logs, boards and shields in place of boulders and hides |
| What a destroyed tower leaves | adapt | `ruin()` in `goblin_tower.py` with `kit/ruin.py` of the Beast Pit (T685): cut up by `make_rubble.py` this open tower was only splinters |
| Whole building in high detail | the solid, no Tripo | as the Orchold and the Humans |

## Done and next

- Card: first drawing refused (one post missing), second approved: `picture/card` v001.
- Stages: v001 refused (braces ended under the beams), v002 answers it. First reuse check refused the skull; it now starts from the staff itself.
- Models v001 refused: a split log cut the foot rope, the shields of the rack crossed, `check_backs.py` over its limit. v002, and stages v003 and
  film v002 from the same solid, answer it, with white cut tips, studs, darker rungs and a warmer skull.
- Checks of the solid: scaffold 0 touch, movement 0.04 mm, load of the crane 0 touch, `check_backs.py` 24 of 81,000 rays (0.03 %, limit 0.05 %).
- Pictures of the kit: `pole` is now 512 px; the room holds `wornlog`, `oxskull`, `paletip`, `oldshield1/2`. Nothing else moved.
- Reuse check, stages v002 and `animation/construction` v001 passed. Remarks kept: the blue shield of the rack is almost hidden; the crane of the
  kit carries its load away again; the rack stands empty for a moment.
- In the game: `/Game/Warlords/GoblinTower`, 8,041 / 4,020 / 1,447 triangles by distance, site 16,370, ruin 3,684, own colour on the blue shields.
  `model/assembled` v001 refused: the skull hangs 5 cm past the plot and no test had run since the import. Answered by `over` 0.1 in
  `content/balance/buildings/orcs.json` (the way of the Shaman's Hut) and by v002, with a red tower, the panel of the tower and the arrow slowed down.
- Effects: plain arrows, already in the game (`arrows` in `content/effects/library.json` names the tower). Nothing made for `vfx/attack`.
- Filming a match by script: `?Level=knight` in the map options answers "How strong is the computer?"; without it the match stands still and side 2
  has no colour (grey). `War.Hud bring` counts from the first Dwarven Smith, also one of the computer.
- `model/assembled` v002 approved. Tests in the primary checkout after the import: Orcs, Buildings and all other groups pass, except
  `Wolfrider.Blow` (T677, not of this tower); the screen 38 of 38. Not run, for lack of memory (up to 20 GB): `Hud.Screen.Upgrade`,
  `EyrieUpgrade`, `PalaceUpgrade` and `Level`, which are of other buildings.
- For the owner: mark "Check in the game"; the blue of the shields; a tall crane beside a narrow tower.
- Kept remarks: `check_backs.py` of the stages 0.12 % (limit 0.05 %) from crane and scaffold of `kit/site_orcs.py`, for a task of the kit.
- Owner, 2026-12-30, in the chat: approved for now, so that the models are in place; the owner looks at everything again when all is ready. Step "game" marked on that word.
