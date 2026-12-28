---
id: T586
title: Build the approved fire of the Dragon in Unreal
status: review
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
waiting_on: owner
owner_action: look at vfx/attack v002 of the Dragon in the Hub and approve it or ask for a change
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

- [x] `verify.py` measures mouth and jet in the clip.
- [x] `Warlords.Game` passes, with tests of place, end of the jet and width of the burst.
- [x] Films from the game camera and close up, in the Hub for review.

## Implementer report

- Clip `Attack`: `hold()` keeps the corner of the mouth within 12 cm and the mouth at most 3 degrees off the jet, frames 17 to 37.
- `UWarEffects`: kind Jet has a front and an end, new kind Billow (10; 7 to 9 are the lightning of T582), a lamp at the jaws. The pour lasts
  0.37 s, less for a quicker Dragon.
- Sheets: `fire-jet.png` (endless jet) and `fire-billow.png` (two balls), from `make_fire.py` and `pack_fire.py`.
- Tests: all of `Warlords` pass after the merge with main (T578 too), 223 in five parts. In the first round three failed because the parts fought for one
  cache file of the engine (`CachedAssetRegistry`), not in the game; those parts passed when run again. Hub 345.
- Cost: `time_battle.sh` with 100 a side is not slower than before, `Effects` stays at about 0.02 ms. No Dragon is in that battle; the cost of
  many Dragons at once was not measured.
- The burst hides much of the group that burns for about half a second; the Dragon strikes again after 0.85 s. If the owner finds it too much, `burst` in
  `content/effects/settings.json` makes it smaller.

## Review

No independent reviewer or critic ran.
