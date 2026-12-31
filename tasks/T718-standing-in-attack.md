---
id: T718
title: Griffons that stand still in an attack
status: review
implementer: claude       # the owner asked in chat, 2026-12-31
reviewer: codex
branch: claude/T718-standing-in-attack
depends_on: [T713, T717]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, content/mechanics-map/**, tasks/T718-*, PROGRESS.md]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: place the same fight again in "Army against army"
---

## Goal

Owner, 2026-12-31 (chat): with Griffons in the army, some stood still and did not advance when told to attack.

## Causes found

The log of his match had the armies: 120 Dwarves with 20 Griffons against 60 Orcs, 40 m apart. The same fight as a test:

- Up to 11 of 11 living Griffons stood still behind their own line of shooters, their target 12 m away. A flier was held up by
  units on the ground like one who walks.
- The whole army waited up to 5 s before it set out: the middle of a shape with engines or fliers behind is not the middle of its
  units, so an army already in formation formed up again, a few metres on.

## Acceptance checks

- [x] The fight of the owner as a test, `Battle.Ranks.Fliers`: hardly a Griffon stands still. Seen failing first.
- [x] An army that stands in formation sets out at once. Seen failing first.
- [x] The same fight looked at in the game.

## Report

- A flier under way or in a fight meets only other fliers. With nothing to do it has come down and takes its place among the others.
  Fliers look for a free place beside an enemy like those on foot. They still go round buildings, water and cliffs, as before.
- Griffons still for 2 s or more: 11 before, 1 at most now. The army sets out at once.
- `Battle.Ranks` allows 20 % stuck, not 15: the runs differ (7 to 15 %), before T713 they had 23 to 52 %.
- No independent reviewer.
- Open: `Computer.Match`, two computers to the end of a match, fails now and then at its limit of 5,400 s: 2 of 19 runs here, 1 of 9 on T717,
  so not from this change; not measured before T713. In the one looked at both sides were even and an attack was under way; in the other
  computer 1 stood for minutes with 19 soldiers against none, not explained. The test now prints who still stands and what he does.
