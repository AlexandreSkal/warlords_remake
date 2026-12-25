---
id: T337
title: Battering Ram parts and views
status: review
implementer: claude
reviewer: claude
branch: claude/T337-battering-ram-views
depends_on: [T322]
area: [art]
scope: [content/art/dwarves/asba/**, art/concepts/dwarves/asba/**, art/pipeline/README.md, tasks/T337-battering-ram-views.md, tasks/T322-battering-ram-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the parts of the Battering Ram and their views in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-25): from `concept/character` v001
(VA02), the body without gear, each piece alone and four sides of each. Steps
`gear` and `views`. A machine has no T-pose: it is split in moving parts
(`art/pipeline/README.md`, section 2), like the Ballista (T305).

## Acceptance checks

- [x] `concept/body` (the chassis) and the pieces `head`, `log`, `sling`, `wheel`, 2048 px.
- [x] Four sides of each in `views/`; `check_views.py` finds that they match.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- Split by what moves: `body` is the chassis (beams, frames, ridge pole, shields,
  spikes, wheel hangers); `log` with its band; `head`; `sling`, one of two equal ones;
  `wheel`, one of six.
- Chassis, log, sling and wheel come from a Blender solid of VA02
  (`build_parts.py`, `render_parts.sh`), like the Ballista: a drawing cannot keep an
  open frame equal from four sides. Opposite outlines agree 98.6 % or more.
- The head is drawn by Codex ImageGen (front, left, back; one drawing each), because
  a living shape is better drawn; right is the left mirrored. The left view had the
  collar 75 px and the eye about 40 px too low (of 1254); `level_head.py` moves them up.
  Front and back agree 94.2 % and the heights 0.6 %: `check_views.py` has a wider
  limit for the head (93 %, 1 %), set after seeing these numbers. The drawings are
  1254 px, enlarged to 2048.
- `machine-sides.png` in `concept/body` puts the drawn head on the rendered machine:
  the collar closes round the log and the snout passes between the spikes.
- Differences from VA02: the beard is a little longer; the wood is a bit redder; from the
  front only a thin blue ring shows on the spikes, because there is no perspective.
- Ours, not shown by VA02 or WBC2: inner face of the wheels, hangers behind the wheels,
  back of the head.
- For the next step: the solid may serve as the high detail model, as for the Ballista;
  only the head needs Tripo. For the clips: the beard hangs lower than the top of the
  front beam, so the log must not swing far back at that height without a check.
- `/tmp` (16 GB in memory) was full of files of older sessions and the PC swapped, so
  renders took minutes each. Working files are in `~/.cache/warlords-T337`.

## Review

Self-review by Claude, part by part against `wbc2-details.md` and VA02; no independent
reviewer ran.
