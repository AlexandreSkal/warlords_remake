---
id: T435
title: The Dwarven Smith in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T435-dwarven-smith-unreal
depends_on: [T217, T230, T324]
area: [art, gameplay]
scope: [content/art/unreal-units.json, content/art/dwarves/dwarven-smith/**, tasks/T435-dwarven-smith-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the Dwarven Smith in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-26): art step `unreal` of the Dwarven Smith, and what the owner needs to
decide step `audit`.

## Context

He was in the game already: imported in T230, with the Sprint of T324, in `art` of the standard and in the audit.
`Hud.Screen.Produce` trains him from the Foundry by S and by a click. So nothing is imported again and no code
changes. Missing were the pictures of a match.

## Acceptance checks

- [x] In the match by `unreal/units/dwarven-smith.json`, with far versions and all clips, inside the standard
- [x] Audit without a warning: only its date changed
- [x] Recruited by button and by key
- [x] Tested in the primary checkout
- [x] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled` v002

## Implementer report

- In the game since T230: 5,973 triangles, 4 versions by distance, 471 points far away, 23 bones, one material.
  Jog 209 and Sprint 359 cm/s; Speed 4 is 333 cm/s, so the Sprint plays at 0.93. Not imported again: `Content/` of the
  primary checkout has him already.
- `model/assembled` v002 (VA02): `in-game.png`, `in-match.png`, `in-game-close.png` (a part of `in-game.png`,
  enlarged) and `in-game.mp4` (6 s: the run in a group, then the blows; two runs of the same match, `-WarSeed=1`).
- Smiths fight only when ordered; their attitude is Cowardly, a rule with a test (`WarCombatTest.cpp`). In the film a fourth one,
  not ordered, runs away at the lower left.
- The Foundry is still a grey and blue stand-in block; a corner of it shows in `in-match.png`.

## Validation results

In a match in the worktree: three Smiths trained, two by S and one by a click on the card; they ran in a group and killed
a red Infantry (a Crossbow and a Lord stood by them). Not looked at in a match: IdleInspect, his death, building.

In the primary checkout after the merge: built, 156 of 156 of `Warlords.Game`, in three engines side by side. 68 of 68 of the Hub
(art and unit standard).

## Review

Self-review by Claude; no independent reviewer ran.
