---
id: T641
title: Pictures of the hero items, without values
status: review
implementer: claude
reviewer: owner
branch: claude/T641-hero-items-pictures
depends_on: []
area: [art, hub, data]
scope: [content/heroes/items/**, content/mechanics-map/heroes.json, art/concepts/hero-items/**, hub/**, reverse-engineering/notes/heroes.md, tasks/T641-*, PROGRESS.md, AGENTS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at /heroes/items, and say if shield and standard share one place
---

## Goal

Owner, 2026-12-29 (chat): start the items of the heroes. See which kinds WBC2 has and which our hero sheet needs, then make
pictures only, without values: the new places change the balance, so values and sets are defined with the balance. The
standard needs a place of its own beside the weapon. Path of Exile 2 may be a reference. Not too many, because weapons,
shields and standards get 3D models, worn by the hero.

## Found

- WBC2: ten kinds in seven places; shield and banner share a hand, armor and necklace share a place
  (`reverse-engineering/notes/heroes.md`).
- The approved hero sheet (`ui/match-hud`, VE02) has eleven places, a Banner among them, low on the left. The sheet in the
  Unreal game has no places for items yet.

## Requirements

1. The 24 artifacts of WBC2, and what is missing so that every place of our sheet has at least two items.
2. A picture for each, no values. One look for all, one motif for each set.
3. A page in the Hub with all of them by place.

## Implementer report

- 33 items in `content/heroes/items/`: the 24 artifacts; five more names of WBC2 (Spear of Ankh, Shield of Light, Helm of Command, Ring
  of Life, Ring of Grak); four of ours (two gloves, two belts). By place: weapon 9, shield 3, standard 3, helm 4, armor 2, gloves 2,
  boots 2, belt 2, necklace 4, ring 2. Fifteen get a 3D model.
- Drawn by Codex ImageGen, eight at a time, no Tripo credits; all 33 first drawings are used. How: `art/concepts/hero-items/README.md`.
- Hub: `/heroes/items`, pictures on the page of each item, link in the menu.
- Tests: `hero-items.test.js` failed first (module missing), now all 383 unit tests pass; e2e heroes-magic, router, navigation and
  mobile, 25 pass.
- Known: the poles of the standards are short in the picture; the 3D ones must reach the ground. The barbs of the Vampiric Blade are
  on one side only.

## Second round (owner, 2026-12-29, chat)

- Axe and hammer added: Skullcleaver, Forgemaster's Hammer. 36 items now, weapon 11 and standard 4.
- Only weapons, shields, helms, armor and standards change the look of the hero: 24 items get a 3D model, the other 12 are pictures for
  the inventory. The Hub page says which.
- Shield worn: a basic standard on the back (`plain-standard`, drawn). A standard item worn: that one, more elaborate, in the hand.
- To confirm: so shield and standard share the left hand, as in WBC2, and only one of the two items is worn at a time. The
  approved hero sheet has a place for each; it is not changed yet.

## Next

After the approval: views and 3D of the 24 items that change the look; the places in the Unreal hero sheet; values with the balance.

## Review

Self-review by Claude: every picture looked at. No independent reviewer ran.
