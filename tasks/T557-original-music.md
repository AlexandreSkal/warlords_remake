---
id: T557
title: The music of the game is that of WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T557-original-music
depends_on: [T556]
area: [gameplay, hub]
scope: [content/mechanics/match-music.json, unreal/**, hub/**, art/pipeline/music/**, content/music/**, AGENTS.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Play a match and say whether the music and its loudness are right. F10 has music on or off (F3) and the next piece (F2).
---

## Goal

The owner (2026-12-27) refused the five pieces composed in T556 ("ficaram muito ruins"): use only the originals of WBC2
in the game.

## Requirements

1. The game plays only the five recordings of WBC2, at the same moments as before.
2. F10 has music on and off instead of whose music, by button and by F3; the next piece stays on F2.
3. Our pieces, the composer and the comparison page of the Hub are gone.

## Acceptance checks

- [x] Tests of the turns, the moments and the choice, by button and by key.
- [x] All `Warlords.Game` and Hub tests pass.
- [x] A recorded match has the originals in its sound, the hero above them.

## Report (2026-12-27, claude)

- `import_music.py` takes the MP3s of `game-files/wbc2/Music` as they are, 1.5 dB quieter all alike, as the peaks of two
  would be cut. They are no longer made equally loud: Ambient 3 is about 4 dB louder than Ambient 1, as in WBC2.
- The choice is kept under a new name, `MusicOn`, so that the old one is not read as "off".
- Removed: `/game/music`, `content/music/`, `art/pipeline/music/`. They can be read at commit `4edb94ec`.
- Tests: 185 `Warlords.Game`, 344 Hub unit, 226 Hub e2e. `check_voices.sh --music`: all four pieces that played were found.
- No independent critic.
