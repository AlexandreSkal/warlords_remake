# Unit voices

Pilot: Dwarf Lord (T267). Rules for groups and weights: `content/knowledge/audio.md`.

1. Write `content/voice/<race>/<unit>.json`: the voice in words, and for each
   line its text, tone, weight and the WBC2 file it is measured against.
2. Make takes: `generate_takes.py <voice.json> <takes folder> --takes 8`.
3. Choose and master: `pick_takes.py <voice.json> <takes> reverse-engineering/extracted/sounds/speech <out>`.
   A take must say the right words; then the same voice across lines, and length
   and melody near WBC2. `report.json` has the three best of each line.
4. Add each line to the Hub, stage `voice`, one slot per line, with the WBC2 file
   as `wbc2-original.wav` in the same version. The owner listens and approves.

Never give a recording of a person to the model without that person's consent.
The voice comes from the words only.

## Tools

Python 3.12 environment in `~/.local/opt/warlords/voice/.venv` (`uv`):
`torch`, `torchaudio`, `qwen-tts`, `faster-whisper`, `librosa`, `pyloudnorm`.
Models come from Hugging Face on the first run: `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`
and, for the voice match, `-Base` (both Apache-2.0).

**Processor only.** On the RX 9060 XT (ROCm 7.2) the model hung the card
on 2026-12-24, and the reset reaches Unreal and the desktop.
