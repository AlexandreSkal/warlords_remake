---
id: T730
title: The hero has mana and casts the spells of WBC2, and Magery works
status: review
implementer: claude
reviewer: codex
branch: claude/T730-hero-mana-and-spells
depends_on: [T723, T724, T725, T726]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, content/mechanics/hero-magic.json, content/mechanics/spellcaster.json, content/mechanics-map/**, content/balance/buildings/humans.json, reverse-engineering/notes/spells.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Teach the hero a spell in the console (warlords.HeroStudy), cast it from the Spells page (S), and answer the open questions
---

## Goal

Owner (2027-01-01): the mechanics must work exactly as in WBC2. The hero has mana and casts spells, and the Magery skill works at last.

## Result

- **Mana**: most and recovery by Magery 0 to 99, a start of one point for each level, shown on his panel.
- **Chance, level and cost** by sphere skill, modifier and Magery, from the program. The card says "Works N times in 100". Who fails pays too.
- **Casting**: page Spells, by button and key, 16 cards a page and one that turns it; the refusal is said on the screen. No spell of WBC2
  is aimed: each acts on the caster, or on those within its radius, so there is no target to choose.
- **Spells**: 65 of 103 work, for every sphere and not only those of our three races; the table is below.
- **Learning**: points, prices and conditions as in WBC2, saved with the hero. `WarMagic::Lessons` says what may be learnt, `Learn` learns it,
  `UWarHeroes::Study` does it and saves. There is no page for it yet: see "For T728".
- **Spell Research and Arcane Research** of the Humans teach the hero a random spell of level 1-2 and 3-4. Their `waits` are gone.
- **Computer**: its hero learns as in WBC2 and, every 3 s, casts the highest spell that is of use then with a chance of 40% or more. This choice
  is ours, simpler than WBC2's. The hero of a player casts alone only in the attitude Magic.

| Sphere | Works | Waits |
| --- | --- | --- |
| common | Shield, Silver Arrow, Heroism | - |
| healing | Heal Self, Cure, Blessing, White Ward, Heal Group, Invigorate, Sunshine, Major Healing, Life Ward | Resurrection |
| necromancy | Poison Cloud, Vampirism, Darkstorm, Ring of Ice | Raise Skeleton, Raise Zombie, Black Portal, Raise Wight, Call the Dead, Raise Champion |
| pyromancy | Hand of Flame, Soul Flame, Cauterize, Resist Fire, Ring of Fire, Firebreath, Berserker, Pillar of Fire, Armageddon | Fire Elemental |
| nature | Gemberry, Entangle, Shillelagh, Call Lightning | Summon Sprite, Summon Unicorn, Wall of Thorns, Summon Treant, Change Weather, Elementalism |
| alchemy | Charm, Acquire | Lesser Item, Transmute, Stone Golem, Minor Item, Summon Guardian, Major Item, Bronze Golem, Create Artifact |
| summoning | Phantom Steed, Blink, Home Portal, Daemongate | Summon Quasit, Circle of Power, Summon Imp, Eye of Oros, Soulharvest, Banish |
| illusion | Shadowform, Scare, Light/Darkness, Awe | Spectral Horde, Dragonfear, Invisibility, Call Shadow, Mutate, Transform |
| rune | Stoneskin, Gem of Wisdom, Dig, Earthpower, Resist Magic, Doomstones, Resist Missile, Stonecall | Summon Guardian, Rune Item |
| ice | Hand of Ice, Storm, Ice Armor, Calm, Ring of Ice, Freeze, Ice Floe, Freeze Magic, Ice Storm | Wall of Ice |
| chaos | Morph Combat, Morph Speed, Morph Health, Morph Damage, Morph Tower, Drain Mana, Learn Spell, Wildfire, Chaos Plague | Morph Resources |

Why they wait:

| Reason | Spells |
| --- | --- |
| the dead do not stay on the field as bodies to raise | Resurrection |
| the unit it brings has no model in the game yet | Raise Skeleton, Raise Zombie, Raise Wight, Raise Champion, Fire Elemental, Summon Sprite, Summon Unicorn, Summon Treant, Elementalism, Stone Golem, Bronze Golem, Summon Quasit, Summon Imp, Eye of Oros, Soulharvest, Call Shadow |
| the building it raises is not in the game yet | Black Portal, Wall of Thorns, Summon Guardian (alchemy), Circle of Power, Summon Guardian (rune), Wall of Ice |
| the dead leave no bones to raise | Call the Dead |
| it needs a page to choose the weather | Change Weather |
| the items of the heroes are not in the game yet | Lesser Item, Minor Item, Major Item, Create Artifact, Rune Item |
| it needs a page to choose what to exchange | Transmute, Morph Resources |
| it is not known yet which units WBC2 counts as extra-planar | Banish |
| illusions have no rules in the game yet | Spectral Horde, Dragonfear |
| nobody can be invisible in the game yet | Invisibility |
| a unit cannot become another yet | Mutate, Transform |

Nobody can learn one that waits, by points or by research. To open one, empty "Waits for" in `content/mechanics/hero-magic.json`.

## Where it differs, or is not known

- A lasting spell cast again starts its time again, instead of adding up.
- Hand of Flame lands at once, without a missile. Hand of Ice hits the first in its way.
- Doomstones of the hero strikes at once; that of the RuneLord stays as the owner decided.
- On a wall, a hero cannot use Blink or Home Portal: our walls have a top to walk on, WBC2's do not.
- Morph Health moves the present hits with the most; not seen in the program.
- Which units count as extra-planar was not found, so Banish waits.
- A research finished without a living hero is lost, as in WBC2. On the bench it waits for a hero.
- Start options that give more mana belong to T729.
- Looks: existing effects stand in. Need their own: the rings, Pillar of Fire, Armageddon, Firebreath, Entangle, Shillelagh, Phantom Steed,
  Shadowform, Doomstones of the hero, Ice Storm, Wildfire, the morphs, Poison Cloud, Blink, Home Portal and Daemongate.

## For T728

`FWarHeroMagic::Extra` and `Degree` take what abilities add to a sphere and its Mastery. The learning page should call `WarMagic::Lessons` and
`UWarHeroes::Study`; until then only the console (`warlords.HeroStudy`) and the research teach.

## Tests

All groups of `Warlords.Game` pass, each run alone. New: `Magic.*` (9) and `Hud.Screen.HeroMagic`, which casts every working spell by key and
by click; `Hud.Screen.About` checks that the text of every spell fits its card. Most tests were written after the code; a build with faults on purpose
(no charms, half the cost, no start mana, gem kept, research not read) made five of the nine fail, then it was put back.
Not tested: a real window, and a hero saved before this task.

## Review

(Reviewer and critic findings, decision.)
