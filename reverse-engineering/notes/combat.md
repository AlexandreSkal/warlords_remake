# Combat rules (WBC2)

Status: **confirmed in code** for melee and damage; missile partly.
`scripts/extract_combat.py` → `extracted/combat.json` (tables read from the
executable + rules + examples). `scripts/test_combat.py` checks the tables
against the manual.

## Damage — `FUN_00429aa0`

1. Hit quality multiplies base damage: death blow ×4, critical ×2, good ×1,
   marginal ×½, miss = 1 damage.
2. The damage type picks the defender armor: 0 piercing, 1 crushing,
   2 slashing, 3 fire, 4 magic (same order as `.arm` armor fields).
   Type 5 ignores armor. Type 6 uses piercing armor and subtracts
   (fire armor + 1) / 2, then adds 5 (purpose unknown).
3. Damage × `armor_percent[armor] / 100`, table at `0x61a784`:
   armor 0→150%, 1→120%, 2→100%, 3→80%, 4→60%, 5→50%, 6→40%, 7→30%, 8→20%.
   Armor 9+ = immune (0 damage).
4. Minimum damage 1 (unless immune).

## Melee — `FUN_00429180`

1. Effective Combat of each side (`FUN_00512a20(1)` for units,
   `FUN_00520520(1)` for buildings); divided by 4 under a condition not yet
   identified.
2. Soft cap: above 30 counts half; above 40 half again.
3. `diff = attacker − defender`, clamped −20..+20.
4. Roll 1..100 vs **cumulative** thresholds at `0x61a6e0` (4 bytes per diff):
   roll ≤ t0 death blow, ≤ t1 critical, ≤ t2 good, ≤ t3 marginal, else miss.
   The manual prints the same numbers but does not say they are cumulative:
   at diff 0 the real odds are 2/3/20/25/50 %.
5. Unit-specific multipliers on base damage, keyed by unit code (4 ASCII
   bytes compared as a u32) and target flags. Example: Pikeman
   (`AHIX`/`AHJX`) ×3 vs targets with the cavalry flag (bit 17 of
   target+0x1a8). Some pairs force the roll to 10.
6. Then the damage function above.

## Missile — `FUN_0051a670` (units), `FUN_00522fa0` (buildings)

1. Attacker Combat; halved if the target is adjacent (distance < 2 tiles). This and step 2 only if
   the target is a unit.
2. Minus 1/6 of a target value (`FUN_005134c0(1)`, not identified yet).
3. Clamp 0..25, look up hit % at `0x620d18` (matches manual).
4. Units only: +10 % per elevation level above the target
   (`FUN_00488bd0`), −20 % for each of three flags at unit+0xa6
   (probably weather/visibility). Final 1..99 %.

## Towers and their garrison (T475)

From the program (1.04). Marked (seen): also read on the panel of a tower in a
match on 2026-12-27, Humans against the computer.

- **Who may go in** (`0x513170`): small and medium units on the ground. Not:
  builders without being heroes (`0x51a590`), animals (`0x51dfe0`), the Eye of
  Oros, and units with bit 21 of `+0x1a8` (not identified). Infantry may.
- **Four fit** (`0x523140`), the tower must be finished (`0x523100`). Ten more
  sent to a full one stayed outside (seen).
- **What each adds**, all together (seen for Squire, Pikeman and Hero):

  | Inside | Speed | Combat | Damage | Range |
  |---|---|---|---|---|
  | infantry (all who do not shoot) | 1 | 3 | | |
  | advanced infantry (`A` in STATUS of Army.cfg) | 2 | 6 | | |
  | missile (`M`) | | | 10 | 1 |
  | advanced missile, casters | | | 20 | 1 |
  | hero | 2 | 6 | 20 | 2 |

  Combat `0x520520`, Speed `0x520800`, the rest `0x523d50`. With a set of
  Dwarven Treasure a hero gives three times as much. On the side of a computer each
  infantry adds 1 Combat more; ours has that since T724, not the Treasure.
- **Tables of buildings** (T724). Seconds between two shots, `0x620ec8` by Speed 0 to 16
  (`0x5208b0`, timer `0x521b6d`), ms: 6000 3000 2400 1900 1600 1400 1200 1000 900 800 700 600
  500 450 400 350 300. The first shot leaves at once. Measured in play
  (`extracted/play/tower_shots.jsonl`): an empty tower, Speed 1, 46 shots, 3.000 s on average; Speed 2, 21 shots,
  2.400 s. They leave on a tick of 1 s, but the plan keeps the exact interval; ours has no such tick. Chance to hit, `0x620eec` by Combat 0 to 25
  (`0x522fa0`): that of the units one step on, 10 20 25 30 ... 78 at 13. The level of a computer adds
  -2 0 1 2 3 5 to Combat (`0x520520`), nothing to the damage.
