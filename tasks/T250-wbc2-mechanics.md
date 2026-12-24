---
id: T250
title: Study every WBC2 mechanic, by segment
status: review
implementer: claude
reviewer: claude
branch: claude/T250-wbc2-mechanics
depends_on: []
area: [data, gameplay]
scope: [content/mechanics-map/*.json, reverse-engineering/notes/**, reverse-engineering/scripts/**]
validation: [unit, manual]
critics: [critic-data]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24 (T248): know every mechanic of WBC2 well enough to build it
again in Unreal, and record beside it what Warlords does.

## Requirements

1. One file per segment in `content/mechanics-map/`, in the format of its README.
2. Every mechanic has its rule with numbers, its source and how sure we are.
3. Every difference with a decision in T248 is `open`, with a question and a
   recommendation for the owner.
4. Findings from the program go to `reverse-engineering/notes/` too.

## Acceptance checks

- [ ] Each segment covers its part of the manual, the notes and the data files.
- [ ] Nothing guessed is marked as confirmed.

## Implementer report

Five agents wrote the 12 segments of `content/mechanics-map/` and the Dwarves
buildings (`content/balance/buildings/dwarves.json`); program addresses are in
`reverse-engineering/notes/`. Most rules were read from the program. Checked in
play: blow and walking speed, a stopped site, the hero's panel. What stays
unknown is marked `guess` on its card. Not reviewed by an independent critic.

## Review
