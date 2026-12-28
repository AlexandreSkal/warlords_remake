---
id: T602
title: A reference page and an approved base prompt for each race
status: review
implementer: claude
reviewer: claude
branch: claude/T602-race-reference
depends_on: [T601]
area: [hub, art]
scope: [hub/**, content/art/*/reference.json, art/pipeline/**, art/concepts/common/race-proofs/**, AGENTS.md, PROGRESS.md, tasks/T602-race-reference.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Read, change or approve the base prompts on /races/barbarians/reference and /races/dwarves/reference
---

## Goal

Owner, 2026-12-28: in Races, a race such as the Barbarians has a "Reference": pictures from WBC2 and other games, a background, and from them a prompt that
can be read and validated, which all portraits must follow at least.

## Requirements

1. A page for each race with pictures by source, background, prompt, proofs, pages; the owner edits, approves and adds pictures.
2. An approval belongs to one text; the CLI gives agents only an approved prompt.
3. All twelve races start with their WBC2 pictures. Barbarians (pilot) and Dwarves have background, prompt and proofs.

## Implementer report

- `node --test`: 362 pass. Browser suite: 230 of 231 pass in three parts at once; the one that failed (`entity-pages`, model with keyboard) passes alone.
- Pictures of other games are not downloaded: AoE2 comes from the installed game, two paintings from Wikimedia Commons are public domain, the rest are links.
  The owner can add any picture on the page.
- The buttons of the Flow tell their run to start from the base prompt, for people of a race.
- The other ten races have pictures only. No independent reviewer ran.
