---
id: T659
title: The campaign map of Etheria in the Unreal game, with an attack that opens a battle
status: review
implementer: claude      # session opened by the owner, 2026-12-30
reviewer: claude
branch: claude/T659-etheria-campaign-unreal
depends_on: [T644]
area: [gameplay, hub, art, map]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, unreal/scripts/**, content/world/etheria/**, art/models/world/etheria/**, hub/**, tasks/T659-*, tasks/T644-*, PROGRESS.md, AGENTS.md]
validation: [unit, e2e, manual]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Start the game, press C, attack a province and say if the campaign stays like this
---

## Goal

The owner approved the war map of T644 (2026-12-30: "Gostei pode levar"), after the question whether to take it into the game in
Unreal with an attack that opens the stage. The start menu gets the campaign; an attack is a real match; a victory takes the province.

## Requirements

1. "Campaign of Etheria" in the start menu, by button and by C, opens the map: land, borders, castles, banners, stars, sword, zoom.
2. Beside it: the chosen province, the attack, all races with what they hold, what happened in the last turn. A small menu shows or
   hides names, banners, stars, colours by holder and the picture of the land; the names of regions are off at first.
3. An attack opens a match with the race of the player. A victory takes the province, a defeat does not; after both the other races
   move with the chances of WBC2. The end of the match leads back to the map, where the new banners are planted.
4. The campaign is saved, and a check that runs by itself never touches that of the player.
5. Every action by a click and by a key.

## Decisions

- Hub and game read the same files; the WebP pictures became PNG, for Unreal reads no WebP. Rules in `campaign.json` beside them.
- Only Dwarves and Humans can be played: the others have no army in the game yet. The computer fights as the Dwarves everywhere.
- One battlefield (`L_Match`) for all; a province can name its own with `battlefield` in `etheria.json`.
- Not in the match yet, so the game does not show them: goal and rules of the stage, bonus of the province. Crowns are counted only.
- The other races spare capitals and the lands of the player, as in T644, so nothing the player holds is ever lost.
- Leaving a battle before its end changes nothing. Resigning is a defeat.

## Implementer report

- `Game/Campaign/` (rules, save, battle), `Hud/SWarCampaignMap`, `Hud/SWarCampaign.cpp`, keys in `AWarScreen::PressCampaignKey`, the start
  menu, the pause menu and the end of a match. `play_match.sh --campaign` plays it with true clicks and keys.
- Tests: `Campaign.Map`, `.Rules`, `.Eye`, `.Battle` and `Hud.Screen.Campaign` (every action by key and by click). They were written with the
  code, not before it.
- Played in the game without a window: a battle won and one lost as the Dwarves, one won as the Humans; pictures looked at. The battles were
  ended by the check, not fought to their end. The map costs about 7 ms a frame, 10 from near, no more than the start menu.
- Hub after the change of the pictures to PNG: `world-route` and `war-table` tests and `provinces.spec.js` pass.

## Review

No independent reviewer ran.
