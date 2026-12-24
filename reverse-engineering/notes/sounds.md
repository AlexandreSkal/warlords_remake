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
- 178 of 191 buildings have a sound. The 13 without: `BWBR`, walls (`BWE0..2`,
  `BWG0..2`, `BWN0..2`), Wall of Ice `BWIC`, Spider Eggs `BMEG`, White
  Tree `BPWT`.
- Effects named like buildings but unused: `BASH`, `BMBP`, `BMCP`,
  `BPCV`, `BWT0`, `BZPY` (no building with that code).
- Generic combat sounds (`Attack*`, `Death*`, `Missile*`) are not linked to
  units by name; the link is probably in the unit binary data.
