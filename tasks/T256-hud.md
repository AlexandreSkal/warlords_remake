---
id: T256
title: The screen of a match in Unreal
status: review
implementer: claude
reviewer: claude
branch: claude/T256-hud
depends_on: [T252]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**]
validation: [unit]
critics: [critic-gameplay, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

What the player sees and presses.
Part of the first playable match, Dwarves against Dwarves (T248).

## Requirements

1. Stocks, army, time; the selection with its hits, orders and queue.
2. Buttons with keys, prices and reasons for every order, building, unit and
   research; the building ghost on the visible grid.
3. Minimap, control groups, messages, bars of hits, victory and defeat.
4. Layout and look of the Classic UI (`content/ui/layout.json`).

## Acceptance checks

- [ ] Automation tests written first, one behaviour at a time, all green.
      (All green. Not all were written first: see the report.)
- [x] The cards of `content/mechanics-map/` say what is in Unreal.

## Implementer report

Built in `Game/Hud/`: `WarHudModel` (what is shown, no widgets), `AWarScreen`
(keys and buttons to orders and commands, drawing in the world), `SWarScreen`
(Slate), `WarScreenArt` (pictures from `content/ui/art/`, copied from
`game/art/ui`). It asks `UWarBuildings`, `UWarEconomy` and `UWarCombat`
directly; the stand-ins are gone.

- Tests: `Warlords` all green on the branch merged with T254, T255 and T258,
  73 tests, 16 of them of the screen. Tests of the model were written before
  the code but no red run was kept; those of attitudes and spells were written
  together with the code. Conversion of the Citadel, the turn of footprints and
  the wear of an empty site had a red run first.
- In the game: `unreal/scripts/check_hud.sh <folder> [width height]` sends true
  clicks and keys and takes pictures; all its checks passed at 1920x1080.
  Pictures looked at for 1920x1080, 1280x720 and 2560x1080.
- Cost with 400 more units: about 1.2 ms a frame (13.2 against 11.9).
- Keys differ from the approved layout: Z hold, X stop, J all attitudes,
  Delete the last queued (Backspace belongs to the camera), Ctrl+Delete all.
- First values: the factors in `content/mechanics/game-speed.json`.
- Missing: formations, garrison, fog on the minimap, day and night (the clock
  of the match stands there), selection by Ctrl+T, Alt orders, Shift+Esc.
- Single player only: the clock, the orders of units and mana are not
  replicated to a client.
- Play again was tried on `L_TerrainLook`, which has no `WarStart`: the map
  loads anew with an empty screen. Not tried yet on `L_Match` (T257).

## Review
