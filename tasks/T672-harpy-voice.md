---
id: T672
title: Harpy, do everything: the voice
status: review
implementer: claude
reviewer: claude
branch: claude/T672-harpy-voice
depends_on: [T566, T568]
area: [art]
scope: [content/art/dwarves/aaha/**, tasks/T672-harpy-voice.md, PROGRESS.md]
validation: [manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Listen to the voice of the Harpy in the Hub (8 lines), above all the laugh of select-1.
---

## Goal

Owner, in the Hub (2026-12-30): "Do everything" for the Harpy, `dwarves/aaha`. Only the voice was open.

## Acceptance checks

- [x] All 8 lines of WBC2 in `voice/lines`, with the same words, lengths and loudness that fit
- [x] Reviewed by `art-reviewer`, not by the maker
- [x] The same sounds are in the Unreal game
- [ ] A person listened to them

## Implementer report

`voice/lines` v001 existed since 2026-12-27 and waited for approval, so nothing was made again. Measured: 8 lines beside
their originals, 0.02 to 0.23 s shorter, all at -18 LUFS (originals -19.8 to -28.6), peaks up to 0.83,
checksums as in `art.json`. The 8 assets in `Voices/aaha` of the primary checkout carry the checksums of v001, so no import and no build was needed.

## Review

`art-reviewer`: pass. It also ran speech recognition: the same words in each new line as in its original. Remarks, none blocking:

- `select-1`: a join of about 20 ms at 1.32 s in the laugh, about 20 dB below it. Likely cause: the laugh starts near 840 Hz and
  `reshape_original.py` follows pitch only up to 700 Hz. If it is heard, raise that limit for very high voices and make it again.
- `order-1`: raised by 10.6 dB, so its hiss is louder too.
- The text of `AAHASelect3.wav` in `content/voice/wbc2-lines.json` is doubtful ("Come, here's our pretty one!"); a person must hear it.

Nobody heard the voice: only measures and speech recognition.
