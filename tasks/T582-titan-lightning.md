---
id: T582
title: Lightning of the Titan's attack and death in Unreal
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T582-titan-lightning
depends_on: [T571]
area: [art, gameplay]
scope: [unreal/scripts/**, unreal/NOTES.md, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, content/effects/**, content/mechanics/missile-flight.json, content/mechanics/death-explosion.json, content/mechanics-map/combat.json, content/balance/units/titan-dwarf.json, content/art/dwarves/atdx/**, art/models/dwarves/atdx/animation/README.md, tasks/T582-titan-lightning.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, in chat (2026-12-27): make the lightning of the attack and of the death. The orb and its burst stay as approved
(`animation/death` VA03). The pieces that fly off as if he broke up go away. Instead small balls of lightning fly out of him;
where one strikes the ground it bursts and opens a ring of lightning over the area, as the ring of sparks of WBC2.

## Context

- WBC2, `0x517b30`: a dying titan throws ten missiles to fixed places (table `0x61a300`, cells from him), in arcs, 5 cells a
  second. Card `combat/titans` of the mechanics map is decided "same": 150 damage less armor, whoever owns what is hit.
- The orb begins on frame 7 and bursts on frame 28 of `Burst` (24 fps); then the figure is hidden.

## Acceptance checks

- [ ] The Titan throws lightning, with its own flight, hit, light and mark
- [ ] He dies in the orb; no piece of him flies; no pool of blood
- [ ] Ten balls leave him at the burst; each opens a ring on the ground and hurts what stands within it, on every side
- [ ] Numbers in `content/`, tests failed first
- [ ] Film and pictures in the Hub, in review
- [ ] Imported and tested in the primary checkout

## Implementer report

## Validation results

## Review
