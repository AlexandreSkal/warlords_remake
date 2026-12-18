# WBC2 user interface (T115)

Reference for the Warlords UI redesign. The Hub shows it under
Reference: WBC2 > User interface (`/reference/ui`).

- `wbc2-ui.json` (committed, hand-written): the screens and their labelled
  regions, as `[x, y, width, height]` boxes in pixels of a 1024x768 screen.
  A screen whose image is a crop has a `frame` with the part of the screen
  it shows. The Hub test checks that every box lies inside its image.
- `extracted/ui/` (ignored by git): screenshots, crops, interface bitmaps and
  `hotkeys.json`, written by `scripts/capture_ui.py collect extracted`.

## Capturing the screenshots

Observed on 2026-12-18 with `scripts/play_wbc2.py` (game version 1.04).

1. `play_wbc2.py start`, then `do key Escape wait 2 key Escape`. A fresh
   prefix has no hero: the welcome popup, Choose your Race, Choose your
   Identity (type a name) come first. The tool's clicks register more reliably
   after a `move` to the same point and a short wait.
2. `capture_ui.py play menu` hovers each main menu button (`menu-<name>`).
   Hover lights a button and shows its name in the centre.
   Copy the Skirmish hover to `shots/main-menu.png`.
3. Skirmish (helmet), Select your Hero (thumb up), dismiss the help popup,
   side 1 = the hero, side 2 = an AI: `skirmish-setup`. Thumb up starts.
4. In the match, `capture_ui.py play hud` takes `hud-hero`,
   `hud-hero-attributes`, `build-dialog` and `game-menu`.
5. By hand with `play_wbc2.py do` (positions depend on the random map):
   convert mines with the hero (Ctrl C), build the keep and a unit building
   (B, click a cell, click the map), select it (`hud-building`, and
   `hud-message` for the message bar crop), press K (`production-dialog`),
   queue units (`hud-production-queue`), and drag a box around them
   (`hud-group`).
6. `capture_ui.py collect extracted` copies the shots into `extracted/ui/`,
   crops `minimap` and `message-bar`, converts the interface bitmaps and
   parses `manuals/Battlecry_II_Appendix/Hot_Keys.htm`.

## Findings

- Layout at 1024x768: map on the whole screen, a 20 px row of counters on
  top (army size left, message bar centre, four resources right) and a
  189 px control panel at the bottom (`GlobalPict/ControlPanel_1024.bmp`;
  versions for 800, 1280 and 1600 wide screens exist). From left to right:
  locked picture, minimap, hero portrait, selection panel, two gems, 3 x 3
  command buttons, selected picture.
- The hero portrait stays on the panel whatever is selected.
- Build and production use one dialog: an ornate frame over the right half
  of the map, 4 x 2 cells plus one, a description box and a close button.
  The production queue (six slots, a progress percentage, Continuous
  Production) replaces the selection panel.
- There is no message log window: messages and object descriptions share the
  bar at the top, and Space cycles back through earlier messages.
- Resources read gold, metal, stone and crystal (placing a Citadel, 100 gold
  and 100 stone, lowered the first and third counters).

## Gaps

- Spellbook: not captured. The level 1 hero had no profession and no spells;
  S and the Spellbook button opened nothing. The page shows the bitmaps it
  likely uses.
- Minimap: the match used a hidden map, so the crop is mostly black.
- Not checked: the blue and red gems beside the selection panel, the shield
  badge and blue number on the portrait, and the meaning of most command
  icons beyond the tooltips quoted in `wbc2-ui.json`.
