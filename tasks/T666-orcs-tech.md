---
id: T666
title: "Orcs: tech tree and rules"
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T666-orcs-tech
depends_on: [T607, T662]
area: [gameplay, data]
scope: [content/balance/**, content/mechanics/**, content/mechanics-map/**, content/test-layouts.json, content/ui/layout.json, unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, reverse-engineering/notes/**, PROGRESS.md]
validation: [unit]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Part `tech` of "Do the whole race" (owner, Hub, 2026-12-30): the Orcs can be played in Unreal by the rules of WBC2. Their art is made by other
chats; none of it is touched here.

## Requirements

1. `content/balance/buildings/orcs.json`: every building with levels, needs, prices, times, trains and researches; rules on the unit sheets.
2. The rules the game lacks: poison, disease, turning to stone, longer fear of Orcs, faster Trolls, the Shaman's spells, Slavehorde, Eagle Eye,
   Training, No Pain, Cowards, Rabies, no repair, stone for razed buildings, towers that shoot only fliers. A test first for each.
3. "Play the Orcs", the lists by race in `content/mechanics/`, and tests as `Warlords.Game.Humans` has them.
4. The pictures of the upgrades: complete before this task began (`upgrade-cli.js list orcs`, 22 of 22).

## Acceptance checks

- [ ] `Warlords.Game.Orcs.*`, seen failing first.
- [ ] `node hub/server/schema/cli.js` passes.
- [ ] Each building, unit, research and Slavehorde by key and by click.

## Implementer report

## Review
