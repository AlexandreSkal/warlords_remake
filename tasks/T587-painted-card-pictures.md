---
id: T587
title: Painted pictures with the place of their class on the cards of the Dwarves
status: review
implementer: claude
reviewer: codex
branch: claude/T587-painted-card-pictures
depends_on: [T580, T574]
area: [art, hub, gameplay]
scope: [art/concepts/ui/card-style/**, art/pipeline/**, content/ui/pictures/**, content/art/dwarves/*/picture/**, hub/server/pictures.js, hub/server/picture-cli.js, hub/test/pictures.test.js, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, AGENTS.md, PROGRESS.md, tasks/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the cards of the Dwarves in a match; ask for another picture in the Hub (picture/card of the unit) where one is not right.
---

## Goal

The owner chose option D of T580 (2026-12-27): units painted in the style of the upgrades, one place behind for each class.

## Acceptance checks

- [x] 14 units and 10 buildings of the Dwarves have a painting in the game, kept in the Hub as `picture/card` with the drawing.
- [x] `pictures.test.js`: a painted one goes into the game (failed before `paint` existed). `Hud.Screen.Pictures`: paintings cover.
- [x] Seen in a match: buildings, Citadel, Armory, Foundry; whole cards, no empty sides, locked ones readable.

## Implementer report

- `picture-cli.js <race> <unit> --painted <drawing>`; `unit_picture.py` does not draw over a painted one.
- A painting fills its card down to under the name; where a card is wider, the edge of the painting goes on. Locked cards are at
  half light instead of a third.
- Left as they are: the upgrades (some show people and a castle of WBC2; the owner did not answer yet), the Dwarf Hero, walls
  without art, and units of other races, which keep their 3D picture. "Picture" in the Flow of a unit still makes the 3D one.

## Review

No independent critic ran.
