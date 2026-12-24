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

Voices made only from text sounded too human and flat to the owner. To keep
the acting of a line (third round):

- `reshape_original.py`: the WBC2 recording with a bigger body, lower or rougher.
- `convert_performance.py`: the acting of a recording in our own voice.

Both start from a WBC2 recording, so the result is for development only. Before a
release someone who agreed to it acts the lines (even the owner on a
microphone) and `convert_performance.py` gives them the dwarf voice. Never copy
the voice of a real person, such as a film actor, without consent.

## Tools

Python 3.12 environment in `~/.local/opt/warlords/voice/.venv` (`uv`):
`torch`, `torchaudio`, `qwen-tts`, `faster-whisper`, `librosa`, `pyloudnorm`, `praat-parselmouth`.
Models come from Hugging Face on the first run: `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`
and, for the voice match, `-Base` (both Apache-2.0).

Conversion: `~/.local/opt/warlords/voice-convert/.venv`, Python 3.11, `chatterbox-tts` (MIT), `setuptools<81`.

**Processor only.** On the RX 9060 XT (ROCm 7.2) the model hung the card
on 2026-12-24, and the reset reaches Unreal and the desktop.
