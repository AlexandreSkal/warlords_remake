---
id: T536
title: Fire that looks real - the breath of the Dragon and burning units
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T536-real-fire
depends_on: [T525, T531]
area: [art, hub, docs]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, unreal/scripts/ue/fx_puff_*.ush, unreal/scripts/ue/make_effects.py, unreal/scripts/ue/film_effects.py, unreal/scripts/blender/*flame*, unreal/scripts/blender/*fire*, unreal/NOTES.md, content/effects/**, content/art/dwarves/aadr/**, art/pipeline/**, hub/**, AGENTS.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 4
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the film of the new fire and say what is still wrong
---

## Goal

The owner (2026-12-27): the breath of the Dragon looks artificial and ugly; units on fire too. Fire that fits the colours and the
style of the game and is more realistic. Once the owner accepts it, the way we got there goes into the orders of the Hub, and
each effect of the Effects page can be asked for again from there.

## Acceptance checks

- [ ] New breath and new burning units, in a film and in a match
- [ ] The rules of the match did not change
- [ ] Cost of a battle as before
- [ ] The owner accepts the look
- [ ] Then: the method in `art/pipeline/` and in the orders of the Hub; a button to redo each effect on the Effects page

## Implementer report

## Review
