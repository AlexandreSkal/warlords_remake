---
id: T330
title: A start menu with test layouts and their own rules
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T330-start-menu
depends_on: [T248, T283]
area: [gameplay, ui]
scope: [content/test-layouts.json, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Start/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarSide.*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarGameMode.*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildings*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/scripts/**, hub/public/**, hub/test/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The owner opens the game and chooses in a menu what to play or to test. A test
layout may switch off parts of the rules: for example every building stands at
one click and costs nothing, to see units and how bases lie (owner, 2026-12-25).

## Requirements

1. The game opened by hand, without options, begins with the menu. Scripts and
   addresses with options work as before.
2. The menu lists the normal match, the layouts of `content/test-layouts.json`
   and those the owner saved from the menu, by click and by key.
3. A layout says the map, the opponent and four rules of the player's side, each
   on its own: free, instant, all unlocked, no army limit. The menu can change
   them before the start, and save the result under a name.
4. In a test the pause menu switches the four rules while it runs. It also leads
   back to the start menu.
5. A place for a building must be as valid as in a match: positions are what is tested.
6. A test neither uses nor changes the saved hero, and its record (T279) has the
   kind `test`, so that it does not mix with matches.

Not here: saving a base that was built and opening it again.

## Acceptance checks

- [ ] Automation tests failed before and pass after, for clicks and keys.
- [ ] Pictures of the menu and of a base built with single clicks in the real game.

## Implementer report

## Review
