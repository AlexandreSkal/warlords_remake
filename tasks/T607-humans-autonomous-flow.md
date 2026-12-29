---
id: T607
title: The Humans from concept to Unreal, approved by the agent at every step
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T607-humans-autonomous-flow
depends_on: [T602, T603]
area: [art, gameplay, data]
scope: [content/art/humans/**, art/concepts/humans/**, art/models/humans/**, content/balance/buildings/humans.json, content/ui/pictures/**, content/ui/art/panels/humans/**, unreal/units/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, agents/profiles/claude-manual.md, tasks/T607-humans-autonomous-flow.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (chat, 2026-12-28), a test with one civilization, the Humans: the flow approves and validates itself and goes on to the
next step, following the references of the game, for everything: concept, views, 3D, rig, animation, Unreal, audio, effects where
there are any, pictures.

## What the agent may do here, and may not

- Approve its own versions and mark the steps, only in `humans/**`, only in this task. `--author claude` on every step.
- An approval needs the check of the step first: the picture looked at against the parts list, `verify.py`, the audit. What
  fails is drawn or made again. After two failed tries it is written under "Open" and the next item starts.
- Not: other races, limits of the standards, tests made weaker, a version that does not pass.
- Every approval of the agent is in the table "Approved by the agent", so the owner can take back any of them in the Hub.

## Inventory

| Item | WBC2 | State |
|---|---|---|
| Peasant | AHBX | in the game, approved by the owner |
| Pikeman | AHIX | 9 of 10 steps, in Unreal; missing: seen in the game, card |
| Squire | AHMX | the same |
| White Mage | AHGW | the same, and his missile |
| Red, Black Mage | AHGR, AHGB | to do: the body of the White Mage in other robes |
| Mercenary, Knight, Knight Lord | AHCX, AHDX, AHEX | option A approved; need Tripo credits and a horse skeleton |
| Pegasus | AAPE | horse and wings |
| Titan | ATHX | 4 of 10 steps: views approved and uploaded; needs Tripo credits |
| Catapult, Eagle | ASCA, AAEG | shared, made with the Dwarves |
| Palace (5 levels), Barracks, Smithy, Stables, Archery Range, Market, Eyrie, Cathedral, Library, Tower | BKP0-4, BABA, BPSM, BPSB, BPAC, BPMA, BAE0, BPCA, BPLI, BWTC | |
| Walls | BWG0-2, BWRA | shared, `common/walls` |
| Panels, cards, upgrades, voices | | |
| Playable in Unreal | | `content/balance/buildings/` has only the Dwarves |

## Approved by the agent

| Date | Item | Why it passes |
|---|---|---|
| 2026-12-28 | Base prompt of the race (T603) | four proofs are one people, plain and poor, and could not be the Barbarians |
| 2026-12-28 | Pikeman `concept/option-a` v001 | the closest to WBC2, as the owner asked; every part of `wbc2-details.md` is there |
| 2026-12-28 | Squire and White Mage `concept/option-a` v001 | closest to WBC2, every part there; in the Squire's battle one dwarf wears a plume by mistake, only a backdrop |
| 2026-12-28 | Pikeman, Squire, White Mage: concept, parts, views | same person and same parts as option A from every side |
| 2026-12-28 | Pikeman, Squire, White Mage: models, rig | inside the limits (5,084 to 5,869 triangles); `kit/verify.py` passes; less than 1% of the surface with thin texture |
| 2026-12-28 | Pikeman, Squire, White Mage: six clips each, and `convert` of the White Mage | seen beside the WBC2 sheets; `kit/verify.py` passes; a gait fits the balance speed |
| 2026-12-28 | Pikeman, Squire, White Mage: voice v001, 25 lines | -18 LUFS, no clipping, each follows its WBC2 line (0.99 or more); measured, not heard by a person |
| 2026-12-28 | Titan: option A, concept, body, views | closest to WBC2 |
| 2026-12-28 | Mercenary, Knight, Knight Lord: option A | closest to WBC2 |

## Open

- Tripo has no credits left (`insufficient_balance`): Titan, riders and every building wait for the owner.
- `art/pipeline/tools/join_unit.py` gave faces to some parts 1/50 of their texture (the first Pikeman lost his face). Mended in
  `charts()`. Dwarfs joined with it before were not checked.

## Implementer report

## Review
