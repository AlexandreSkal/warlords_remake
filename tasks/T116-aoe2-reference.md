---
id: T116
title: Age of Empires II DE reference workspace and Hub section
status: todo
implementer: claude
reviewer: claude
branch: claude/T116-aoe2-reference
depends_on: [T115]
area: [data, hub]
scope: [reverse-engineering/**, hub/**]
validation: [unit, e2e]
critics: [critic-data, critic-ui, critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). Age of Empires II DE is installed on pc-gamer (Steam app 813780,
`~/.local/share/Steam/steamapps/common/AoE2DE`). Study it like WBC2: units,
buildings, techs, and above all its user interface.

## Requirements

1. Extraction scripts for the game data (units with stats, buildings, techs,
   civilisations) and interface art, read-only on the install; output in a
   gitignored folder, documented in reverse-engineering/README.md.
2. Screenshots of the in-game UI (HUD, selection panel, command grid,
   production queue, minimap, resource bar, gates and walls), from a play
   session if it can be scripted; otherwise ask the owner for captures.
3. Hub: Reference gains "AoE2" beside "WBC2": units (as many as possible),
   buildings, techs, and a UI page with labelled regions like T115.
4. Never modify the install; extracted data and art stay out of git.

## Acceptance checks

- [ ] Tests for the extractors.
- [ ] e2e: AoE2 units list and UI page render with data and show an empty
      state without it.

## Implementer report

## Review
