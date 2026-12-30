---
id: T657
title: The light of a new level
status: done
implementer: claude
reviewer: claude
branch: claude/T656-runelord-plain-stones
depends_on: [T639]
area: [gameplay, art]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, unreal/scripts/ue/**, content/effects/**, content/mechanics/spellcaster.json, content/mechanics-map/magic.json, unreal/NOTES.md, reverse-engineering/notes/effects.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-30: go on with the light of a new level. WBC2 shows a pool of warm light (`EZ12`). It is to look natural.

## Requirements

1. One effect for every unit that gains a level, as wide as the unit, over in two seconds. No rule changes.

## Acceptance checks

- [x] `Warlords.Game.Effects.Level`, seen failing first.
- [x] Film `level`.

## Implementer report

- `UWarExperience::OnLevel` and `UWarEffects::Ascend`: a pool of light on the ground and motes that rise. Done on the branch of T656.
- The light stays where the level was gained; it does not follow one who walks. No sound yet: WBC2 has one (`STEZ12`).

## Review

No independent critic ran.

Approved by the owner on 2026-12-30 ("aprovado").
