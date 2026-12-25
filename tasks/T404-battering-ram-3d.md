---
id: T404
title: Battering Ram in 3D, high detail and light models
status: review
implementer: claude
reviewer: claude
branch: claude/T404-battering-ram-3d
depends_on: [T337]
area: [art]
scope: [content/art/dwarves/asba/**, art/models/dwarves/asba/light/**, art/models/dwarves/ballista/light/make_high.py, art/pipeline/README.md, tasks/T404-battering-ram-3d.md, tasks/T337-battering-ram-views.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the high detail and the light model of the Battering Ram in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from the approved views, the high
detail models in Tripo (art step 5), then the light model inside the unit
standard (art step 6).

## Acceptance checks

- [x] High detail model of the five parts, compared with the views.
- [x] Light set of the same shape, at most 6,000 triangles with six wheels and two slings.
- [x] `verify.py` passes; the light set looks the same at game size.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `tripo` and `light`.

## Implementer report

- Change from the request: no model here is from Tripo. The frame, log, sling and wheel use the exact Blender solid of
  the approved views, as for the Ballista (T311). Only the head went to Tripo: it made one (task
  01a2aeb7-dff3-75a3-91bb-6b92b62359aa, credits spent), but the file server answered 403 (Cloudflare), as in T347, T361
  and T387, also on the one HTTP/2 retry the Tripo guide allows. Not worked around further. Do not generate it again;
  the owner can download it in Tripo Studio (model 01a2aeb9-20c0-7279-8e8b-f9b07b294db8).
- The head was modelled in Blender on the four approved drawings (`make_head.py`); `drawings-above-model-below.png`
  in `model/head` compares them. Its two sides are equal; the beard is plainer from behind than drawn.
- Light set 5,983 triangles: frame 2,092, head 1,189, log 398, two slings of 330, six wheels of 274.
- Found on the way: the blue halves of the shields are inside out in the solid and baked pale; corrected.
- Known up close: the bark is painted on a smooth trunk, wheels and horns are slightly angular, rope ends are plain.
- `ballista/light/make_high.py` now takes the solid of another machine. Its default was not run again.
- Sizes, axes and notes for step 7 in `art/models/dwarves/asba/light/README.md`.

## Review

Self-review by Claude, by eye against the views and with `verify.py`; no independent reviewer ran.
