---
id: T367
title: Desktop shortcut to play the Unreal game
status: review
implementer: claude
reviewer: claude
branch: main
depends_on: []
area: [infra]
scope: [tasks/T367-desktop-shortcut.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on: owner
owner_action: Double-click "Warlords (Unreal)" on the desktop and say whether the match opens.
---

## Goal

The owner starts the Unreal game from the desktop of pc-gamer whenever he
wants to test, without a terminal (owner, 2026-12-25).

## Done

- `~/Desktop/Warlords-Unreal.desktop` (outside git): runs
  `unreal/scripts/play_match.sh` of the primary checkout, which opens the
  start menu (T330) in a 1920×1080 window. Icon: `hub/public/brand/icon-512.png`.
- It runs what the primary checkout has built. After a merge that changes the
  C++ of the game, the checkout must be rebuilt first (`build_and_test.sh`).

## Checks

- `desktop-file-validate` accepts the file; it is executable; the script and
  `L_Match.umap` exist.
- Not checked: nobody clicked it. The same script opened the game from this
  session earlier today.
- No independent reviewer ran.
