---
id: T078
title: Chain any commands with Shift
status: done
implementer: claude      # session opened by the owner, 2026-12-15
reviewer: claude
branch: claude/T078-command-queue
depends_on: [T076, T077]
area: [simulation, gameplay]
scope: [game/**, simulation/**, bridge/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Holding Shift chains different commands, as in Age of Empires 2. A Peasant told
to build and then to walk somewhere does both in that order.

## Acceptance checks

- Build, resume, move, gather and attack can follow each other in any order.
- A chained building is placed and paid for at the click. The Peasant starts it
  when its turn comes.
- A command without Shift drops the rest. Placed sites stay and can be resumed.
- Commands that became impossible are skipped.
- Gathering has no natural end: a new command interrupts it. Gathering that
  already had a follower when it started lasts until the deposit runs out.

## Implementer report
simulation/queue_test.cpp was written and failed before the command queue
existed, then the queue was implemented as a whole rather than one test at a
time. The Godot chain test failed before the controls were connected.
A normal build order now shows a dot on its site, so one older assertion changed.

## Review
Self-review by the implementing session. No independent reviewer ran.
