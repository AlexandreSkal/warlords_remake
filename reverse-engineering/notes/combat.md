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

1. Attacker Combat; halved if the target is adjacent (distance < 2 tiles).
2. Minus 1/6 of a target value (`FUN_005134c0(1)`, not identified yet).
3. Clamp 0..25, look up hit % at `0x620d18` (matches manual).
4. Units only: +10 % per elevation level above the target
   (`FUN_00488bd0`), −20 % for each of three flags at unit+0xa6
   (probably weather/visibility). Final 1..99 %.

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
- **Splash** (`0x535ff0`): 100%, 75% in 8 cells, 56% in 12 more. Dragon breath
  (`0x5362e0`): 100% and 75% in 8 cells, 8 victims.
- **Resistant to missiles** (`0x51d8a0`): ADGX, ADSX, AUIX, AUCX, AADU, and AOIX
  with No Pain take 1/8 of missile damage of types 0 to 2, at least 1.
  Buildings take 1/8 of arrows and bolts (`0x523cf0`): missile codes EMA0 to
  EMA5 and EMM3 (`Army.cfg`), at least 1. Read again on 2026-12-24: the Ballista is
  EMA4, so 30 x 60% (Tower, armor 4) / 8 = 2 a hit; the Catapult is EMC1 and does
  60 x 50% = 30. The Scorpion (EMA6) is not in the list: full damage.
- **Range** (`0x5156d0`): cells to the nearest cell of the target, diagonal = 1;
  may strike at range + 1. Minimum for ASCA and ADNX: 6 cells from range 12, 8
  from range 15.
- **Melee multipliers** (`0x429180`): ADIX x3 elves; AWIX, AKIX x3 dwarves; AWCX x3
  orcs; AHIX, AHJX x3 cavalry; ABGX x3 large; AKCX x3 heroes; AAAR x2 evil; AADE
  x2 good; ASBA x4 and ADGX x2 buildings. With research: AHDX, AHEX x3 undead or
  x2 all; AULX, AUAX x3 humans or x2 all; AOIX x2 infantry; AECX against dragons.
- **Awe, Fear, Terror, Chaos** (`0x527d60`, about once a second): aura of the
  source, at most 19 cells, chance (power - Resistance + 10) x 5%, at least 1%.
  Who resists is safe for 30 s. Poison and disease use the same formula on a hit
  (`0x511a70`).
- **Titans** (`0x517b30`) throw 10 blasts of 150 damage over 8 x 8 cells each.
- **Levels** at 5 10 20 40 80 160 320 points (`0x51d910`); gains by the base value,
  tables `0x61a120` Combat, `0x61a1c0` Speed, `0x61a260` hits.

Open: the hit frame inside an animation.
