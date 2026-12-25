#!/usr/bin/env python3
"""Writes down what every WBC2 line says, for the Hub (T286).

    ~/.local/opt/warlords/voice/.venv/bin/python art/pipeline/voice/transcribe_originals.py \
        reverse-engineering/extracted/sounds.json content/voice/wbc2-lines.json [--model NAME]

Runs on the processor, a few seconds a line. Lines already in the file are kept, so corrections by
hand stay; delete a line from it to hear that one again.
"""
import argparse
import json
import re
from pathlib import Path

import librosa
from faster_whisper import WhisperModel

# The kind of speech, which keeps "lad" and "aye" from becoming everyday words.
HINT = "Short lines shouted by warriors, dwarves, elves, orcs and wizards in a fantasy game. Aye, my lord! For glory!"

# What Whisper makes up for a roar or a machine: phrases of videos, or the hint itself.
MADE_UP = re.compile(r'(thanks|thank you) for watching|to be continued|subtitle|another video|^aye, my lord!$|for glory', re.I)


def clean(text):
    """The text to show, or nothing for a sound without words."""
    if MADE_UP.search(text):
        return ''
    text = re.sub(r'(.)\1{4,}', r'\1\1\1\1', text)  # a long roar
    return text.capitalize() if text.isupper() else text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sounds', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--model', default='large-v3')
    parser.add_argument('--only', default='', help='only these units, such as ADGX,ADIX')
    parser.add_argument('--threads', type=int, default=8)
    args = parser.parse_args()
    only = tuple(args.only.upper().split(','))
    units = json.loads(args.sounds.read_text())['units']
    speech = args.sounds.parent / 'sounds/speech'
    known = json.loads(args.out.read_text()) if args.out.exists() else {}
    files = sorted({name for kinds in units.values() for names in kinds.values() for name in names})
    files = [name for name in files if name not in known and name.startswith(only) and (speech / name).exists()]
    model = WhisperModel(args.model, device='cpu', compute_type='int8', cpu_threads=args.threads)

    for name in files:
        wave, _ = librosa.load(speech / name, sr=16000)
        # Lines last a few seconds: a window of 10 instead of 30 takes a third of the time.
        parts = list(model.transcribe(wave, language='en', beam_size=5, initial_prompt=HINT, chunk_length=10,
                                      condition_on_previous_text=False, temperature=0)[0])
        known[name] = clean(' '.join(part.text.strip() for part in parts))
        print(f'{min((part.avg_logprob for part in parts), default=-9):.2f}\t{name}\t{known[name]}', flush=True)
        # Saved line by line, so it can stop and go on later.
        args.out.write_text(json.dumps(dict(sorted(known.items())), indent=1, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
