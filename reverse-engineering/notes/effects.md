# Visual effects of the units (WBC2)

Which unit shows what when it shoots, casts, hurts or dies, read on 2026-12-29 for our own
effects (T639). Sources: `Army.cfg` (SHOOT), the unit records, the sprites in `GamePicts`, and the
program 1.04. **Seen** means the sprite was decoded and looked at; nothing was watched in a match.
Flight and damage: `combat.md`.

## What each kind of shot looks like

Set in `0x533820`. The sheets of arrows and bolts of magic hold the thing itself and five
smaller frames for its trail.

| Sprite | Looks like (seen) | Way | Units |
|---|---|---|---|
| EMA0 | arrow | fast, high arc | Dark Archer, Longbow, Squire, Dwarf Crossbow, Gladewarden, Kobold Sniper, Elven Hunter |
| EMA1 | silver arrow, white sparkles behind | fast, high arc | Sprite, Moonguard, Forestmaster (Fey titan) |
| EMA3 | spear | straight, goes through | Barbarian |
| EMA4 | long bolt | fast, straight, goes through | Ballista |
| EMA6 | several bolts side by side | fast, straight, goes through | Scorpion |
| EMC0 | round brown stone, turning | low arc | Troll |
| EMC1 | dark stone, turning | high arc, splash | Catapult, Bone Catapult |
| AOSX | the goblin himself, turning | arc, splash | Gobshooter |
| EMF0 | fireball, embers behind | straight | Fire Elemental, Liche, Red Mage, Lord Bane, Flame Cannon, Faerie Dragon, Horned Skull, RuneLord |
| EMF1 (no sheet) | stream of fire, sheets EFB0 to EFB7 | cone | Dragon, Dragonliche |
| EMM0 | pale blue bolt, tail | straight | Wisp, Imp, Druid, Goblin Shaman, Mystic, Pixie, Dryad, Water Elemental |
| EMM5 | the same in pink and red | straight | Gornak (Orc titan), Basilisk |
| EMM3 | green star | straight | Minotaur, after his upgrade |
| EMM1 | lightning | at once | Ancient Wisp, Skull of Sartek, Sorceror, Summoner, Hellbore |
| EMM2 (no sheet) | lightning, another colour | at once | White Mage, Tempest, Lightning Hawk, King Khalid |
| EMM4 (no sheet) | lightning, a third colour | at once | Black Mage, Kargoth (Dark Elf titan) |

`Army.cfg` also gives a shot to units whose range is 0 (heroes EMA1, King Lunarion EMA1, Giant EMC0).
They do not shoot unless something gives them range.

**Impact**: a unit or building that is hit gets a small puff of dust (EMX0), whatever hit it;
splash gives a larger one (EMX1) (`0x534600`, `0x534cd3`, `0x534d23`). WBC2 has no impact of its own
for fire, magic or arrows. Ours already have.

## Spells of the units

`0x421dd0` is the list of what units cast by hand: unit, mana, function. The name of the spell is ours,
from the manual text of the unit and the function.

| Unit | Spell | Mana | Looks like |
|---|---|---|---|
| White Mage, Unicorn | Heal Group | 40 | EZ11, column of white light |
| White Mage, Unicorn | Cure | 30 | EZ20, rays from the ground |
| Red Mage, Horned Skull | Ring of Fire | 40 | EZ06, fire bursts all around |
| Red Mage | Resist Fire | 30 | EZ28 and EZ29, embers on the unit |
| Black Mage | Hand of Ice | 20 | shards (`EMIS`, no sheet found) |
| Black Mage, Harpy | Drain Mana | 20 | EZ15, pink spikes on the victim |
| RuneLord | Doomstones | 30 | EMC0, stones from above |
| RuneLord | Stonecall | 100 | EZ34, orange ring where the elemental appears |
| Daemon | summons Imps | 40 | EZ34, the same orange ring |
| Summoner | Daemongate | 100 | EZ35, a larger orange ring |
| Summoner | Banish | 30 | EZ37 |
| Sorceror | Pillar of Fire | 35 | EZ32, column of fire that falls and spreads |
| Sorceror | Raise Zombie | 45 | EZ08, purple ring |
| Sorceror | Darkstorm | 40 | EZ27, pale skulls or stones |
| Vampire | summons bats | 40 | EZ08, purple ring |
| Mystic | Ring of Ice | 50 | EZ07, ice bursts all around |
| Mystic | White Ward | 25 | EZ22 and EZ20 |
| Goblin Shaman, Druid | Call Lightning | 40 | EZ09, bolt from the sky |
| Goblin Shaman, Druid | Light/Darkness | 50 | EZ19 |
| Goblin Shaman, Horned Skull | Berserker | 30 | EZ30, embers rising |
| Treant, Ancient Treant | Entangle | 20 | EZ16, roots |
| Moonguard, Scorpion | many shots at once | 20 | EMA1, EMA4 all around |
| Engineer | Earthpower | 40 | EZ00, blue burst |
| Blackguard, Elven Galleon | Invisibility | 35 | no sheet found |
| Banshee | Scare | 40 | no sheet found |

