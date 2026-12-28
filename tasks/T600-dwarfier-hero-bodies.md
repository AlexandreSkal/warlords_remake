---
id: T600
title: Dwarf proportions and faces for the Axe Woman and the Rune Elder
status: review
implementer: claude
reviewer: claude
branch: claude/T600-dwarfier-hero-bodies
depends_on: [T599]
area: [art]
scope: [content/art/dwarves/dwarf-hero-axe-woman/**, content/art/dwarves/dwarf-hero-rune-elder/**, art/concepts/dwarves/**, tasks/T600-dwarfier-hero-bodies.md, tasks/T599-hero-bodies-3d.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept or refuse model/body and model/light v002 of both bodies in the Hub, before the skeleton
---

## Goal

Owner, 2026-12-28: the concepts should keep more of a dwarf face; in the T-pose of T599 they look human.

## Requirements

1. T-pose and four sides about five heads tall (the race style says 5.2), with faces that no human has.
2. Clothes, colours and weapon stay as approved in `concept/character` v001.
3. After the owner accepts: high detail and light models again, bodies only. The weapons of T599 stay.

## Implementer report

- Cause: v001 was about 6.5 (Axe Woman) and 7 (Elder, chin guessed under the beard) heads tall, and too narrow.
- `views/stocky.py` makes a guide of the right proportions from v001; `views/draw_dwarf.sh` draws the front from it, the
  approved concept and the portrait; `views/draw.sh` draws the other sides. Two tries of each front, the more natural one kept.
- Front and back agree 88.2 % (Axe Woman) and 93.6 % (Elder). The right side of the Elder is his left one mirrored.
- The owner accepted the views on 2026-12-28 ("pode fazer os modelos 3D"). Models v002, made on the branch of T601: one Tripo run
  each, `verify.py` passes, 5,981 and 5,980 triangles with weapon and standard, limit 6,000. `make_light.py` now keeps dark stains
  out of the team cloth. Not rigged, not seen in Unreal, no independent reviewer.
