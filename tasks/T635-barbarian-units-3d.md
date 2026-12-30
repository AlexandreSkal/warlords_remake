---
id: T635
title: High detail and light models of the Thrall, Reaver, Rider, War Dog and Titan of the Barbarians
status: done
implementer: claude
reviewer: owner
branch: claude/T635-barbarian-units-3d
depends_on: [T630, T634]
area: [art]
scope: [content/art/barbarians/**, art/models/barbarians/**, art/models/dwarves/hero-bodies/make_light.py, tasks/T627-*, tasks/T630-*, tasks/T635-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

Owner, 2026-12-29 (chat): "Voce twrminou o concept, t position e views para todas as unidades bases e tech tree do barbaros se sim
pode ir para o 3D".

## Context

- All nine units of the race have concept, T-pose or neutral stand, and views. The buildings of the race have no concept yet.
- The Barbarian had his 3D in T634, Minotaur and Eagle are complete, the Pegasus belongs to T607. Done here: the other five.

## Implementer report

- In the Hub, `model/*` and `model/light` v001 of the five units, waiting for the owner. The concepts, gear and views of T630 were
  approved by the agent on the sentence above, steps `gear` and `views` marked.
- Nine Tripo HD runs, all used at the first try, about 405 credits by the reference table (45 each); the balance cannot be read from
  here. The two spears are made in Blender from their views, no credits.
- Put right after Tripo: gloss of the skin of the four men, helmet of the Titan back from orange to bronze (`tune.py`).
- Light: 5,839 to 5,900 triangles for each unit of 6,000; `verify.py` passes for all five. How: `art/models/barbarians/units/README.md`.
- `make_light.py` has a new option `unwrap=`, and the line of T607 that lets it take animals without hands.
- Not rigged, not seen in Unreal. No independent reviewer ran.
- Next: approval, then join and rig (`blender`): two riders on horses, one with wings, and a four-legged animal.
- Approved by the owner on 2026-12-29 (chat): "aprovado tudo, pode seguir com o esqueleto do Reaver e Thrall" (T643).
