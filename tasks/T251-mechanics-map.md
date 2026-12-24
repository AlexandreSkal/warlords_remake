---
id: T251
title: Canvas of all mechanics in the Hub
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T251-mechanics-map
depends_on: []
area: [hub]
scope: [hub/**, content/AGENTS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24 (T248): a canvas like the art genealogy (T148) with every
mechanic by segment, so that he sees which are WBC2's, changed, our own or unused.

## Requirements

1. Reads `content/mechanics-map/*.json` (format in its README); a validator
   refuses broken files and links.
2. Segments as groups of cards; a card shows name, decision and state in Unreal.
   Drag, zoom, fit, filter by decision and state, search.
3. A chosen card shows the WBC2 rule beside ours, source, question, linked
   mechanics (lit on the canvas) and the values file.
4. In the menu under Game; keyboard and narrow screens work.

## Acceptance checks

- [ ] Unit and browser tests fail before and pass after.
- [ ] Looked at on wide and narrow screens with the real files.

## Implementer report

## Review
