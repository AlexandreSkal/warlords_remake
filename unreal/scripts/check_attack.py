"""How loud a battle is in a recording (T589).
  check_attack.py <game.log> <heard.raw, 44.1 kHz mono s16>
Started by check_voices.sh --attack. Tells the loudness of each five seconds, by
what a television gives (without what is below 180 Hz), how many sounds of the
fight the game played in them, and fails when the sum of all was cut."""
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime

import numpy as np

RATE = 44100
raw = np.fromfile(sys.argv[2], "<i2").astype(np.float64) / 32768
high = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", sys.argv[2], "-af", "highpass=f=180,highpass=f=180",
                                     "-f", "f32le", "-"], check=True, capture_output=True).stdout, "<f4").astype(np.float64)
played = [(datetime.strptime(when, "%Y.%m.%d-%H.%M.%S:%f").timestamp(), name) for when, name in
          re.findall(r"^\[([^\]]+)\].*Attack: (\S+)", open(sys.argv[1], errors="replace").read(), re.M)]
if not played:
    sys.exit("ATTACK FAIL: the game played no sound of a fight")
part = 5 * RATE
for at in range(0, len(high) - part, part):
    loud = 10 * np.log10(np.mean(high[at:at + part] ** 2) + 1e-12)
    print(f"{at // RATE:4} s  {loud:6.1f} dB  peak {np.abs(raw[at:at + part]).max():.2f}")
print("sounds of the fight:", len(played), "in", round(played[-1][0] - played[0][0]), "s;", dict(Counter(n for _, n in played).most_common()))
cut = int(np.sum(np.abs(raw) >= 0.999))
print("ATTACK", "FAIL" if cut > 20 else "ok", f"{cut} samples cut, highest peak {np.abs(raw).max():.2f}")
sys.exit(cut > 20)
