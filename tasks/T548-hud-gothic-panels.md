---
id: T548
title: The panels of the match HUD are carved gothic stone, not flat grey
status: done
implementer: claude
reviewer: codex
branch: claude/T548-hud-gothic-panels
depends_on: [T538]
area: [art, ui]
scope: [art/concepts/ui/hud/**, content/art/ui/match-hud/**, PROGRESS.md, tasks/T548-hud-gothic-panels.md]
validation: [manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

The owner (2026-12-27): the background of the HUD is dead, grey and dark. The hero sheet, the card by the
minimap and the pop-ups of the base should have a picture behind them: medieval, a bit gothic, faded, as in the
inventory of Path of Exile 2.

## What was done

- `art/concepts/ui/hud/relief.py` carves the pictures in Blender out of our own dwarves (Dwarf Lord, Runelord,
  Smith), in pointed arches with worn gold halos. No picture of Path of Exile 2 is used, only the idea.
- `gothic.css` puts them on the approved design (round 4). Places, sizes and keys stay, except that the pop-ups
  are 28 px higher, for the carved frieze with the title.
- Codex and Antigravity were both out of images, so nothing was generated.

## Next, after the approval

- Bring the pictures to `content/ui/art/` and the Unreal screen. T543's session (branch
  `claude/T543-match-hud-unreal`) builds the layout with the old fill and knows about this.
- The sheet in the game is narrower for now (about 860x772, no bag): render `sheet` again at that size.

## Checks

- `render.mjs 4`: no text spills; covered 13.0% with nothing open, 26.2% with Build (25.4% before), sheet 58.2%.
- Round 3 still draws the approved pictures, pixel for pixel (hero, armory).
- No independent reviewer ran.

The owner answered in the chat (2026-12-27): keep the sun and the gate, drop the rows of small figures, darker. Continues in T551; VE03 is now `dwarves/hud-panels`, option A.