- **Sight** (`0x5287c0`, `0x479b20`): who chooses a target by himself takes only what his side sees; a
  computer side is not asked.
- **Type of the damage** (`0x523d50`): of the unit inside with the highest own
  Combat, infantry and hero included; on a tie, of who came first. Not the
  first and not the most: with 2 Squires, a Pikeman and a Hero the text of the tower
  showed the crushing damage of the Hero (seen). All Human mages have Combat 10,
  so among them the first decides until one gains a level.
- **Look of the missile** (`0x5228e0`): of the shooter with the highest Combat.
- **Range** (`0x5226c0`): a square of Range cells around the *middle* cell of
  the tower. A unit instead strikes at Range + 1 cells from the *nearest* cell of
  its target. So a tower of 12 reaches as far from its wall as a Crossbow of 10. A
  target it has is kept to Range + 2 (`0x5287c0`).
  In play only bounds were seen: a Ballista (range 14) shot at a tower with range 14
  and 16 and was not shot at. No target was seen crossing the edge.
- **Inside** they get hits back twice as fast (`0x512360`).
- **Out**: Unload Troops (O) lets all out, a click on a picture that one (seen,
  `0x523230`). When the tower falls each loses 30 hits (`0x520b10`).

## Open

- Identify the ÷4 condition, the missile 1/6 term and the +0xa6 flags.
- Decode the per-unit bonus list into a table (code → multiplier → target).

## Attack rate, missiles and effects (T250)

Read on 2026-12-24 from the executable unless a line says otherwise. This
closes both points of "Open" and corrects the missile section above. Units are
named by their code in `Army.cfg`.

- **The three unknowns.** The ÷4 in melee is for a unit whose weapon has a
  range. The missile 1/6 term is the target's current Speed (`0x5134c0`). The
  flags at +0xa6 are 1 Fear, 2 Terror, 4 Awe, 8 Chaos; the first three cost a
  shooter 20 points each.
- **Attack rate** (`0x52bc70`, table `0x621348`): one blow = one animation, next
  one at once. Milliseconds by current Speed 0 to 30: 3000 2500 2300 2100 1900
  1700 1500 1400 1300 1200 | 1100 1000 950 900 850 800 750 700 650 600 | 550 500
  490 480 470 460 450 445 440 435 | 430. `Army.cfg` LATENCY `ff:tttt` adds
  (ff - 1) x tttt ms. **Measured in play** (hero, Speed 10, against a mine): 16
  blows in 17.6 s, 1.10 s each; damage 21, 10 and 1.
- **Missile height damage** (`0x5367e0`, table `0x6218cc`): height of the
  shooter less that of the target, -7 to +7: 20 30 40 50 60 70 80 **100** 120
  130 140 150 200 250 300 %. Buildings and fliers shoot from one level higher.
- **Flight** (`0x532620`, `0x5353f0`): a missile walks a path, one point every 50
  ms (25 ms with flag 2), with 1, 1.5, 3 or 3.75 points a cell. It leads a
  moving target, and `0x5341a0` hits the first enemy low on the path. Flags at
  +0x160: 0x40, 0x80, 0x100 arcs; 0x200 goes through and flies to full range;
  0x400 splash; 0x2000 lightning.
- **Lightning** (`0x535d70`, `0x533820`): flag 0x2000 (sprites EMM1, EMM2, EMM4) is no
  sprite in flight. The game draws 5 strands of 20 points straight from the shooter to
  the target, a few pixels of jitter, new every frame, white to blue.
- **Sizes on the screen** (pixels, without shadows): Dwarf titan (ATDX) 190 high, Dwarf Infantry (ADIX) 46, Citadel (BKD0) 218 wide
  and 190 high, ball of a dying titan (EMF0) 14 to 17.
- **Ball of a dying Dwarf titan** (EMTF, sprite EMF0, `0x534ddc` to `0x534e47`): where it lands it plays
  sprite EZ06 and sound STEZ06, the same EZ06 as the spell Ring of Fire (`0x570517`).
- **Splash** (`0x535ff0`): 100%, 75% in 8 cells, 56% in 12 more. Dragon breath
  (`0x5362e0`): 100% and 75% in 8 cells, 8 victims.
- **Resistant to missiles** (`0x51d8a0`): ADGX, ADSX, AUIX, AUCX, AADU, and AOIX
  with No Pain take 1/8 of missile damage of types 0 to 2, at least 1.
  Buildings take 1/8 of arrows and bolts (`0x523cf0`).
