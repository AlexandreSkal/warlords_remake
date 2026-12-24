---
id: T197
title: Dwarf Infantry without the hat, everywhere
status: review
implementer: claude
reviewer: claude
branch: claude/T197-infantry-no-hat
depends_on: [T192, T196]
area: [art]
scope: [art/models/dwarves/dwarf-infantry/light/**, art/pipeline/styles/dwarves.md, content/art/**, tasks/**, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve concept/character v006 and animation/get-up v002 of the Dwarf Infantry in the Hub.
---

## Goal

Owner (2026-12-24), after the test of T192: "pode deixar o Infantry sem gorro".

## Implementer report

- `assemble.py` leaves the hat out by default; `hat` brings it back. The mesh is the
  one the owner saw in the test: 5,444 triangles, 515 vertices from far.
- Hub: `rig/body` v007 and all seven clips again on this body. The movements are
  identical (difference 0.0), so those whose movement the owner had approved are
  marked approved on the owner's word above. `get-up` never was and stays in review.
- `concept/character` v006, front and game picture without the hat, waits for the
  owner. It is the reference of the race for the next units.
- In Unreal: 20 of 20 at 200 cm/s, test keys work, audit has no warnings.
- After v006 is approved the Hub sends steps 3 to 10 back to redo: link the versions
  that still fit (`art-cli.js link`, all but the hat) and mark the steps again.
- Seen on the way: the jog (approved) also bends the head far down, from the same
  captured angry run as the old walk of the Runner. `head=` in `Mocap` would fix it.

## Review

Checked by the implementer only; no independent reviewer ran.
