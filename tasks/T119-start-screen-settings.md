---
id: T119
title: Start screen, settings and in-match menu; camera on arrows and screen edge
status: done
implementer: claude
reviewer: claude
branch: claude/T119-start-screen
depends_on: []
area: [gameplay]
scope: [game/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined in Q1-Q18). The game opens on a
start screen with Play and Settings. Settings hold the options discussed so
far and are saved for the next run. Esc in a match opens a menu.

## Requirements

1. Start screen: Play (starts the current skirmish, as today) and Settings.
   Quit button too. Style matches the Classic UI art direction (WBC2-like,
   gold and brown frames); T120 may restyle it.
2. Settings: conversion radius (always visible / only while Alt is held;
   replaces backlog T110), fullscreen or window, resolution (16:9 list:
   1280x720, 1600x900, 1920x1080). Saved in `user://settings.cfg`, applied
   at start. No UI selector (only one UI exists, owner Q8).
3. Esc in a match opens a menu: Continue, Restart match, Settings, Back to
   start screen. Restart moves here from Space (owner Q15). Esc still
   cancels placement or closes a dialog first.
4. Camera moves with the arrow keys and the mouse at the screen edge; WASD is
   freed for letter hotkeys (owner Q13). Mouse wheel and middle drag stay.
5. Tests drive every button by click and by key where one exists.

## Acceptance checks

- [x] Test: Play from the start screen loads a match.
- [x] Test: a setting saved, the game restarted (scene reloaded), the value
      is applied (radius hidden until Alt; window mode; resolution).
- [x] Test: Esc opens the menu; Restart resets the match; Back returns to
      the start screen.
- [x] Test: arrows and screen edge move the camera; WASD does not.
- [x] `game/verify.sh` passes.

## Implementer report

Claude, 2026-12-18, branch claude/T119-start-screen, commit a6ea03a.

What changed (game/ only; economy.gd and simulation/ untouched):
- `start_screen.tscn`/`.gd` is the new `run/main_scene`: Play (loads
  main.tscn, the skirmish as before), Settings, Quit.
- `settings.gd`: radius always / while Alt is held, window / fullscreen,
  1280x720, 1600x900, 1920x1080 (defaults: always, window, 1280x720). Saved
  in `user://settings.cfg` at each change, loaded and applied by the start
  screen. main.tscn loaded on its own (all older tests) uses the defaults.
- `settings_panel.gd`: the settings page, shared by the start screen and the
  in-match menu; each button cycles its option. Esc or Back closes it.
- `game_menu.gd`: Esc menu with Continue, Restart match, Settings, Back to
  start screen. The match does not advance while it is open.
- `menu_style.gd`: StyleBoxFlat theme, dark brown panels, gold borders.
- `main.gd` (localized): Esc opens the menu only when no placement, mine
  targeting or repair targeting is active (economy still cancels those
  first); Space restart removed, Enter still plays again on the
  victory/defeat screen (its hint says so); WASD removed; arrows (ui_*
  actions) and the mouse within 8 px of the screen edge pan; middle drag
  added (it did not exist before; the ground under the cursor follows it);
  converter rings hidden unless Alt is held when the setting says so.
- Covers the retired T110 (option to hide the conversion radius).

Tests (all click-driven, Esc by key; registered in verify.sh):
- `start_screen_test.gd`: Play loads the match; settings changed by click,
  saved; defaults reset and the start screen reloaded applies them (radius
  only while Alt, fullscreen, then window size changes); Esc and Back leave
  settings; Quit closes the game.
- `menu_test.gd`: Esc cancels placement first, then opens the menu; the match
  waits; Esc and Continue close it; Space no longer restarts; Restart resets
  the match; Settings from the menu saves; Back to start screen.
- `camera_test.gd`: WASD does not move the camera; arrows and the four
  screen edges do (same motion as the arrows); centre does not; middle drag.
- Tests use their own settings files (`user://settings_test.cfg`,
  `user://settings_menu_test.cfg`) and delete them.
- `game/verify.sh` passes (simulation tests, bridge build, all 18 Godot
  tests); `make -C simulation test` passes.

Known gaps:
- The headless root window always reports itself minimized, so the test
  applies the window settings to an embedded window (`Settings.target`);
  the real window mode/size was not checked on a desktop. Manual check:
  `godot --path game`, Settings, toggle fullscreen and resolutions.
- Resolution sets the window size only; fullscreen uses the desktop
  resolution (no render scaling).
- Edge scrolling stops when the mouse leaves the window or the app loses
  focus (WM notifications); not covered headless.
- No hotkeys on menu buttons beyond Esc; focus starts on Play / Continue,
  so Enter or Space activates the focused button (Godot default).

## Review

Claude coordinator review, 2026-12-18: re-ran `make -C simulation test` and
`game/verify.sh` (pass) in the worktree; read the report. Fullscreen and
resolutions were only checked on a test window (headless); the owner checks
them in a real window. No independent reviewer ran.
