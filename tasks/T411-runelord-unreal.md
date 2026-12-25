---
id: T411
title: The RuneLord in the Unreal game
status: review
implementer: claude
reviewer: claude
branch: claude/T411-runelord-unreal
depends_on: [T218, T230, T324]
area: [art, gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/WarScreenTest.cpp, content/art/unreal-units.json, content/art/dwarves/runelord/**, tasks/T411-runelord-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/assembled v002 (VA02) of the RuneLord in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step `unreal` of the RuneLord, and what the owner needs to
decide step `audit`.

## Context

He was in the game already: imported in T230, with the Sprint of T324, in `art` of the standard and in the audit.
So nothing is imported again. Missing were the test of his recruitment by key and by click, and the pictures of a match.

## Acceptance checks

- [x] In the match by `unreal/units/runelord.json`, with far versions and all clips, inside the standard
- [x] Audit without a warning
- [x] Recruited by button and by key
- [x] Tested in the primary checkout
- [x] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled` v002

## Implementer report

- In the game since T230: 5,954 triangles, 4 versions by distance, 540 points far away, 24 bones, one material.
  Jog 159 and Sprint 324 cm/s; Speed 3 is 286 cm/s, so the Sprint plays at 0.88. Not imported again: his files in
  `Content/` are the same, byte by byte, in this worktree and in the primary checkout.
- New: `Hud.Screen.Produce` trains him from the College by R and by a click. It covers what worked already, so it did
  not fail first.
- `model/assembled` v002 (VA02): `in-game.png`, `in-match.png`, `in-game-close.png`, `in-game.mp4` (14 s).
- Not his: the stones of Doomstones are plain grey balls, the stand-in shape of the missiles, and the College is a
  stand-in block.
- A first run of this task stopped when `/tmp` was full of pictures of several runs; this one went on from its work.

## Validation results

In the worktree: 153 of 153 of `Warlords.Game`, in three parts (Hud 21, Computer 34, the rest 98), and 68 of 68 of the
Hub (art and unit standard). Audit without a warning: only its date changed. In a match: three recruited, two by R and
one by a click; run in a group, fire, Doomstones by its key, the death of a red one. Not looked at in a match: IdleRune.

In the primary checkout, with T410 and T414 merged too: built; every one of the 153 tests of `Warlords.Game` passed, but
not all in one run. `Computer.Match` passed in one full run, failed in the next and then passed 2 of 2 alone, on the same
build (it varies: `unreal/NOTES.md`, T325). Failures on the way, none of this task: a build crashed (bus error) while
`/tmp` was full; `Economy.Model` failed because T410 was merged in the middle of the run; `Level.Repair` failed because
two editors of one project fought over a cache file, and passed alone. Run the parts of one checkout one after another.

## Review

Self-review by Claude; no independent reviewer ran.
