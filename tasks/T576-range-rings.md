---
id: T576
title: Rings around what is being converted, and how far units and towers shoot
status: review
implementer: claude
reviewer: codex
branch: claude/T576-range-rings
depends_on: [T552]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, content/ui/layout.json, content/mechanics-map/economy.json]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Convert something in a match, and press F8; say whether both are good.
---

## Goal

Owner, 2026-12-27: when a conversion begins, a ring on the bases being converted, to see it at a glance. For
development, a key or a place in the dev menu that shows the range of any ranged unit: towers, archers and so on.

## Requirements

1. While somebody converts, each mine and building being taken has a ring, whatever R says. It fills with the progress.
   Gold: the player's work. Red: a rival's, on what is the player's or on what he sees. It goes when the work stops.
2. F8, or On and Off in the panel of F10, shows how far those that shoot reach. Off at the start of each match.
3. The ring is the rule itself, with research and garrison: who touches it can be shot, on level ground.

## Acceptance checks

- [x] `Hud.Screen.Taken` and `Hud.Screen.Ranges` (by key and by the function of the button).
- [x] A match with true keys and clicks, with pictures.

## Implementer report

`AWarScreen::LookForRings`, `TakenPart`, `ShowRanges`, `ShownRange`; `PaintRings` draws all rings; `UWarCombat::ShotReach`.
With a shooter selected only the rings of the selection are drawn. The two tests were written first, but only ran
together with the code. With 200 Crossbows and all their rings a frame took 18.1 ms, 15.4 without them.
Not in the ring: the cell more or less that some missiles get from higher or lower ground.

## Review

(Not reviewed by an independent critic.)
