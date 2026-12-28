# Sounds (WBC2)

Extracted by `scripts/build_sounds.py` into `extracted/sounds/` (outside
git) with the index `extracted/sounds.json` (T028, 2026-12-09).

- `English/GameSpeech.xcr`: 1205 unit voice files, `<code><Kind><n>.wav`.
  Kinds: Select, Order, Ready, Deathblow; `other` holds Spell (36),
  Conversion (27), CantBuild (19), Mana (12), Build (11), Ambient, Read.
  `System*.wav` are game voice lines, not units.
- `SoundFX.xcr`: 326 effects. Building selection sounds are named by code
  (exact, then level digit as `X`, then the first 4 chars).
- All files are RIFF WAV PCM; browsers play them as is.

## Coverage on the real data

- 132 of 144 merged units have voice files. The 12 without are not voiced
  in the game: animals (Camel `ACCA`, Penguin `ACPE`, Cow `ACCO`, Goose
  `ACGO`), Soul `ACSO`, Eye of Oros `AAEY`, and the six ships (`ASF?`,
  `ASW?`).
- Five voiced codes have no merged unit: the generic hero records `AAHX`,
  `AFHX`, `AMHX`, `AVHX`, and `AOUX`.
- 179 of 192 buildings have a sound. The 13 without: `BWBR`, walls (`BWE0..2`,
  `BWG0..2`, `BWN0..2`), Wall of Ice `BWIC`, Spider Eggs `BMEG`, White
  Tree `BPWT`.
- Effects named like buildings but unused: `BASH`,
  `BPCV`, `BWT0` (no building with that code).
- Generic combat sounds (`Attack*`, `Death*`, `Missile*`) are linked to units by numbers in the `.arm` record, see below.

## Sounds of a fight (T589, from the decompiled code)

- `.arm` record, u16 each: `0xd0` weapon (minus 1; below 1 it is 0), `0x108` what the unit is made of (0 flesh, 1 metal,
  2 bone, 3 stone, 4 spirit, 5 wood), `0x10a` number of its `Death<n>.wav`.
- `FUN_00503180` plays `Attack<weapon><material of the target>.wav` on the attack frame, hit or miss. Only weapons 0, 1
  and 2 differ by material; the others end in 0, and the Banshee (`AFGX`, weapon 14) in 1.
- Buildings are material 3, or 5 when their field `+0x14c` is `EDB1`; where the data sets that was not found.
- Only a fight within 25 cells of the centre of the view, and visible, is heard.
- `0x505550` plays `Missile<n>.wav` where a missile strikes (called at `0x5370b2`), by the SHOOT sprite of `Army.cfg`. On a building:
  arrows 18, stones 22, fire 24, magic 25, sheep 33, cow 34, goblin 35. On a unit: 0, 4, 6, 7, 15, 16, 36.
- The numbers of all 144 units are in `content/effects/attack-sounds.json`.

## When a line plays (T267, from the decompiled code)

- Select (`FUN_00501b10`) and order (`FUN_00501ee0`) draw 1 to 100. With four
  lines: 1 to 45, 46 to 80, 81 to 92, 93 to 100. With three: 1 to 50, 51 to 90, 91 to 100.
  With two: 1 to 55, 56 to 100.
- One counter for all voices (`+0x188`): select and order need 91 ticks since
  the last voice, deathblow (`FUN_00502790`) 31. A line that comes too early is dropped.
- The length of a tick was not measured.
- Dwarf Lord `ADGX`, by Whisper; three short lines were corrected by sense and
  wait for the owner's ear (select 1, select 3, order 3). Text in
  `content/voice/dwarves/dwarf-lord.json`.

## Music (T556, from the decompiled code)

- `Music/Battlecry2.ini`: four tracks `Ambient%d.mp3` for a match; `Intro.mp3` for the menu, a victory and a defeat.
- `FUN_005062f0(what)` plays: 0 Intro, 1 a random Ambient (`FUN_00453ff0(1, 4, 0)`: 1 to 4, all alike), 2 and 3 the end of a match.
- `FUN_005065d0` looks every 5,000 ms: when nothing plays, it draws an Ambient. So the same one may come twice in a row.
- The volume has steps of 32 (`AIL_set_sample_volume`). The music does not change with battles.
- MP3, 44.1 kHz stereo, 112 kbit/s. Measured, not heard: Intro 119 s, C, 117 a minute; Ambient1 222 s, G minor, 112, most
  of its energy below 150 Hz; Ambient2 244 s, C minor, 117; Ambient3 304 s, C and G minor, 99; Ambient4 328 s, D minor, 117.
- The dwarf hero speaks with `ADHX`: 14 lines, among them three spells and "not enough mana". He has no Ready line.
