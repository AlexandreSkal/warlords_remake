# Unit voices

## The voice every unit gets (step "Voice" of the flow)

Owner, 2026-12-24: every unit with lines in WBC2 gets them with the timbre of
"Voice D, almost identical", picked on the Dwarf Lord. It is made beside the other
stages, at any time.

- In the Hub: **Make the voice**, on the Flow page or on the art page. No Claude chat,
  a few seconds, no limit. Then listen (each line beside the original, or
  **Play all**) and approve once for the whole unit.
- By command: `node hub/server/voice-cli.js <race> <unit>`, or `--all` for every
  unit with art that waits for one.
- Recipe: `content/voice/recipe.json`. Change its values **and its id** to change the
  voice of everybody: units made with another id go back to "Make the voice".
- Code: `hub/server/voice.js` finds the lines and stores them in the slot `voice/lines`;
  `reshape_original.py` changes the sound. All 1,147 lines of 137 characters pass in
  seconds (2026-12-24).

One unit different ("Request new version" with a note): write a job with its own
recipe (see the top of `reshape_original.py`; `grit` .35, `throat` .88 and `pitch` .86 is
the rougher one the owner heard as Voice E), then add every line and its
`<line>-original.wav` to one new version of `voice/lines`, without `recipe` in `--tool`.

**Development only.** The sound is still the WBC2 recording. Before a release
someone who agreed to it acts the lines, even the owner on a microphone, and
`convert_performance.py` gives them a voice of ours. Never copy the voice of a
real person, such as a film actor, without consent.

## What the lines say

The mark beside "WBC2 original" in the Hub shows the text (T286). The texts are in
`content/voice/wbc2-lines.json`, by WBC2 file name, heard by Whisper with
`transcribe_originals.py`, so a word may be wrong: correct it in the file. An
empty text is a sound without words, such as a roar, and has no mark. Running the
tool again only hears lines that are not in it.

## Tried and refused

- Voices from a written description (`generate_takes.py`, `pick_takes.py`): another voice
  in every line.
- One fixed designed voice (`design_anchors.py`, `speak_lines.py`, `pick_lines.py`): too human
  and flat. The three voices are in `~/Projects/warlords-media/voice/dwarf-lord/anchors/`.
- The acting of the original in our own voice (`convert_performance.py`): good
  rhythm, words a little blurred. The way to a voice of ours later.

## Tools

Python 3.12 environment in `~/.local/opt/warlords/voice/.venv` (`uv`). The step needs
only `librosa`, `soundfile`, `scipy`, `pyloudnorm` and `praat-parselmouth`; the tries above also
`torch`, `torchaudio`, `qwen-tts` and `faster-whisper`. Another path: `HUB_VOICE_PYTHON`.
Conversion: `~/.local/opt/warlords/voice-convert/.venv`, Python 3.11,
`chatterbox-tts` (MIT), `setuptools<81`.

**Processor only** for the models. On the RX 9060 XT (ROCm 7.2) one hung the card
on 2026-12-24, and the reset reaches Unreal and the desktop.

## Into the game

The Hub does not touch Unreal. After voices are made or approved, run
`unreal/scripts/ue/import_voices.py` (see `unreal/NOTES.md`, "Unit voices").
