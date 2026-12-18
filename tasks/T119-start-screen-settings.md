---
id: T119
title: Start screen, settings and in-match menu; camera on arrows and screen edge
status: todo
implementer: claude
reviewer: claude
branch: claude/T119-start-screen
depends_on: []
area: [gameplay]
scope: [game/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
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

- [ ] Test: Play from the start screen loads a match.
- [ ] Test: a setting saved, the game restarted (scene reloaded), the value
      is applied (radius hidden until Alt; window mode; resolution).
- [ ] Test: Esc opens the menu; Restart resets the match; Back returns to
      the start screen.
- [ ] Test: arrows and screen edge move the camera; WASD does not.
- [ ] `game/verify.sh` passes.

## Implementer report

## Review
