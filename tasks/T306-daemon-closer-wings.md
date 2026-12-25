---
id: T306
title: Daemon light model, wings closer together
status: review
implementer: claude
reviewer: claude
branch: claude/T306-daemon-closer-wings
depends_on: [T302]
area: [art]
scope: [content/art/daemons/aade/**, art/models/daemons/daemon/light/**, tasks/T302-daemon-3d.md, tasks/T306-daemon-closer-wings.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/light VA02 in the Hub; accept it or ask for changes
---

## Goal

Owner request from the Hub (2026-12-24, note r001 on `model/light` v001): the
wings are badly placed on the back, too far apart; they should be closer.

## Acceptance checks

- [x] The wing roots are close together and sit in the back, seen from behind.
- [x] Body, wing and whip unchanged; at most 6,000 triangles.
- [x] In the Hub as review, with a before and after picture.
- [ ] Owner accepts it; then mark `light`.

## Implementer report

- Only the place of the wings in `make_set.py` changed: gap between the roots
  0.07 of the body height (was 0.25), sunk into the back, leaning back 12 degrees.
- The span falls from 2.0 to 1.78 body heights; the wing itself is the same size.
- `verify.py` passes; 5,996 triangles with both wings.
- A deeper root was tried and refused: the shoulder came through the wing.

## Review

Self-review by Claude; no independent reviewer ran.
