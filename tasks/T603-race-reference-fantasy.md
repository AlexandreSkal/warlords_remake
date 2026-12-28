---
id: T603
title: Fantasy games instead of Age of Empires in the race references
status: review
implementer: claude
reviewer: claude
branch: claude/T603-race-reference-fantasy
depends_on: [T602]
area: [art]
scope: [content/art/*/reference.json, art/pipeline/**, PROGRESS.md, tasks/T603-race-reference-fantasy.md]
validation: [unit]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Read, change or approve the base prompts on /races/humans/reference, /races/minotaurs/reference and /races/daemons/reference
---

## Goal

Owner, 2026-12-28: the format is good; take Age of Empires II out, its barbarians are peoples of real history. Look at games with a mythical,
Tolkien-like culture: Middle-earth, Heroes V, Master of Magic, Baldur's Gate.

## Requirements

1. No Age of Empires picture on a reference page, and the rule is written in `art/pipeline/README.md`.
2. Every race has pictures of such games, with what to take and what not.
3. Humans, Minotaurs and Daemons get background, base prompt and proofs, the next three after the format was accepted.

## Implementer report

- The pictures are official screenshots from the Steam pages of the games, cropped, outside git; each one links to its page.
- Few of them show Barbarians: two pictures, and links for the Dunlendings (Weta) and the Barbarians of Master of Magic.
- The base prompts of the Barbarians and the Dwarves did not change, so their proofs still fit.
- Only the WBC2 sheet went into the proofs, not the pictures of other games.
