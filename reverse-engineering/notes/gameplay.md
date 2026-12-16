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
