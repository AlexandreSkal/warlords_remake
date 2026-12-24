"""Make takes of a unit's lines with a designed voice (T267).

    python generate_takes.py content/voice/dwarves/dwarf-lord.json <out folder> [--takes 6] [--only id,id]

The voice comes only from the written description in the voice file; no
recording of a person is given to the model.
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
    args.add_argument('out', type=Path)
    args.add_argument('--takes', type=int, default=6)
    args.add_argument('--seed', type=int, default=1)
    args.add_argument('--only')
    args = args.parse_args()
    voice = json.loads(args.voice.read_text())
    lines = [line for line in voice['lines'] if not args.only or line['id'] in args.only.split(',')]
    args.out.mkdir(parents=True, exist_ok=True)
    # Processor only: on 2026-12-24 this model hung the RX 9060 XT (ROCm 7.2) and
    # the reset of the card reaches every program that uses it.
    torch.set_num_threads(12)
    model = Qwen3TTSModel.from_pretrained(
        'Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', device_map='cpu', dtype=torch.float32)
    for take in range(args.seed, args.seed + args.takes):
        start = time.time()
        torch.manual_seed(take)
        waves, rate = model.generate_voice_design(
            text=[line['text'] for line in lines],
            language=[voice['language']] * len(lines),
            instruct=[voice['voice'] + ' Delivery of this line: ' + line['tone'] for line in lines],
            max_new_tokens=100)  # 12 a second: no line is over 8 s
        for line, wave in zip(lines, waves):
            sf.write(args.out / f"{line['id']}_t{take:02d}.wav", wave, rate)
        print('take', take, round(time.time() - start, 1), 's', flush=True)


if __name__ == '__main__':
    main()
