"""Say the lines of a unit with ONE fixed voice (T267, second round).

    python speak_lines.py <voice.json> <anchor.wav> "<anchor text>" <out folder> [--takes 4] [--only id,id]

The anchor is a clip made by our own voice design, never a recording of a
person. Every line copies its timbre, so the voice does not change between lines.
"""
import argparse
import json
import time
from pathlib import Path

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


def main():
    args = argparse.ArgumentParser()
    args.add_argument('voice', type=Path)
    args.add_argument('anchor')
    args.add_argument('text')
    args.add_argument('out', type=Path)
    args.add_argument('--takes', type=int, default=4)
    args.add_argument('--only')
    args = args.parse_args()
    lines = [line for line in json.loads(args.voice.read_text())['lines']
             if not args.only or line['id'] in args.only.split(',')]
    args.out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(12)  # processor only, see README.md
    model = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
    prompt = model.create_voice_clone_prompt(ref_audio=args.anchor, ref_text=args.text)
    jobs = [(line, take) for take in range(1, args.takes + 1) for line in lines]
    start = time.time()
    torch.manual_seed(7)
    waves, rate = model.generate_voice_clone(
        text=[line['text'] for line, _ in jobs], language=['English'] * len(jobs),
        voice_clone_prompt=prompt * len(jobs), max_new_tokens=60)
    for (line, take), wave in zip(jobs, waves):
        sf.write(args.out / f"{line['id']}_t{take:02d}.wav", wave, rate)
    print('done', round(time.time() - start), 's', flush=True)


if __name__ == '__main__':
    main()
