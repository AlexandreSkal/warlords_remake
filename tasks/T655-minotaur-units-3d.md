---
id: T655
title: High detail and light models of the six units of the Minotaurs
status: review
implementer: claude
reviewer: owner
branch: claude/T655-minotaur-units-3d
depends_on: [T637, T646]
area: [art]
scope: [content/art/minotaurs/**, content/art/shared-parts.json, art/models/minotaurs/**, art/concepts/minotaurs/**, art/models/barbarians/units/tune.py, art/models/dwarves/hero-bodies/make_light.py, tasks/T646-*, tasks/T655-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/* and model/light of the six Minotaur units in the Hub and approve them or say what to change
---

## Goal

Owner, 2026-12-29 (chat): "aprovado o basilisco, pode seguir pro 3D". Models of the Minotaur, King, Hero, Shaman, Basilisk and Titan from
the approved views, high detail and light, inside the 6,000 triangles of a unit.

## Implementer report

- In the Hub for review: `model/*` and `model/light` of the six units. For the Minotaur they are v002; the game still has his old model.
- Eleven Tripo HD runs, all used at the first try, about 495 credits by the reference table (45 each); the balance cannot be read from
  here. Flail and wheel are made in Blender from their views, no credits.
- Mended without a second run: the second tall horn of the cauldron, the pole of the standard, gloss and colours.
- Light: 5,688 to 5,869 triangles for each unit of 6,000; `verify.py` passes for all six. The 5,688 of the Titan count two bearers and four wheels.
- King and Hero have a body each, against the first plan in `shared-parts.json`; the reason is written there. It cost one run more.
- The approval of the Basilisk (T646) is registered. Its body and views are v003, the same pictures as v002, so that they count as newer than the concept.
- Known: spikes of the flail sit in even rings, the views draw them loosely; one small horn at the back of the crown has a bluish edge in the light model.
- How: `art/models/minotaurs/units/README.md`. Not rigged, not seen in Unreal. No independent reviewer ran.
- Next: approval, then join and rig. For the Titan also ropes and the pose of the bearers.
