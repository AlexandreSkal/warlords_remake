---
id: T553
title: Every upgrade of a building has a picture on its card, painted after WBC2
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T553-upgrade-pictures
depends_on: [T533, T534]
area: [hub, art, data, gameplay]
scope: [hub/**, reverse-engineering/**, art/pipeline/**, art/concepts/dwarves/upgrades/**, content/art/dwarves/**, content/ui/pictures/dwarves/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, AGENTS.md, PROGRESS.md, tasks/**]
validation: [unit, e2e, manual]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The owner (2026-12-27): the improvements a building sells (as the Palace Messenger of the Citadel) and its next level need a
picture on their cards, as units have. Take the picture of the original and make a new one, very faithful to it. No approval
first: make all, the owner looks afterwards. All buildings of the Dwarves now, and the Hub ready so that the next
civilizations get theirs while each building is made.

## Context

- WBC2 keeps them in `GlobalPict/Powerups<Race>.bmp`; the order comes from tables in the executable
  (`reverse-engineering/notes/sprites.md`). 372 upgrades in 12 races.
- The Dwarves have 26 upgrades on 7 buildings, from 15 drawings: steps I, II, III and levels differ only in the number.

## Requirements

1. The card of each upgrade shows its picture, in the building and in the queue.
2. No WBC2 picture is in git or in the game: only new drawings.
3. A new building gets its pictures along with its concept; the owner can ask for one again.

## Acceptance checks

- [x] Extractor, with tests.
- [x] Hub: track "Upgrades" in the Flow, page `/production/upgrades`, command line, with tests.
- [x] Game: cards and queue show them, with tests; seen in a match with stand-in pictures, since removed.
- [ ] The 15 drawings, looked at beside the originals, added, and seen in a match.

## Drawing the 15 pictures

What each shows is written in `art/concepts/dwarves/upgrades/drawings.tsv`. In a checkout of this branch or `main`:

```sh
HUB_REFERENCE_DIR=/home/asantos/Projects/warlords/reverse-engineering/extracted \
  art/pipeline/tools/draw_upgrades.sh dwarves ~/.cache/warlords-T553/drawings
node hub/server/upgrade-cli.js add dwarves <building> <slot> <file>
```

## Implementer report

- Codex ImageGen was at its limit when the drawings were due (back about 19:50 on 2026-12-27), and Antigravity for some days.
- `draw_upgrade.sh` was run only as far as that limit (exit code 75): its way to a finished picture is not verified yet.
- The number stands at the top left, not low on the right as in WBC2: there the name and price of the card cover it.

## Review

No independent critic ran.