- **Range** (`0x5156d0`): cells to the nearest cell of the target, diagonal = 1;
  may strike at range + 1. Minimum for ASCA and ADNX: 6 cells from range 12, 8
  from range 15.
- **Melee multipliers** (`0x429180`): ADIX x3 elves; AWIX, AKIX x3 dwarves; AWCX x3
  orcs; AHIX, AHJX x3 cavalry; ABGX x3 large; AKCX x3 heroes; AAAR x2 evil; AADE
  x2 good; ASBA x4 and ADGX x2 buildings. With research: AHDX, AHEX x3 undead or
  x2 all; AULX, AUAX x3 humans or x2 all; AOIX x2 units with the mark M (below; not infantry, corrected in T666); AECX against dragons.
- **Awe, Fear, Terror, Chaos** (`0x527d60`, about once a second): aura of the
  source, at most 19 cells, chance (power - Resistance + 10) x 5%, at least 1%.
  Who resists is safe for 30 s. Poison and disease use the same formula on a hit
  (`0x511a70`).
- **Titans** (`0x517b30`) throw 10 blasts of 150 damage over 8 x 8 cells each.
- **Levels** at 5 10 20 40 80 160 320 points (`0x51d910`); gains by the base value,
  tables `0x61a120` Combat, `0x61a1c0` Speed, `0x61a260` hits.

Open: the hit frame inside an animation.

## Effects of units and the rules of the Orcs (T666)

Read on 2026-12-30 from the executable, the record of each unit (`.ARM`) and
the texts of the game. Values we use are in `content/mechanics/`.

- **Record of a unit**: 0x5a power of its effect, 0x5b kind (1 fear, 2 terror,
  3 awe, 4 chaos, 5 poison, 6 disease), 0x5c radius in cells. Orc side: Kobold
  poison 6, Goblin disease 7, Harpy poison 5, Giant fear 9 over 8, Titan terror
  10 over 5, Dragon terror 5 over 5. Others: Quasit poison 7, Daemon chaos 9
  over 9, Archon awe 10 over 8, the four Elementals fear 5 over 5.
- **Races** (table `0x51e3d0`, in the order H D U E W K B M O F A V): Dwarves +5
  against poison and disease, Wood Elves -5 there and +5 against fear and
  terror, High Elves no Resistance to poison but never afraid, Dark Elves no
  fear and awe twice as long, Minotaurs +5 against chaos but twice as long,
  Orcs all four three times as long. Undead and Orcs carry the mark "immune" to
  poison and disease. The blow (`0x511a70`) never reads that mark; the manual
  says it of the Undead. Ours reads it.
- **Poison** (`0x512f40`, `0x512360`): 1 hit each 0.5 s + 0.128 s a point of
  Resistance, down to an eighth of its hits, for 600 s. **Disease** (`0x512ff0`):
  a point of Combat and Speed each 5 s + 2 s a point, ten at most, no recovery,
  and the sick pass it on with power 5.
- **Stone** (`0x511a70`, case 5; missile EMM5): a unit killed by a Basilisk or the
  Orc Titan gives 100 stone to the killer. **Razing** (`0x520b10`): Barbarians 100
  gold, Minotaurs 100 metal, Orcs 100 stone, also for their own, not for walls.
- **Repair**: the function that fills the buttons of a building (`0x4cb594`)
  leaves it out for race 5, the Orcs.
- **Slavehorde** (`0x4c9d30`): up to 10 Thralls, as many as the army has room for,
  25 gold each, all or none, again after 3 s.
- **Gobshooter** (`0x533820`): one goblin in eight lives where it lands.
- **Berserk** (`0x51dce0`, kind 2): 180 s, a hit each second. Kind 0 is fire: 15 s, 2
  hits. Whether berserk kills was not found; ours leaves 1 hit.
- **Cowards!** doubles the damage against units with the mark M in `Army.cfg`:
  all with a missile, the Giant, and of the titans only those of the Undead,
  Barbarians, Minotaurs and Dark Elves.
- **Race of a unit** in these tables is the third letter of its STATUS in
  `Army.cfg`, not the race that trains it: Harpy, Giant Bat and Basilisk are X
  (monster), so no row is for them (`unit-race` in `fear-effect.json`).
- **Different in our sheets, not changed**: Siegecraft of the Dwarves costs 300
  stone in the program and 200 with us; Knightly Order, Paladin and Grand
  Paladin of the Humans have in gold what the program takes in metal.
