---
id: T386
title: Quarry, level 1, in the Unreal game with its return
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T386-quarry-unreal
depends_on: [T363, T379, T381]
area: [art, gameplay]
scope: [unreal/**, art/models/common/quarry/**, content/art/common/quarry/**, tasks/T386-quarry-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/assembled of the Quarry in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-25): step `game` of `common/quarry`, level 1 only. The quarry stands in the
match in place of the plain shapes, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Context

- T381 made mines wear `BP_<Name>`: `export_mine.py`, `import_mine.py`, `check_mine.py`. Nothing glows in stone, and the
  hill is six skins that change shape corner by corner.
- T383 (Crystal Mine) and T384 (Gold Mine) use the same scripts at the same time.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round.
2. The return is driven by `Progress` and matches the approved one; the ruin is 0.30.
3. The Ore Mine and the Citadel stay as they are.
4. `in-game-stages.png`, and `model/assembled` with pictures and a film of a real match.

## Acceptance checks

- [ ] `Economy.Model` fails for the Quarry before the import and passes after it; all `Warlords` tests pass.
- [ ] A unit walks round it; a razed one comes back in a match.
- [ ] In the Hub as review.

## Implementer report

## Review
