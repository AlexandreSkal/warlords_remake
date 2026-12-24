# Unit voices

Pilot: Dwarf Lord (T267). Rules for groups and weights: `content/knowledge/audio.md`.

1. Write `content/voice/<race>/<unit>.json`: the voice in words, and for each
   line its text, tone, weight and the WBC2 file it is measured against.
2. **Fix the voice first.** `design_anchors.py` designs voices from words; keep the
   chosen clip (the anchor) in `~/Projects/warlords-media/voice/<unit>/anchors/`.
   Designing each line apart (`generate_takes.py`, `pick_takes.py`) gives a new
   voice every time: the owner refused it on 2026-12-24.
3. Say two or three lines with it: `speak_lines.py`, then `pick_lines.py`. The owner
   approves the voice before the other lines are made. WBC2's Dwarf Lord, to compare:
   middle of the spectrum 530 to 660 Hz in every line, 8 to 15 dB harmonics to noise.
4. Add each line to the Hub, stage `voice`, one slot per line, with the WBC2 file
   as `wbc2-original.wav` in the same version. The owner listens and approves.

Never give a recording of a person to the model without that person's consent.
The voice comes from the words only.

## Tools

Python 3.12 environment in `~/.local/opt/warlords/voice/.venv` (`uv`):
`torch`, `torchaudio`, `qwen-tts`, `faster-whisper`, `librosa`, `pyloudnorm`, `praat-parselmouth`.
Models come from Hugging Face on the first run: `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`
and, for the voice match, `-Base` (both Apache-2.0).

**Processor only.** On the RX 9060 XT (ROCm 7.2) the model hung the card
on 2026-12-24, and the reset reaches Unreal and the desktop.
