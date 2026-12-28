---
id: T586
title: Build the approved fire of the Dragon in Unreal
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T586-dragon-fire-unreal
depends_on: [T581]
area: [art, gameplay]
scope: [art/models/dwarves/aadr/animation/**, content/art/dwarves/aadr/**, content/effects/**, content/mechanics/missile-flight.json, unreal/scripts/**, unreal/WarlordsSpike/Source/**, unreal/NOTES.md, art/pipeline/vfx.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

The owner approved `vfx/concept` v001 of `dwarves/aadr` (T581): "aprovo a VA01, pode fazer no Unreal". The Dragon breathes that
fire in the game: a thin dense jet that comes out of the throat, in line with the head, and bursts into billows where it strikes.

## Context

`art/concepts/dwarves/aadr/vfx/README.md` has the measures and what was wrong before. The clip `Attack` changes too: the head
looked 41 degrees lower than the jet goes. Rules of the work: `art/pipeline/vfx.md`.

## Requirements

1. No change of damage, speed, range or area. Other effects keep their looks.
2. While the fire leaves, the mouth looks along the jet and stays where the game thinks it is.
3. The jet is as wide as the mouth at the lips; no gap between them. It stops before the mouth shuts.
4. The burst stays within what it burns.
5. The frame time of a battle stays as it was.

## Acceptance checks

- [ ] `verify.py` measures mouth and jet in the clip.
- [ ] `Warlords.Game` passes, with tests of place, end of the jet and width of the burst.
- [ ] Films from the game camera and close up, in the Hub for review.
