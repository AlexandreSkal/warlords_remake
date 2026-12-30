---
id: T667
title: Orchold of the Orcs, from the four sides to the Unreal game, five levels
status: blocked
implementer: claude
reviewer: owner
branch: claude/T667-orchold-do-everything
depends_on: [T633, T665]
area: [art, gameplay]
scope: [content/art/orcs/orchold/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/orchold/**, unreal/scripts/**, unreal/NOTES.md, content/balance/buildings/orcs.json, tasks/T667-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Orchold with its five levels, all that is left: views, 3D, animation, Unreal, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/orchold`.

## Decisions

- One solid written by script, as for the Humans (T607), gives the sides, the stages, the light models and the work, so sides and levels
  cannot disagree. Its pieces and materials are a kit for all buildings of the Orcs: `art/models/orcs/buildings/kit/`.
- Sizes: the table in `art/pipeline/styles/orcs.md` (20 x 16 m, 12 to 20 m high in the model, half of it in the match).

## Reuse list (before Tripo)

`art-cli.js step` gives no `REUSE` line for the Orchold. `parts skull horn log rope shield crane wheel boulder` looked through.

| Part | Proposal | From |
|---|---|---|
| Work: hours of every piece, treadwheel crane, scaffold, stock, shader code, export, film | adapt | `art/models/humans/buildings/` (T607), same scripts; squared timber becomes raw poles |
| Logs, posts, rails, ladders, ramp, pergola, stair | new in Blender by script, no credits | `asba model/log` is one smooth trunk of a ram, 12 kinds of length are needed here |
| Rope windings | new by script | `dwarf-runner model/rope` is a coil on a belt |
| Hide roofs, straw cones, mound, brick walls, boulders, horns | new by script | tusks (Trading Post), `lumps()` and straw (Eyrie) exist but do not look like these; no credits |
| Fireplace, doors, windows, turrets | new by script | drawings of the kit; no credits |
| What a destroyed Orchold leaves | reuse | `unreal/scripts/blender/make_rubble.py` |
| Shield with the sign of the horde | new by script, flat round board with a drawing | the shields made so far carry signs of other races |
| Beast skull | adapt (`kit/make_skull.py`) | `minotaurs/horned-skull model/staff@v001`; the reviewer refused a new one from Tripo. No credit spent |
| Whole building, five levels, high detail | the solid of the script, no Tripo | as the Humans and the clay Citadel: five loose Tripo models cannot share walls from level to level |

## Done and next

| Part | State |
|---|---|
| Four sides, level 1 (`views/body` v004) | approved by the reviewer |
| Half built (`concept/stage-2` v003) | approved by the reviewer |
| Foundation (`concept/stage-1`, `views/stage-1` v003), sides of half built (`views/stage-2` v003) | refused a third time, **stopped**: a wedge missing in the mound, uneven top, treadwheel cut by the edge of the picture. All mended in the code since, not published |
| Sides of levels 2 and 3 (`views/level-2`, `views/level-3` v004) | refused a third time, **stopped**, see "For the owner". Slits in the terrace, holes under the ridge and a floating brick corner are mended in the code, not published |
| Model of level 1 | `body`, `light`, `stage-2` v003 approved by the reviewer; `stage-1` waits for its drawing |
| Films and Unreal | not begun: the building comes into the game with the work that raises it, and that shows the refused foundation; levels 2 to 5 wait for the door |
| Effects | none needed: no attack, no spells, its hearth is burnt out. `vfx/attack` stays empty |

The code builds all five levels, their works and light models already (9,749 to 11,952 triangles, limit 15,000).

## For the owner

1. **Door of levels 2 to 5: front or left side?** The front drawings show door and pergola in front; the corner drawings and WBC2 have them on
   the building's own left. The solids follow the front drawing. The answer decides the sides, models, works and Unreal of levels 2 to 5.
2. The solids are plainer, cleaner and more orange than the painted sheets.
3. Is level 1, 16 to 18 m wide, large enough beside the others?
4. The skull is that of the Minotaur's staff made over: narrower than in the sheet.

## Remarks of the reviewer on the models (none blocks)

Frayed strands cross the rope of the eave posts; the burnt logs read as a black star, brown ash would help; the skulls lack the dark cracks; a thin
gap between hide and first rafter from the ground; colour is 2048 px but normal and ORM are 4096; one triangle without area in stage 2.

## Checks

- `verify_move.py` on all five: worst 0.11 mm. `check_scaffold.py` levels 1 to 4: nothing touches; on level 5 only feet on the hides. `check_backs.py`
  level 1: 67 of 194,059 rays, below the limit of 0.05 %.
  Levels 2 to 5 have 0.05, 0.08, 0.13 and 0.08 %, mostly undersides at the edges of the hides: over the limit, look at them before those models go to review.
- The scripts of the Humans are shared and were changed: their Stables come out the same (points to 1e-14, pictures to 4e-5).
- `npm test` in `hub/`: 414 pass.

## How to go on

1. `kit/run.py work orchold <level> <work>`, `show`, `export glb` (`kit/README.md`), then `art/concepts/orcs/buildings/publish.sh orchold Orchold <work> views 1`
   for the mended stages. Frames of `show` that cut nothing: `frame=1.5,0,25` finished level 1, `frame=2.6,0,29` its stages (moments 0.3 and 0.56,
   views `sheet-front sheet-corner sheet-back body-*`), `frame=0,0,22.5` levels 2 to 5. Source pictures: `warlords-media/art/orcs/buildings-kit/img/`.
2. After the answer about the door: move it in `orchold.py`, sides of levels 2 and 3 again, then models and films, then Unreal ("Buildings of the Orcs" in
   `unreal/NOTES.md`). T666 is on `main`, so the Orchold can be looked at in a match of the Orcs.
