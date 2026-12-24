"""Give an acted line our own voice: the acting stays, the voice changes (T267).

    python convert_performance.py <our anchor.wav> <out folder> <acted line.wav>...

Runs in ~/.local/opt/warlords/voice-convert/.venv (Chatterbox, MIT). The acted
line may be anyone who agreed to it, such as the owner on a microphone. With a
WBC2 line as the source it is for development only.
"""
import sys
import time
from pathlib import Path

import soundfile as sf
import torch
from chatterbox.vc import ChatterboxVC


def main():
    anchor, out, *lines = sys.argv[1:]
    Path(out).mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(12)  # processor only, see README.md
    model = ChatterboxVC.from_pretrained('cpu')
    for line in lines:
        start = time.time()
        torch.manual_seed(3)
        wave = model.generate(line, target_voice_path=anchor)
        sf.write(Path(out) / Path(line).name, wave.squeeze(0).numpy(), model.sr)
        print(Path(line).name, round(time.time() - start), 's', flush=True)


if __name__ == '__main__':
    main()
