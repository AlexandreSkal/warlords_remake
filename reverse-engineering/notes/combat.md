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
