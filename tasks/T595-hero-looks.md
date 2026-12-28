---
id: T595
title: Looks of the Dwarf hero, four new bodies and eight portraits to choose from
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T595-hero-looks
depends_on: [T567]
area: [art]
scope: [content/art/dwarves/hero-bodies/**, content/art/dwarves/hero-portraits/**, art/concepts/dwarves/hero-looks/**, tasks/T595-hero-looks.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner (chat, 2026-12-28): the player customizes the hero. He chooses the civilization, one of three bodies, which is what
walks on the map, and one of several portraits, as in WBC2. The Hub must hold several versions of one hero, as it does for
the styles of the bases. After that come the spells, one school at a time, first the common ones.

This task is only the pictures to choose from.

## Requirements

1. The present Dwarf Hero is body 1. Four new bodies are proposed; the owner picks two.
2. Every body carries the standard of the Dwarves in the left hand and a weapon for one hand in the right, so that the
   skeleton and most clips of the Dwarf Hero can be used again. Bodies are told apart by outline from the game camera.
3. Eight portraits in the painted style of the cards (T587, option D).
4. A body and a portrait are looks only: no attribute depends on them.
5. No sliders for face or body (owner).
6. Owner (chat, 2026-12-28): the two new bodies are made with the weapon apart, a mesh of its own on `weapon_r`, not joined
   with the body as in `model/assembled` of the present hero.
7. Owner (chat, 2026-12-28): one standard for now. Other standards of the Dwarves are decided with the items.

## Later tasks

- Hub: several bodies and portraits of one hero, as `buildingStyles` does for bases.
- Game: name, body, portrait and colour kept with the hero; now `UWarHeroSave` holds one hero for each unit type.
- Game: the screen that makes and chooses a hero.
- Weapons that change: today body, hammer and standard are one mesh with one texture. The pieces exist apart in
  `model/light`, and the rig has `weapon_r` and `weapon_l`.

## Acceptance checks

- [ ] Four bodies and eight portraits in the Hub, in review, each looked at against its text.
- [ ] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

## Review