## What stays on a victim, and events

| What | Looks like (seen) | From | Code |
|---|---|---|---|
| Poison | green and yellow skull | Harpy, Spider, Queen Spider, Dark Archer, Assassin, Kobold, Quasit | EZ51, `0x512f40` |
| Disease | blue and red skull | Zombie, Goblin, Wolfrider after an upgrade | EZ52, `0x512ff0` |
| Alight | flames that stay, a flare at the start | Fire Elemental | EF04, EZ50, `0x51dce0` |
| Turned to stone | falls apart into stones | Basilisk, Gornak | EZ42, `0x51de20` |
| Gains a level | pool of warm light | every unit | EZ12, `0x51d910` |
| Titan dies | ten balls with fire (EZ06) or ice (EZ07) where they land | every titan | `0x534ddc`, `0x534ed3` |

Who is named in "From" comes from the manual text, not from the code.

## In our game now

The 24 units with a file in `unreal/units/` on 2026-12-29, besides the hero.

| State | Units |
|---|---|
| Shot made | Dwarf Crossbow, Squire, Ballista (arrows, T611); Catapult (stone); Red Mage, RuneLord (fireball); White Mage, Black Mage (magic); Dragon (breath); Dwarf titan (lightning and his death) |
| **Needs effects** | see the next table |
| Needs none of its own | Dwarf Infantry, Berserker, Lord, Runner, Smith, Peasant, Pikeman, Battering Ram, Eagle, Griffon |

| Unit | Missing | The rule is in the match |
|---|---|---|
| RuneLord | Doomstones: dust, cracks, light in the ground. Stonecall: the elemental just appears | yes |
| White Mage | Cure, Heal Group | no |
| Red Mage | Ring of Fire, Resist Fire | no |
| Black Mage | Hand of Ice, Drain Mana | no |
| Harpy | poison on the victim, Drain Mana | no |
| Daemon | summoning of Imps, souls it devours, its aura of Chaos | no; the aura as fear, not checked |
| Firebat | fire of its bite (damage of fire; WBC2 shows nothing) | yes, the damage |
| Minotaur | the green star of his upgrade | no |

For every unit: the light when it gains a level.

## Order proposed

1. RuneLord, both spells: the only ones that already work and look unfinished.
2. Gaining a level: one effect, all units.
3. The mages of the Humans, two spells each, together with their rules.
4. Harpy (poison, Drain Mana), then Daemon (summoning, souls).
5. With each race that comes into the game, by family, so that one effect serves many: spear (Barbarian),
   silver arrow (High Elves, Fey), blue bolt (8 units), lightning in other colours (10 units), then
   rings of summoning (5 units), skulls of poison and disease (10 units), turned to stone, alight.

## Open

- Spells 0x19 (Zombie) and 0x1a (Bronze Golem) of `0x421dd0` show EZ44, a blue ring, without mana. What
  they are was not read.
- `EMIS`, `EIPS` (Hand of Ice), `EILU` and `EILE` (Scare, Invisibility) are named in the code and are not
  sheets in `GamePicts`.
