# Gameplay observed in WBC2

Played with `scripts/play_wbc2.py` on 2026-12-15 (Human skirmish, two matches).
Each section separates what was **observed**, what the **manual or data** says
and what is **inference**.

## Mines

- Data (`Help.cfg`): level 1, 2 and 3 mines pay 0.5, 1 and 2 per second.
  Hits 400, 500, 600. Names: Gold Mine, Ore Mine, Quarry, Crystal Mine.
- Observed: the gold and ore mines inspected were level 3 with a stock of 15000.
  Stocks of levels 1 and 2 were not observed. Right-click on a neutral mine
  attacks it; converting is a separate order.
- Manual: mines cannot be built, only converted. Razing one gives a one-time
  boost. Stock cap: 500, plus 500 per Keep level. (Observed: income stopped at
  a cap of 1000.)

## Stock, depletion and razing (from the executable)

Read on 2026-12-16 from `Battlecry II.exe` (static analysis, not observed in
play). Addresses are virtual.

- Stock and rate by level (`0x414800`): 3000, 8000, 15000 and 1, 2, 4.
- Income (`0x5201a0`, called every 4 s by `0x43b320`): rate x 2, plus 1 per
  worker. That is 0.5, 1 and 2 per second, and 0.25 per worker, which confirms
  the measurement below. The stock falls by the same amount. Nothing is taken
  from the stock while the owner is at the cap for that resource.
- **Run dry**: at 0 the rate drops to 1 for every level and the workers stop
  counting. The mine keeps paying 0.5 per second for ever. Panel: "Run Dry!".
- **Razed** (`0x520b10`): whoever destroys it gets 75 x rate (75, 150 or 300, at
  most what is left) of its resource. An owner who destroys their own mine
  gets the same. The stock loses twice that amount.
  - With stock left: it turns neutral and rebuilds for 240 s of game time. It
    neither pays nor can be converted meanwhile (`0x523080`). Panel:
    "Rebuilding" and the seconds left. Then anyone can convert it.
  - With none left, which includes every mine that ran dry: gone for good.
- Cap (`0x5201a0`): 1000 without a Keep or with level 1, then 1500, 2000, 2500
  and 3000.
