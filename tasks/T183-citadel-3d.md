---
id: T183
title: Dwarf Citadel level 1 in 3D, with its construction stages and animation
status: done
implementer: claude
reviewer: claude
branch: claude/T183-citadel-3d
depends_on: [T173]
area: [art]
scope: [art/models/dwarves/citadel/**, art/concepts/dwarves/citadel/**, content/art/dwarves/citadel/**, PROGRESS.md, AGENTS.md, tasks/T183-citadel-3d.md, tasks/T173-citadel-concept-and-stages.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 2
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

Owner (2026-12-23), after approving the concept, sides and stages: "pode
refazer os lados dos estágios e começar o 3D".

## Requirements

1. High detail model from the approved four sides.
2. Light finished model within the building limits, bricks kept.
3. Stages 1 and 2 cut from the same walls, orderly site, one medieval crane.
4. Construction animation from empty ground to finished.

## Acceptance checks

- [x] `art/models/dwarves/citadel/verify.py` passes.
- [x] Models, stages and film are in the Hub with honest verdicts.
- [x] Owner approves.

Not in this task: Unreal (step 8), work clips for dwarves.

## Owner review 3 (2026-12-24): approved, with one correction

"quem faz a construção são os Smith ... altera a imagem desse anão que está
ajudando. E aí sim está aprovado, pode ir para Unreal."

Done: Dwarven Smiths in `animation/construction` v006 and in the pictures of the
stages v003, with clips of building work (`smiths.py`). Recorded as approved with
the correction, as the owner said. The Smiths are a stand-in made from the
approved concept until the unit has its own model. Unreal goes on in T199.

## Owner review 2 (2026-12-23): much better, fewer torches

Take out the three fires on the roof and leave only the chimney, the barrels and
the trapdoor; take out the two torches by the door and the two on the towers.
Only the two at the back stay.

Done: `model/light` v003 and `animation/construction` v005, in review. The two
crates on the roof went too. 11,632 triangles, building mesh 31,162. Stages 1 and
2 never had torches, so v002 stays.

## Owner review 1 (2026-12-23): changes

The central tower looks flattened, like a cylinder: open it at the base. Two
kinds of texture show above the windows. Bricks look superficial: use a more
realistic texture, War for Westeros as the reference. More care and detail:
torches, something that makes sense on the roof, light from the windows; make it
more alive and more connected to its surroundings.

## Implementer report 2

- `model/light`, `model/stage-1`, `model/stage-2` v002 and
  `animation/construction` v004, in review.
- Body is a cone (5.4 m to 3.4 m radius), still 14 m wide. Walls rebuilt brick
  by brick from a CC0 scan; each course closes its own circle, so no seam.
- New: six wall torches, lit windows and slits, roof with three braziers, forge
  chimney, trapdoor, crates and barrels; beam ends, steps, banners, barrels,
  stones and grass at the foot.
- `verify.py`: 15 checks pass, with new ones for the cone, closed courses and
  the tones. No independent reviewer ran.
- Known flaws: flames do not move and the chimney has no smoke (particles, in
  Unreal); domes still fly without the crane; no work clips for the dwarves;
  the building mesh has 32,614 triangles.

## Implementer report 1

- `model/body`, `model/light`, `model/stage-1`, `model/stage-2` v001 and
  `animation/construction` v003, all in review. How it is made and the counts:
  `art/models/dwarves/citadel/README.md`.
- `verify.py`: all checks pass (width, height of each stage, nothing of the
  site left at the end, no brick laid on air, one crane per stage).
- Tripo: one run, HD v3.5 multiview with 4K picture (reference price 30 + 20 +
  5 credits; the account's real charge was not checked).
- Known flaws: domes fly without the crane; no work clips for the dwarves; the
  body stands out more to the front than in the concept picture; two brick
  seams beside the gate tower.
- No independent reviewer ran. Unreal is step 8, after the owner approves.
