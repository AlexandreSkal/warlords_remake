---
id: T381
title: Ore Mine, level 1, in the Unreal game with its return
status: review
implementer: claude
reviewer: claude
branch: claude/T381-ore-mine-unreal
depends_on: [T360, T365, T371]
area: [art, gameplay]
scope: [unreal/**, art/models/common/ore-mine/**, content/art/common/ore-mine/**, tasks/T381-ore-mine-unreal.md, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve model/assembled of the Ore Mine in the Hub, or ask for changes.
---

## Goal

Owner request from the Hub Flow (2026-12-25): step `game` of `common/ore-mine`, level 1 only. The mine stands in the
match in place of the plain shapes, takes the colour of its owner, and when razed lies in ruins and comes back by itself.

## Context

- `WarBuildingLook::ClassOf` looks in `content/balance/`; mines have no sheet there and are drawn by `AWarMineSite`.
- Pieces of the return turn, change size and change shape: the texture coordinates that move the Citadel do not hold that.
- T380 (Dwarven Tower) widens `import_building.py` at the same time; mines get their own files.

## Requirements

1. Three versions by distance, limits of `building-standard.json`, simple shapes to walk round.
2. The return is driven by `Progress` and matches the approved one; the ruin is 0.30.
3. The Citadel and the other mines look and work as before.
4. `in-game-stages.png`, and `model/assembled` with pictures and a film of a real match.

## Acceptance checks

- [ ] `Economy.Model` failed before the change (only seen failing without the model) and passes after it; all `Warlords` tests pass.
- [x] A unit walks round it; a razed mine comes back in a match.
- [x] In the Hub as review.

## Implementer report

- `BP_OreMine`: 9,240 / 4,620 / 1,664 triangles by distance, 2 materials, 4 simple shapes; 11.0 x 7.4 x 5.6 m.
- A mine is found, not built, so `AWarMineSite` (its actor in the match) is an `ARTSBuilding` and wears the model.
  Fog, mouse and rules see the same actor as before.
- The return is a table of places read by the material, checked against `coming_back.py` at 13 moments: at rest at most
  0.3 cm off, in flight up to 29 cm (99 % within 3.5 cm); at 0.63 and 0.71 a few corners show a moment early or late.
- The razed mine is a ruin at once and comes back in the last 60 of its 240 seconds: our choice, `returnSeconds`.
- Levels 2 and 3 have no model of their own yet and wear this one, 1.2 times as large.
- `L_Match` and `L_Westeros` have no metal mine of level 1, so the pictures show one put there with `warlords.Mine`.
- In a match three Dwarves sent through it walk round it and arrive.

- All 164 `Warlords` tests pass, with main merged in; `Buildings` again after T380. The Citadel looks as before.
- Imported and tested (`Warlords.Game`) in the primary checkout too.

Not done: `Economy.Model` was written with the code, so it was not seen failing before the change; it does fail when
`BP_OreMine` is taken away. No independent critic ran. No dust when it falls. The tubes in the side bay are very dark in the shadow of the match.

## Review
