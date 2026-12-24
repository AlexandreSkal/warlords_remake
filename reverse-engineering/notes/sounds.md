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
- Generic combat sounds (`Attack*`, `Death*`, `Missile*`) are not linked to
  units by name; the link is probably in the unit binary data.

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
