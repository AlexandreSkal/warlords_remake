---
id: T731
title: Items of the heroes as in WBC2, worn, carried, found in chests and made by spells
status: review
implementer: claude
reviewer: codex
branch: claude/T731-hero-items
depends_on: [T641, T728, T730]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, content/mechanics/hero-items.json, content/mechanics/hero-magic.json, content/mechanics/hero-abilities.json, content/mechanics-map/**, content/ui/**, reverse-engineering/notes/heroes.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: In a match press O, walk the hero to a chest, take, wear and drop items; with a hero who knows Lesser Item cast it and choose one
---

## Goal

Owner (2027-01-01): the mechanics must work exactly as in WBC2. Heroes wear and carry items, find them, make them by magic and keep them.

## Result

- **Rules** (`Hero/WarItem`, values in `content/mechanics/hero-items.json`): seven worn places, a backpack of four, ordinary items with up to
  three bonuses, 24 artifacts, the powers of the eight whole sets. Only worn items count, shown as "+n" beside the skill.
- **World** (`Hero/WarItems`): chests on the map, the backpack left where a hero falls, items of the hero of a computer, command `item`.
- **Spells**: Lesser, Minor and Major Item, Create Artifact, Rune Item. So the abilities Research and Artifice can be bought.
- **Page Items**: key O or the button on the hero's portrait. It opens by itself at a chest and for the choice of a spell.
- **Saved** with the hero, at the end of a match like his experience; heroes saved before have none and load as they were.

## Where it is not WBC2

| WBC2 | Here |
|---|---|
| Three treasures in four are resource carts | They give nothing: carts are not in the game |
| Treasures by map size 64, 128, 192, 256 | Our map has 110 cells, which is no size of WBC2: two treasures, as WBC2 does for other sizes |
| Names of items with three bonuses | From a list of 36 made of its syllables |
| Quests give items | No quests yet |

## Unknown

- Whether a computer ever wears or picks up an item (only the filling of his backpack was found): here he does not.
- Whether Cancel in the choice of a spell costs the mana: here it does not.
- Resistance seems to give a hero armor in WBC2 (`0x51c757`); not in our game, not changed here.
- An inventory between matches: none was found in WBC2, so there is none.

## Art missing

A model of the chest (plain shapes now), and pictures of ordinary items (letters now; artifacts have theirs).

## Acceptance checks

- [x] Each rule, chest, fall, spell and set tested, failing first.
- [x] Every action by click and by key (`Hud.Screen.Items`).
- [x] A saved hero without items loads.
- [ ] Seen on a real screen.

## Review

Review with T732 (2027-01-01, `game-critic`), all fixed with tests: items taken after the end were not saved; a chest opened the page while the player led others
(now only with the hero alone in hand, else a message: differs from WBC2); O with a garrison; the work in every blow; one artifact in two chests.
Seen in a hidden window: chest, page, taking and wearing.
