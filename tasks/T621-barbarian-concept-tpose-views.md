---
id: T621
title: Concept, T-pose and views of the Barbarian
status: review
implementer: claude
reviewer: owner
branch: claude/T621-barbarian-concept-tpose-views
depends_on: [T620]
area: [art]
scope: [content/art/barbarians/barbarian/**, art/concepts/barbarians/**, tasks/T621-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the T-pose and the four views of the Barbarian; approve the base prompt on /races/barbarians/reference
---

## Goal

Owner, 2026-12-29 (chat): the final sheet of T620 goes into the Hub, approved; then the T-pose and the views.

## Context

- The owner approved the sheet in the chat, so `concept/option-a` and `concept/character` are approved on that word. There are no
  options B and C: one approved option is enough for the step (T241).
- The base prompt of the race is still a draft: the pictures were made with `art-cli.js prompt barbarians --draft`. The prompts in
  `art/concepts/barbarians/barbarian/` come after that text.
- The paint covers his right half only: the right side is never the left one mirrored.

## Implementer report

- In the Hub, `/production/art`, Barbarian: `concept/option-a` and `concept/character` approved; `concept/body` v001 (T-pose) and
  `views/body` v001 (front, left, back, right) wait for the owner.
- All pictures come from GPT Image 2.5 on the page of Tripo Studio, at no credits: 15 of the 100 free pictures used so far.
- Views drawn by `tripo_generate_multiview_images` (MCP) were rejected: the back of the loincloth became a straight skirt, the paint
  was patchy, the sides were not true profiles and the necklace was missing.
- `art/concepts/humans/finish_views.py` put the four on one height (scales 1.008 to 1.011 against the front).
- Known small differences: the left side has a studded belt strap that the front does not show the same way, and its front flap is
  slightly longer.
- Left for the next step (`gear`): spear and shield apart from the body.
- Checks: views compared side by side on lines; `art-cli.js validate`. No independent reviewer ran.
