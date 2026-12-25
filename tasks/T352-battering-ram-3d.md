---
id: T352
title: Battering Ram high detail and light models
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T352-battering-ram-3d
depends_on: [T337]
area: [art]
scope: [content/art/dwarves/asba/**, art/models/dwarves/asba/**, tasks/T352-battering-ram-3d.md, tasks/T337-battering-ram-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Download the head (GLB) from Tripo Studio to the PC; the Tripo file server refuses our automatic download
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the accepted parts and views,
the high detail models (art step 5), then the light model inside the unit
standard (art step 6).

## Acceptance checks

- [ ] High detail chassis, log, sling, wheel (solid) and head (Tripo).
- [ ] Light set of the same shape, at most 6,000 triangles with six wheels and two slings.
- [ ] `verify.py` passes; the light set looks the same at game size.
- [ ] Everything in the Hub as review.
- [ ] Owner accepts the high detail and light models.

## Implementer report

- Chassis, log, sling and wheel: the solid of T337 is the high detail model
  (`make_high.py`), `make_light.py` builds and bakes the light ones.
- Head: Tripo HD v3.5 multiview succeeded, task 01a2ad19-9d72-7048-a17f-3041a552379f,
  model 01a2ad1a-db1b-7ab5-ada6-dd3e76757f2a. The exports (GLB, FBX) succeeded too, but
  Cloudflare in front of Tripo's file server answers 403 "you have been blocked" to curl
  (2026-12-25, 09:10-09:13). Not worked around by posing as a browser. Do not generate it again.
- Next, when the GLB is on the PC: decode it with `npx @gltf-transform/cli copy`, put it in
  the machine (collar radius 0.35 at z 1.42, its rear edge at y -2.73, see `machine_sides.py`),
  reduce to the triangles left, bake, `make_set.py`, `verify.py`, Hub, merge as review.
- Working files: `~/.cache/warlords-T352` (`high/`, `light/`).

## Review

(open)
