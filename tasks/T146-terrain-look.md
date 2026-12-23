---
id: T146
title: Study a living terrain look in Unreal and shortlist paid packs
status: review
implementer: claude
reviewer: claude
branch: claude/T146-terrain-look
depends_on: [T143]
area: [art]
scope: [unreal/**, tasks/T146-terrain-look.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Judge the L_TerrainLook pictures and wind clip; decide whether to buy a pack.
---

## Goal

Owner request (2026-12-23): the terrain is ugly and dead. Wanted: grass that
moves, different kinds of ground, black soil for dead land, livelier parts
and small dirt trails, in Unreal 5. Paid packs are fine if a test convinces.
Reference: Game of Thrones: War for Westeros (look only).

## What makes the reference work

Official Steam screenshots (YouTube refused the download of the linked IGN
video, so only its public thumbnails were seen): dark desaturated ground,
clear zones of grass, black soil and trails with ragged edges, wet mud that
glints, short real grass, loose stones, side light.

## Result

`/Game/Warlords/Maps/L_TerrainLook`, CC0 Poly Haven textures plus our own
grass meshes. Build steps in `unreal/NOTES.md`.

- 1920x1080, default view, uncooked -game run with another editor open:
  22.3 ms per frame, 19.3 ms without grass (one run each).

## Open

- Grass hides feet and lower legs; may need to be shorter.
- Dwarves read too dark: they need team colour, not more light.
- No nav mesh in this level, and no terrain painting by hand tried yet.
- 22 ms is above a 60 fps budget; most of it is not the grass.

## Paid packs (Fab listings read 2026-12-23, BRL before tax)

- Quixel Megascans mud and soil surfaces: listed free.
- World Forge Landscape Auto Material (5.3-5.9): R$169.72. Puddles, RVT.
  Hand-painted layers not mentioned; ask the seller.
- Advanced RVT Decals: R$67.85. Trails and mud patches; version not listed.
- Strong winds - Grasslands: R$28.24. Listed only for 5.2-5.6.
- Medieval Warzone Environment: R$356.49. Battlefield props; has a demo.
- No listing confirms Linux. Fab refunds need the pack never downloaded
  (14 days; from search excerpts of the policy).

## Review

No independent reviewer ran. Checked by pictures only; no automated test.
