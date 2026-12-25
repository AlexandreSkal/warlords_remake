---
id: T325
title: An idle unit steps aside for its own side
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T325-units-step-aside
depends_on: [T248]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/RTSUnitMovement*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarUnit*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarMatch*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Tests/**, content/mechanics/**, content/mechanics-map/control.json]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

A unit that stands idle in a narrow lane no longer blocks its own side.

## Context

WBC2: nobody pushes, a blocked unit looks for another way (card
`control/blocking`). Decided differently by the owner (T248, 46). Since T271
standing units sleep and since T276 units walk by themselves on the nav mesh.

## Requirements

1. An idle unit in the way of a walking one of its own side steps aside to free
   ground, lets it pass, and goes back to its place.
2. Units that attack, build, convert, work, cast or hold stay solid; so does
   every enemy.
3. Two units ordered to the same narrow place from both sides do not swap for
   ever; a group standing at its goal does not shuffle without end.
4. No cost for units nobody wants to pass: the sleeping of T271 stays. Distances
   and times in a `content/mechanics` file.

## Acceptance checks

- [ ] A test with a one-unit-wide lane failed before and passes after.
- [ ] Tests for hold, fight, enemy and coming to rest.
- [ ] `time_battle.sh` before and after, in the same conditions.

## Implementer report

## Review
