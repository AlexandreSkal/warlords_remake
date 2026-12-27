---
id: T524
title: Titan (Dwarf), second light model after the owner's note
status: review
implementer: claude
reviewer: claude
branch: claude/T524-titan-light-retake
depends_on: [T522]
area: [art]
scope: [content/art/dwarves/atdx/**, art/models/dwarves/atdx/light/**, tasks/T524-titan-light-retake.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the light model of the Titan (model/light VA02) in the Hub, and choose its size (the bearers at 1.40 m or the group at 5.6 m).
---

## Goal

Owner request from the Hub (2026-12-27), a new `model/light` from v001: "O braco dos servos que carregam o trono esta
deformado e o rei nao esta com o martelo na mao corretamente e o corpo do rei esta meio enfiado no trono roxo. E eu faria o
martelo 10% maior". Nothing else changes.

## Acceptance checks

- [x] Bearers' arms whole, hand closed round the pole.
- [x] The king's right fist closed round the haft, hammer 1.10 times as large.
- [x] The king sits on the purple cushion, shins in front of it.
- [x] At most 6,000 triangles; `verify.py` passes; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts it.

## Implementer report

- Cause: v001 bent the few faces of a light T-pose model. Now the high model is posed first (`pose.py`), then reduced and baked.
- 5,993 triangles, as before. Throne, standard, poles, helmet, shield and hammer pieces are the same files; the shields moved
  up 12 cm to stay on the forearms.
- No light T-pose any more: step 7 rigs this pose. Known faults in `art/models/dwarves/atdx/light/README.md`.
- Not seen in Unreal.

## Review

Self-review by Claude, by eye against v001 and the concept and with `verify.py`; no independent reviewer ran.
