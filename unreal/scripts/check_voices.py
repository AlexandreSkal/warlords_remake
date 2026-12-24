"""Look for each line the game says it spoke in a recording of its sound.
  check_voices.py <game.log> <heard.raw, 44.1 kHz mono s16>
Started by check_voices.sh. A line counts as heard when its wave, from the
file of the Hub, fits the recording (correlation above 0.8), in the same order."""
import glob
import os
import re
import sys
import wave

import numpy as np

MEDIA = os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media"))
BORROWED = {"dwarf-hero": "dwarf-lord"}
RATE = 44100
heard = np.fromfile(sys.argv[2], "<i2").astype(np.float64)
said = re.findall(r"Voice of (\S+): (\S+)", open(sys.argv[1], errors="replace").read())
size = 1 << int(np.ceil(np.log2(len(heard) + RATE)))
spectrum = np.fft.rfft(heard, size)
power = np.concatenate([[0], np.cumsum(heard ** 2)])
failed, after = not said, 0
for unit, line in said:
    path = sorted(glob.glob(f"{MEDIA}/art/*/{BORROWED.get(unit, unit)}/voice/lines/*/{line}.wav"))[-1]
    with wave.open(path) as f:
        assert (f.getframerate(), f.getnchannels()) == (RATE, 1), path
        wav = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(np.float64)
    wav = wav[:RATE // 2]  # the beginning: an order may cut the rest
    fits = np.fft.irfft(spectrum * np.conj(np.fft.rfft(wav, size)), size)[:len(heard) - len(wav)]
    norm = np.sqrt((power[len(wav):-1] - power[:-len(wav) - 1]) * np.sum(wav ** 2)) + 1e6
    fits = fits[after:] / norm[after:]
    at = int(np.argmax(fits)) + after
    ok = fits[at - after] > 0.8
    failed |= not ok
    after = at if ok else after
    print(f"{'heard' if ok else 'NOT HEARD'} {unit} {line} at {at / RATE:.2f} s, fit {fits.max():.3f}")
print("VOICES FAIL" if failed else f"VOICES OK: {len(said)} lines heard")
sys.exit(failed)
