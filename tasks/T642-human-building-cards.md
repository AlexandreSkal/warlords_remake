---
id: T642
title: The cards of the Human buildings painted again after the WBC2 buildings
status: review
implementer: claude
reviewer: owner
branch: claude/T642-human-building-cards
depends_on: [T607]
area: [art]
scope: [content/art/humans/**, content/ui/pictures/**, art/concepts/ui/card-style/**, art/pipeline/README.md, tasks/T642-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the building cards at /races/humans/tech-tree and say which should be drawn again
---

## Goal

Owner, 2026-12-29 (chat): the pictures of the Human bases are bad and not true to the base. Make them after the originals, but
better, as those of the Dwarves are.

## Context

The cards of the Dwarves keep the view and the parts of the WBC2 building. Those of the Humans (T607) were drawn from our sheet seen
from the front at eye level: the Palace lost its open court and its buttresses, the yards of Barracks and Stable could not be seen.

## Implementer report

- 13 cards: Palace levels 1 to 5, Barracks, Stable, Market, Smithy, Archery Range, Cathedral, Library, and the Tower, which had only
  its 3D model.
- The first picture is now the WBC2 building (`wbc2:<CODE>` in `cards.tsv`): view, outline and parts. The second is our light model:
  materials and what is blue. Drawn with Codex ImageGen; full size in `~/Projects/warlords-media/ui/card-style/humans-t642/`.
- Not changed: walls, Eyrie, the 3D models. The former cards stay as older versions in the Hub.

## Review

Self-review by Claude: each drawing seen beside its original. No independent reviewer ran.
