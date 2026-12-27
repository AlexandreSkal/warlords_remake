---
id: T532
title: Proposals for a new match UI, and later a UI flow in the Hub
status: review
implementer: claude
reviewer: codex
branch: claude/T532-ui-proposals
depends_on: []
area: [art, docs]
scope: [art/concepts/ui/**, tasks/T532-ui-proposals.md]
validation: [manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick HUD option D, E or F, and say if troops can be trained from anywhere
---

## Goal

A more modern HUD inspired by WBC2 that leaves the battlefield visible: an open
middle as in AoE2 and War for Westeros, the hero, and pop-ups to build and cast
(owner, 2026-12-27). Proposals in the chat first; the Hub flow follows the choice.

## Scope

Mock-ups only. The Classic UI (T120) stays in the game until the owner picks.

## Acceptance checks

- [x] Three layouts, each with hero, army, citadel, build and spells.
- [x] No cut text (`render.mjs`), and the covered part of the screen measured.
- [ ] The owner picks one.
- [ ] Next task: UI flow in the Hub with versions and options, as for units.

## Implementer report

Covered without a pop-up: A 14.2%, B 11.9-15.4%, C 6.4-6.5%; today about 22%.
With a pop-up: A 25.3-27.7%, B 22.5-24.4%, C 16.7-18.6%. Recommended: B.
See `art/concepts/ui/hud/README.md`.

Round 2 (owner, 2026-12-27: hero fixed with HP, mana and some numbers; armies of Ctrl+1, 2 top
left; the Citadel opens a pop-up like Build above the minimap; a hero sheet with armor slots
laid out as in Path of Exile 2): options D 14.4%, E 13.6%, F 14.8% without a pop-up,
25.1-27.1% with one. Recommended: E. Its Troops tab trains from every building, a new rule.
The hero sheet has gloves, belt and rings, which WBC2 has not. Items are not in the game yet.

## Review

No independent critic ran.
