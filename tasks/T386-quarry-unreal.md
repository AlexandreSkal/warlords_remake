---
id: T386
title: Quarry, level 1, in the Unreal game with its return
status: review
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

- [x] `Economy.Model` fails for the Quarry before the import and passes after it; all `Warlords` tests pass.
- [x] A unit walks round it; a razed one comes back in a match.
- [x] In the Hub as review.

## Implementer report

- `BP_Quarry`: 12,078 / 6,039 / 2,175 triangles by distance, 2 materials, 6 simple shapes; 9.8 x 8.1 x 3.3 m.
- `Economy.Model` failed ("the Quarry has its own model") before the import and passes after it. All 165 `Warlords` tests pass.
- The table of places against `coming_back.py` at 15 moments: exact at the ruin, half restored and finished; at most
  7.8 cm off in flight, and no corner shown or hidden at the wrong moment.
- In a match three Dwarves sent through it walk round it (5.4 m from the middle at the nearest) and arrive.
- A kind is optional in the scripts now: glow, middle of the plot, turned shapes, soft rock. The Ore Mine was not imported
  again; its files have none of these, so its result does not change.
- The Quarries on the maps (levels 2 and 3) wear this model, larger, until they have their own. The pictures show one of
  level 1 put there with `warlords.Mine`.

- In the primary checkout too (`Content/` and `SourceArt/` copied from the worktree): `Warlords.Game` passes, in three
  groups. `Economy.Way` failed once in it with the PC overloaded and passed in two more runs: it waits a fixed time for the
  way mesh, which other threads make in real time, and it uses a Gold Mine without a model.

Not done: a dry Quarry looks like a full one, because nothing in it glows. No dust when it falls. No independent critic ran.

## Review
