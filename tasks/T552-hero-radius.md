---
id: T552
title: Show the conversion radius of the hero
status: review
implementer: claude
reviewer: codex
branch: claude/T552-hero-radius
depends_on: []
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, content/ui/**, content/mechanics-map/economy.json]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Press R in a match and say whether the ring is good.
---

## Goal

Owner, 2026-12-27: the area the hero converts was never seen in the match. It shall be shown and hidden when
needed, with the key of WBC2 for now.

## Context

WBC2's key list: "Toggle hero command radius on/off: R". The radius is his Command in cells of 2 m, at most 19 for
converting (`UWarEconomy::Reach`). A mine or building counts as soon as its edge is inside.

## Requirements

1. R shows and hides a ring on the ground, whatever is selected; a button on the hero plate does the same.
2. The ring is as wide as the rule says and goes with the hero.
3. The generals and the Citadel have rings of their own, by the same key and button.
4. R still turns a building in hand and still belongs to a card of an open page (Battering Ram).

## Acceptance checks

- [x] `Hud.Screen.Radius`, by key and by the function of the button; did not build before the change.
- [x] A match with true keys and clicks, with pictures.

## Implementer report

`AWarScreen::ShowRadius`, `ShownRadius`, `PaintRadius`; button `radius` in `SWarScreen::Hero`; icon `icon_radius.png`
from `make_ui_art.py`. Off at first, then kept for the next match (`HeroRadius` in the user settings).
`Warlords.Game` passes, 180 tests. `check_hud.sh` with steps of its own: on, walking, off, on, all as expected;
7.6 ms a frame with the ring, 8.0 without: no cost to be seen. Only the player's hero had a ring in this round.

Second round (owner, 2026-12-27: also the generals and the Citadel): R and the button show a ring for every own body
that can convert now (`UWarEconomy::CanConvert`): hero, generals, finished Citadel. `Hud.Screen.Radius` extended,
180 tests pass; a match with hero, Dwarf Lord and Citadel looked at, 7.7 ms a frame with the rings, 8.0 without.

## Review

(Not reviewed by an independent critic.)
