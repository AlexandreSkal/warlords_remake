---
id: T667
title: Orchold of the Orcs, from the four sides to the Unreal game, five levels
status: review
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

Owner, 2026-12-30, in chat: "take the main base that stands still, look at the references of WBC2 and finish all its levels". The door follows
WBC2 (`BKO1` to `BKO4`): stair and terrace in front, door and pergola in the building's own left wall.

| Part | State |
|---|---|
| Solids of the five levels | done, 10,066 to 12,336 triangles (limit 15,000); door, pergola and arch door on the left wall, a small window in the front of the wing |
| Stages of level 1 (`concept/stage-*`, `views/stage-*` v004) | in review: mound whole, nothing cut by the edge of the picture |
| Sides of levels 2 to 5 (`views/level-2`, `-3` v005, `-4`, `-5` v002) | in review |
| Models (`model/body`, `light`, `stage-*`, `level-N`, `level-N-light`) | in review |
| Films (`animation/construction`, `level-N-upgrade`) | in review, 10 seconds each |
| Ruin of each level | `ruin(level)` in `orchold.py`, 5,863 to 6,928 triangles (limit 7,000) |
| Cards | painted from the WBC2 picture and our model: `picture/card` v001, `upgrade/to-level-2` to `-5` v002 |
| Unreal | in the primary as `BP_Orchold` to `BP_Orchold5`, built by a Kobold, raised to level 5 and destroyed in a match of the Orcs: `model/assembled`, `model/level-N-assembled` v001, in review |
| Effects | none needed: no attack, no spells, its hearth is burnt out. `vfx/attack` stays empty |

## For the owner

1. The solids are plainer, cleaner and more orange than the painted sheets.
2. Is level 1, 16 to 18 m wide, large enough beside the others? In WBC2 it is smaller too.
3. The skull is that of the Minotaur's staff made over: narrower than in the sheet.

## Remarks of the reviewer on the models (none blocks)

Frayed strands cross the rope of the eave posts; the burnt logs read as a black star, brown ash would help; the skulls lack the dark cracks; a thin
gap between hide and first rafter from the ground; colour is 2048 px but normal and ORM are 4096; one triangle without area in stage 2.

## Checks

- `verify_move.py` on all five: worst 0.10 mm. `check_scaffold.py` levels 1 to 4: nothing touches; on level 5 only feet on the hides. `check_backs.py`:
  0.01 to 0.03 % of the rays on all levels (limit 0.05 %), 0.06 and 0.08 % on the two stages of level 1, undersides of the planks of the scaffold.
- What closed the gaps: a roll of hide over the ridge, a log at the upper edge of the wing, the front wall led into the terrace.
- The plot stays 10 x 8; stones and hides reach at most 0.45 m over it at the sides (`over` in `content/balance/buildings/orcs.json`).
- `Hud.Screen.OrcholdUpgrade`: every climb by button and by key, cancelled and asked again, with the meshes of each level.

## How to make it again

`kit/run.py work | show | export | film | ruin orchold <level>` (`kit/README.md`), `publish.sh orchold Orchold <work> stages|views|models|films <levels>`;
frames of `show`: `frame=1.5,0,25` level 1, `frame=2.6,0,29` its stages (0.3 and 0.56), `frame=0.4,0,22.5` levels 2 to 5. Then "Buildings of the Orcs" in
`unreal/NOTES.md`. The level cards: `upgrade-cli.js add orcs orchold upgrade/to-level-N <drawing> --only`; without `--only` it goes on all four.

In the primary on 2026-12-30: build, import of the five with their ruins, `Hud.Screen.OrcholdUpgrade`, `Buildings` and `Orcs.Screen` pass (12.8 GB at the
peak). `play_match.sh --raise` cannot be used for the Orchold: K opens its page and trains a Kobold there; a steps file that asks once per level does it.
No independent reviewer looked at this round; the owner decides in the Hub.
