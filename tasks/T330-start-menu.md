---
id: T330
title: A start menu with test layouts and their own rules
status: review
implementer: claude
reviewer: claude
branch: claude/T330-start-menu
depends_on: [T248, T283]
area: [gameplay, ui]
scope: [content/test-layouts.json, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Start/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarSide.*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarGameMode.*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarTypes.h, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Record/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/README.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarBuildings*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/scripts/**, hub/public/**, hub/test/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: open the game with unreal/scripts/play_match.sh and try the layouts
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

- [x] Automation tests failed before and pass after, for clicks and keys.
- [x] Pictures of the menu and of a base built with single clicks in the real game.

## Implementer report

- `Start/WarStartMenu` holds the layouts and turns one into options of the map; the rules
  that are off are `AWarSide::Cheats`, asked where a price, time, requirement or limit is
  worked out. The place of a building is checked as in a match.
- Tests `Start.Build`, `Start.Rules`, `Start.Menu`, `Start.Own` and `Hud.Screen.Start`, red
  first. `play_match.sh --menu` uses true clicks and keys: opens a test, builds a Citadel and
  an Armory at one click each, saves and deletes a layout, shows the units, opens Westeros
  and the battle of 500.
- That run found a fault: after a test on the flat field, "Match" would have been played
  there, without mines. A map marked `field` is now only for a layout that names it.
- Repeated units come one a second when instant, so that they do not drown the map.
- Units and buildings without art are cones and boxes, as in a match.
- Not checked: "Eight armies of 200" started from the menu in the real game (only its
  options, by a test); play in a window, by the owner.

## Review

By the implementer only. No independent critic reviewed this.
