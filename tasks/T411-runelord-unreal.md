---
id: T411
title: The RuneLord in the Unreal game
status: in_progress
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
owner_action: Look at model/assembled v002 of the RuneLord in the Hub and press "Approve it in the game", or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step `unreal` of the RuneLord, and what the owner needs to
decide step `audit`.

## Context

He was in the game already: imported in T230, with the Sprint of T324, in `art` of the standard and in the audit.
So nothing is imported again. Missing were the test of his recruitment by key and by click, and the pictures of a match.

## Acceptance checks

- [x] In the match by `unreal/units/runelord.json`, with far versions and all clips, inside the standard
- [ ] Audit without a warning
- [x] Recruited by button and by key
- [ ] Tested in the primary checkout
- [ ] Pictures and film of a real match in the Hub as review
- [ ] Owner approves `model/assembled` v002
