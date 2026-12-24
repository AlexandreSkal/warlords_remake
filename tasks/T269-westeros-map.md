---
id: T269
title: A second map beside the present one, with the environments of War for Westeros
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T269-westeros-map
depends_on: [T263]
area: [art]
scope: [unreal/**, tasks/T269-westeros-map.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at L_Westeros in the editor and say what to change in each environment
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

T263 (another session) made the conifers; they are used here as they are.

## Acceptance checks

- [ ] Own map, own materials and meshes: nothing under L_TerrainLook changes.
- [ ] North, snow, dry south and sand, each with its own palette, two or more
      trees, shrubs and rocks.
- [ ] Dwarf Citadel and one of each dwarf unit; units walk.
- [ ] Side by side pictures with the references, colours measured.
- [ ] Frame time measured.
- [ ] Owner looks at the map.
