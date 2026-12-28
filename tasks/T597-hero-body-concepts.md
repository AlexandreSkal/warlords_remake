---
id: T597
title: Final concepts of the Axe Woman and the Rune Elder, the two new bodies of the Dwarf hero
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T597-hero-body-concepts
depends_on: [T595, T598]
area: [art]
scope: [content/art/dwarves/dwarf-hero-axe-woman/**, content/art/dwarves/dwarf-hero-rune-elder/**, art/concepts/dwarves/dwarf-hero-axe-woman/**, art/concepts/dwarves/dwarf-hero-rune-elder/**, art/concepts/dwarves/hero-looks/final/**, tasks/T597-hero-body-concepts.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve concept/character of both bodies in the Hub, or say what to change
---

## Goal

Owner (chat, 2026-12-28): the new bodies are the Axe Woman and the Rune Elder. Step 2 of the ten art steps for both.

## Requirements

1. `concept/option-a` is the option the owner chose; `concept/character` has the strict front with empty hands, the back, the weapon
   alone and the battle.
2. The weapon is a mesh of its own on `weapon_r` in every later step, never joined with the body (owner).
3. The standard is that of the Dwarf Hero, `dwarves/dwarf-hero` `model/standard`; it is not drawn again.
4. The Rune Elder loses the knotwork of the option.

## Acceptance checks

- [ ] Each picture looked at against `parts.txt` of the body.
- [ ] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

## Review
