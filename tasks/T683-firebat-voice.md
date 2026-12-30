---
id: T683
title: Firebat, do everything: the voice
status: review
implementer: claude
reviewer: claude
branch: claude/T683-firebat-voice
depends_on: [T546, T560]
area: [art]
scope: [content/art/dwarves/aafb/**, tasks/T683-firebat-voice.md, PROGRESS.md]
validation: [manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Listen to the voice of the Firebat in the Hub (3 cries without words).
---

## Goal

Owner, in the Hub (2026-12-30): "Do everything" for the Firebat, `dwarves/aafb`. Only the voice was open.

## Acceptance checks

- [x] All 3 lines of WBC2 in `voice/lines`, with lengths and loudness that fit
- [x] Reviewed by `art-reviewer`, not by the maker
- [x] The same sounds are in the Unreal game
- [ ] A person listened to them

## Implementer report

`voice/lines` v001 existed since 2026-12-27 and waited for approval, so nothing was made again. Measured: `select-1` 1.00 s,
`order-1` 0.39 s, `ready` 1.61 s, each as long as its original; all at -18 LUFS (originals -24.5 to -25.3), peaks up to 0.79,
checksums as in `art.json`. WBC2 has no other line for AAFB, and these are cries without words. The 3 assets in
`Voices/aafb` of the primary checkout carry the checksums of v001, so no import and no build was needed.

## Review

`art-reviewer`: pass. Remarks, none blocking:

- `ready`: the last 0.1 s fades less deeply than the original (-49 dB against -73 dB), far below the cry.
- All lines are about 7 dB louder than in WBC2, the common level of every unit voice.

Nobody heard the voice: only measures and spectrograms.