- A guide to the first Battlecry agrees on the rebuild: neutral again in 3-5
  minutes (https://strategygamers.com/walkthrough/warlords-battlecry).

## Builders inside a mine

- Observed: right-click with a Peasant on an own mine; it disappears inside and
  the panel counts it. Nine were sent, eight entered, the ninth stayed outside.
- Measured on a level 3 mine, from its stock:
  1 worker: 63 in 30.06 s (2.1/s). 8 workers: 480 in 120.07 s (4.0/s).
- Inference: eight workers average **0.25 per second** each above baseline. The single-worker measurement does not confirm a constant bonus. The manual says 1 per 5 seconds,
  which would give 3.6/s with eight and does not match.
- Manual: a unit inside cannot be selected again, and dies if the mine is
  converted or destroyed.

## Conversion

- Manual: Heroes, Generals, the Phoenix and the Keep convert. The Keep covers a
  wide area, is slow and can do nothing else meanwhile.
- Data (`Conversion.txt`): seconds by Conversion skill: 1=80, 5=48, 10=33,
  20=22, 30=12. A level 1 Human hero has skill 10.
- Observed: flag button or Ctrl+C, progress shown as a percentage. One order
  took every mine in range (gold, stone and crystal together). An ore mine the
  hero had attacked before was not taken; the cause is unknown.

## Skirmish start

- Observed: one hero, some towers, no Palace, 300 of each resource, army limit
  11, and mines of the four kinds around the start.
- Hero level 1: 300 hits, combat 10, speed 10, damage 20+1, view 10.
- Palace 100 gold + 100 stone, about 60 s. Peasant 20 gold, 25 s.
- Keys: Esc stop, M move, A attack, P patrol, G guard, Ctrl+C convert,
  S spellbook, B build, K buy units and skills, X rally point, E repair.

## Day, night and weather (from the executable)

Read on 2026-12-18 from `Battlecry II.exe` (static analysis of the Ghidra
decompilation in `extracted/decompiled`, not observed in play). Addresses are
virtual; offsets are fields of the world object at `DAT_009b4d2c`.

- **No running cycle.** The world keeps an hour clock: hour `+0x2b5f7`
  (0..23), two boundary hours `+0x2b5f8`/`+0x2b5f9`, an enable flag
  `+0x2b5f6` and an hour length `+0x2b5fa` (x18 frames). `0x493950`, called
  every frame by `0x488f90`, advances the hour only while `+0x2b5f6` is set,
  and starts a fade to day (`0x491cf0`) or night (`0x491c60`) when the hour
  reaches a boundary. A byte search of the code for `0x2b5f6` finds only
  writes of 0 (init `0x490ee0`, end of a fade `0x4933d0`) and the save-game
  loader (`0x495f20`, chunk `SOLC`, record of 0x2c bytes written by `0x495dd0`).
  Nothing in the shipped game turns the clock on; the campaign `.SCN` files
  have no `SOLC` chunk. Inference: WBC2 has no automatic day/night cycle.
- **Start and changes.** Init sets hour 1 with boundaries 2/0, which reads as
  day (`0x491d80` true). Day and night change only through spells and events:
  Sunshine ("Stops rain and makes it daytime"), Darkstorm ("Changes it to
  night and starts it raining"), Change Weather (dialog: Daytime & Fine,
  Daytime & Raining, Nighttime & Fine, Nighttime & Raining, strings at
  `0x6225a0`, set up by `0x562a40`), the hero ability Light/Darkness ("Changes
  day to night and night to day"), and scenario actions (`0x4967d0`, 14 time
  and weather choices; `0x4a0c20`; `0x508df0` cases 0x11/0x12). A fade lasts
  4 steps (`0x4933d0`).
- **Combat** (`0x512a20`, effective Combat): with a world present, by day
  (`0x491d80`) units with race flag 8 get +1 (High Elf). By night
  (`0x491dd0`) flags 0x100 or 4 get +2 (Orc, Undead), 0x20 +1 (Dark Elf),
  0x41 -1 (Human, Barbarian), and unit `AUXX` another +5. Without rain
  (`0x493e20` = byte `+0x2b5c0`) flags 0x80010 get +1 (Fey, Wood Elf); in rain
  flag 2 gets -1 (Dwarves) and flags 0x800004 +1 (Undead, Daemon). The result
  is never below 1. Same numbers as the manual's Weather_Effects table. The
  flag-to-race reading is inferred from that table.
- Warlords uses a cycle anyway (owner, T105): 8 minutes of day and 4 of
  night, editable in `content/mechanics/weather-modifier.json`.

## Production queue and Continuous Production (T113)

- **Queue length.** The manual (`extracted/manual.txt`, "Producing a Unit",
  page 23) says to click a unit several times, or a mix of units, to queue
  them; the queue "only graphically displays the first six units being
  produced, and a counter at the end for extra units". The panel code agrees:
  `0x4cfbc0` draws the slots and, when the queue holds more than six, prints
  the count minus six. No cap of five was found; the limit, if any, was not
  located in the time box.
- **Continuous Production is one checkbox per building, not per unit.**
  Game.txt `[0623]` "Continuous Production", `[0624]`/`[0625]` "When a unit
  has finished building it is added back onto the rear of the current
  queue". `0x4cfbc0` draws a 12 x 12 box with that label (string 0x26f)
  beside the queue and fills it when the building's byte `+0x17c` is set;
  the panel handler `0x4cda90` (button 0x36) flips that byte. So with White,
  Red and Black queued and the box ticked, WBC2 produces W, R, B, W, R, B:
  each finished unit goes back to the end. The manual phrases it as "select
  any one available unit and click the Continuous Production button ... to
  have that unit produced continuously", and Tips says "using the continuous
  production button for one unit".
- **Payment.** "The unit cost is deducted from your resources at the instant
  that a unit starts production" (manual, page 23).
- **Removing.** Hot_Keys.txt: "Remove items from a building queue:
  Right-Click on item picture"; the tooltip (Game.txt `[0021]`/`[0022]`) says
  "Click to remove this item from queue". The manual: "To remove a unit from
  the queue, click on it in the queue. To stop production, click Stop".
  Keypad 1-9 selects the matching item in a production dialog.
- **Warlords (owner, T113).** The owner asked for a repeat mark per unit type
  rather than WBC2's single box: Ctrl + the recruit key or Ctrl + click marks
  a type; marked types are trained in the order marked, cycling, after the
  units queued by hand. Same result as WBC2 for W, R, B. Warlords keeps its
  own payment rule: a queued unit is paid when queued (price back when it is
  removed); a repeating one is paid as it starts. Right-click on a queued slot
  or Backspace removes a unit. The queue is capped at 99 units, a technical
  limit only.

## Economy and match rules (from the executable, T250)

Read on 2026-12-24 from `Battlecry II.exe` (static analysis, not observed in
play). The rules in plain words are in `content/mechanics-map/economy.json` and
`match.json`; this is where they were found.

- **Standard victory**: trigger built in `0x4182e0`, checked in `0x50bb90` (by
  `0x50ba60`, not on every tick). "Significant" is vtable +0x54: `0x511090` for
  units, `0x51faf0` for buildings, which reads the column "STOP-DEFEAT?" of
  `System.xcr/Building.cfg` by the owner's race. The construction state is not
  tested, so a building under construction seems to count. Defeat: `0x5294e0`;
  end of match: `0x4a2510`.
- **Damage and conversion**: `0x519200` applies damage to a unit. If the damage
  is above 0 and the unit is converting (+0x154, `0x51a540`) its order ends.
  `0x520937` does the same for a Keep.
- **Conversion**: order `0x513a90`, search `0x53b850`, time and radius
  `0x51a250`, `0x51d070`, end `0x5178b0` (which searches again), new owner
  `0x49bff0`. The time table `0x619a40` starts at skill 6; the 48-80 s of
  `Conversion.txt` for skills 1 to 5 are not used.
- **Worker points** `0x51a5f0`: 2 for the Dwarven Smith and the Dark Dwarf
  Engineer, 1 for other builders, 0 for Wisps, Treants, Eagles and heroes.
- **Starting resources** `0x43b240`: 20, 100, 300, 600, 1000.
- **Income research** `0x5272f0`, table `0x620fe8`: 1, 2, 4, 6 per mine per 4 s.
- **Army limit** `0x528f80`, Keep table `0x620ff8`, Command `0x51d190`, room for
  a unit `0x5299d0`. Command 10 and three towers give 5 + 6 = 11, as observed.
- **Trade** `0x4ca150`: 50%, or 66% with the Trading ability.
- **Merchant price** table `0x619f78`: 150% at skill 0, then as in
  `content/mechanics/merchant.json`.
- **Computer sides** by level (Squire to Emperor): Merchant skill `0x60e530` =
  0, 10, 20, 20, 25, -1 (the price function reads -1 as skill 0, so 150% for an
  Emperor, probably a mistake); research time `0x5237c0` = 100, 100, 100, 90,
  80, 70%; Combat of buildings `0x520520` = -2, 0, 1, 2, 3, 5; enemy choice
  `0x4f1c00`. No income bonus was found. `0x5237c0` skips the "can pay" test for
  them and `0x43b910` stops at 0, so they may start work they cannot fully pay;
  whether the planner prevents it was not checked.
- Not found: what the +10 army limit of mode `DAT_006d32fe == 3` is for
  (probably the tutorial), and how often per second victory is checked.

## Terrain and slopes (from the executable, T250)

- A `.ter` cell is 4 bytes: height 0-7 (`0x488bd0`), ground type (`0x4889b0`),
  blocked mark (0 = blocked, `0x488ac0`), one more byte not read here. Types
  inferred from the tile sets: 0 grass, 1 dirt, 2 sand, 3 water, 4 cliff,
  6 marsh, 7 oasis, 8 snow.
- Path cost is 1 a step on any ground (`0x42b9e0`); no ground type slows a unit.
- Slope (`0x52c340`): a step up is Speed -8, or -2 for units with race flag 2
  (Dwarves, Dark Dwarves); a step down +8; clamped 0..30. Fliers are exempt.
  Time per step by Speed at `0x6211b8`: 0 = 1200, 4 = 600, 10 = 430, 20 = 290,
  30 = 235 (ms per cell is inferred).
- Building sites (`0x430800`): footprint plus margin at one height, no water,
  marsh, oasis, blocked cell, unit, building or feature.
- Random maps (`0x574760`): per side four level 3 mines (`0x414de0`) and up to
  three race towers (`0x414530`); 0-4 temples (`0x414ba0`); quest buildings
  (`0x414cd0`); animals; treasure 1d2-1, 1d3-1, 1d5-1 or 1d7-1 by map size, 75%
  carts of 101-400, 25% chests of 1-2 items.
- Dice are `0x453ff0(count, sides, bonus)`.

## Sight and fog (from the executable, T250)

- `0x4060c0` turns View (units `.arm` 0x26, buildings `.bui` 0x2c) into cells:
  0-1 = 4, 2-4 = 7, 5-8 = 10, 9-12 = 13, 13-15 = 16, 16-18 = 19. Always a full
  circle: the arc is overwritten, so the manual's "facing direction" is wrong.
- Allies share sight (`0x539cd0`, `0x539e30`). `0x431700` adds the sight upgrades
  to the View number.
- Line of Sight option (`0x47fb50`, `0x47fe80`, `0x47fef0`): eye at ground +2, +6
  more for fliers and buildings, 7 at most. Without it, height never blocks.
- Not found: anything that detects invisible units.

## Weather that changes by itself (from the executable, T250)

`0x4964d0` rolls every 100 s without a change. Random Weather off: fine day
stays; other weather calms 39% and worsens 14% of the time. On: 32% and 18%, and
a fine day can become night or rain. A spell's weather has no fixed length.
Undead do not regenerate by day (`0x512360`, checked again after 5 s).

## Quests and temples (from the executable and Quest.xcr, T250)

- `Bmsh.dat` (Shrine, 60 quests) and `Bzma.dat` (Mausoleum, 46): count at +6,
  enabled bytes at +8, records of 102 bytes from 0xd0. Each starts with the time
  limit and the closing time in seconds, then portrait, goal type (word +10),
  count (+12), target code (+14), rewards, and nine chances in percent (+0x54)
  chosen by the side's race.
- `0x524150` picks a quest; `0x437940` drops the ones the match cannot fulfil.
  `0x524ad0` gives the limit plus 20 s, then closes the building for the second
  time (240 s if no quest is loaded).
- A razed temple (`0x520b10`) goes neutral and returns with full hits after
  120 s (`0x5222bb`).

## Movement, attitudes and target choice (T250)

Read on 2026-12-24 from the executable; the measurement is from play.

- **Speed** (`0x52c340`, table `0x6211b8`): milliseconds for one cell by current
  Speed 0 to 30: 1200 900 800 700 600 550 525 500 475 450 | 430 410 390 370 350
  340 330 320 310 300 | 290 280 275 270 265 260 255 250 245 240 | 235. Diagonal
  steps take the same time. A cell is 32 x 24 pixels on screen.
  **Measured**: a hero of Speed 10 walked 438 pixels in 5.88 s, 0.430 s a cell.
- **Clock**: the main timer asks for 25 ms ticks (`0x452690`). Attitudes run
  every 10th tick (`0x424c80`), auras every 40th.
- **Attitudes** (`0x4fb8b0` to `0x4fc6d0`, read by `0x4fca90`): lists of up to 10
  rules with a priority. Near = 12 cells or the unit's own range. Post = the
  place at +0x24c. Defensive leaves its post by at most 20 cells; a Guardian
  joins its ward at 5 cells and drops a fight at 20.
- **Target score** (`0x5287c0`, `0x528e30`): 50 + max(0, 11 - distance), +30 if the
  enemy is attacking the unit's side, -40 if it cannot be hurt. Neutral
  buildings 21, walls never. Highest wins, first found on a tie.
- **Blocking** (`0x42d880`, `0x42ddf0`): units block cells. A blocked unit waits
  five tries, then searches a new way. No push was found.
- **Selection** (`0x5115b0`): 32 places.

Open: the default attitude of each kind of unit.
