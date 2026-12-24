---
id: T269
title: A second map beside the present one, with the environments of War for Westeros
status: done
implementer: claude
reviewer: claude
branch: claude/T269-westeros-map
depends_on: []
area: [art]
scope: [unreal/**, tasks/T269-westeros-map.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-24): not satisfied with the map of today. Make a second one in
parallel, so what is being tested in the game stays untouched. Take the
textures, palettes and plants of War for Westeros for each environment
(forest, snow, desert if there is one): two or three kinds of trees, shrubs
and rocks each. Free assets are fine. On it only the Dwarf base and one unit
of each dwarf we have. The owner looks, corrects, and we go again.

## Context

References: eight Steam screenshots and the reveal trailer (not kept in git).
They show three families: the north (dark grass, purple-grey mud, near black
conifers), the snow (blue white, frosted conifers, capped rocks) and the dry
south (golden grass, sandstone, cypress, agave, heath flowers, green sea).
No real desert has been shown; the sand here is our reading of the south.

The owner refused the conifers of T263, so the firs here are new, from scans.
That session also noted that a look test must run with the match screen.

## Acceptance checks

- [x] Own map, own materials and meshes: nothing under L_TerrainLook changes.
- [x] North, snow, dry south and sand, each with its own palette, two or more
      trees, shrubs and rocks.
- [x] Dwarf Citadel and one of each dwarf unit; units walk.
- [x] Side by side pictures with the references, colours measured.
- [x] Frame time measured.
- [x] Owner looks at the map: likes it, and sent it to `main` (2026-12-24).

## Report

- `L_Westeros` built; rebuild steps and measures in `unreal/NOTES.md`.
- Plants: 4 firs, 3 cypresses, a crooked tree (green, orange), 3 thorn trees, 2
  quiver trees, 2 bushes, heath in four colours, fern, agave; 10 kinds of rock.
  All from Poly Haven scans (CC0), but the agave, which is made by script.
- C++: `AWarPlaced`, and no victory check with fewer than two sides. The
  `Warlords.Game` tests pass; `check_westeros.py` passes 14 of 14, three times.
  Both went when T284 made the map a match.
- No Berserker: he is not in Unreal yet. The Citadel is the old light model.
- Not measured: blinking of the leaves. No independent reviewer ran.

## Second round

Owner (2026-12-24): likes the look. Are the colours of the units coherent with
the ground? If so, merge to `main`; if not, work on them, in Unreal or Blender.

- They were not quite: too light and washed. Fixed in the shared unit material in
  Unreal (`light_unit_color.ush`, `TEAM`); textures and models are untouched.
- Main merged into the branch. Waits for the owner's look at the units before
  it goes to `main`, as every map gets the new unit colours.
- `Warlords.Game`: 94 passed. `Computer.Match` failed in one run of the branch and in
  one of the T273 checkout, which has none of this code: it is unsteady, cause unknown.

## Accepted

Owner (2026-12-24): "Pode subir para o main e transformar em partida de verdade".
The match is T284, on the same branch. T278 had noted the lighter blue as the
owner's; the darker one here is newer and was shown before this answer. All eight
sides of T279 are darkened as much (`AWarGameMode::Dress`).
