---
id: T607
title: The Humans from concept to Unreal, approved by the agent at every step
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T607-humans-autonomous-flow
depends_on: [T602, T603]
area: [art, gameplay, data]
scope: [content/art/humans/**, art/concepts/humans/**, art/models/humans/**, content/balance/buildings/humans.json, content/ui/**, content/mechanics/**, content/mechanics-map/**, content/test-layouts.json, content/effects/**, content/art/unreal-units.json, art/concepts/ui/**, art/pipeline/tools/**, unreal/scripts/**, unreal/NOTES.md, AGENTS.md, unreal/units/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, agents/profiles/claude-manual.md, tasks/T607-humans-autonomous-flow.md, PROGRESS.md]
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
| Pikeman, Squire | AHIX, AHMX | 10 of 10 steps, in the game |
| White, Red, Black Mage | AHGW, AHGR, AHGB | 10 of 10 steps, in the game; magic in white, fire and violet (`vfx/attack`) |
| Mercenary, Knight, Knight Lord | AHCX, AHDX, AHEX | 4 of 10: options, concept, parts, views. Next needs Tripo, then a horse skeleton |
| Pegasus, Titan, Hero | AAPE, ATHX, – | 4 of 10, the same. The Titan's views are already uploaded |
| Catapult, Eagle | ASCA, AAEG | shared, made with the Dwarves |
| Palace (5 levels), Barracks, Smithy, Archery Range, Cathedral, Library | BKP0-4, BABA, BPSM, BPAC, BPCA, BPLI | 8 of 8 steps, in the game |
| Stables, Market, Tower | BPSB, BPMA, BWTC | in the game with all their art; the steps stay open until the drawn options B and C are complete |
| Eyrie, walls | BAE0, BWG0-2, BWRA | shared |
| Panels of the match | | `hud-panels`, 4 of 4 steps, in the game |
| Voices | | all eleven units; the Hero has no lines in WBC2 |
| Cards | | painted for all eleven units and eight buildings, in the game; the Tower still shows its 3D model |
| Upgrades | | drawn, except Palace levels 2 to 5, which show the 3D Palace |
| Playable in Unreal | | yes: "Play the Humans" in the start menu, or `?Race=humans`; the computer still plays Dwarves |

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
| 2026-12-29 | Red and Black Mage: every step | the body of the White Mage in their own robes; same checks |
| 2026-12-29 | Riders, Pegasus, Hero: options, concept, parts, views | closest to WBC2; same person from every side |
| 2026-12-29 | Palace, Smithy, Library: every step; the other six buildings: solid, work, light model, film, picture in the game | beside the WBC2 sprite; work checked by `verify_move.py`; built by key and by button in `Warlords.Game.Humans` |
| 2026-12-29 | Voices of the other units | 64 lines, each follows its WBC2 line (0.98 or more); measured, not heard by a person |
| 2026-12-29 | Magic of the mages, `vfx/concept` and `vfx/attack` | filmed in the game camera; the one it hits can still be read |
| 2026-12-29 | Panels, `hud-panels`: option A, the lion | the blue banner would stay blue for a player of another colour; every page opened in a match |
| 2026-12-29 | Barracks, Archery Range, Cathedral: options B and C drawn, every step closed on option A | same building and parts, seen in the picture of the match |
| 2026-12-29 | Painted cards of eleven units and eight buildings | same person or building as the concept, the place of their class; read in the match |

## Open

- Tripo has no credits left (`insufficient_balance`): the bodies of Mercenary, Knight, Knight Lord, Pegasus, Titan and Hero wait for the owner. Buildings do not need it.
- The image quota of Codex is a daily one and ran out again on 2026-12-29 at 14:28; back at 21:01. The Codex coordinator shares it. Still to draw:
  Stables B (sheet and in-game) and the in-game picture of Stables C, Market C and Tower C, then `art/concepts/humans/buildings/options.sh` closes
  the steps; the cards `human-tower` and `human-palace-2` to `-5`; four portraits of the Hero (`art/concepts/humans/hero-portraits/`: the first
  try looked beaten and ill, the prompt now asks for a leader).
- Researches whose rule we do not have (`waits` in `content/balance/buildings/humans.json`) are not offered.
- The computer cannot play Humans.
- `art/pipeline/tools/join_unit.py` gave faces to some parts 1/50 of their texture (the first Pikeman lost his face). Mended in
  `charts()`. Dwarfs joined with it before were not checked.

## Implementer report

2026-12-29. `Warlords.Game`: 226 tests pass. Hub: 369 unit and 232 browser tests pass. `art-cli validate`: 64 units, no problems. The start menu was
played with true clicks (`play_match.sh --menu`). No independent critic looked at any of it, and no person has played it or heard the voices.

## Review
