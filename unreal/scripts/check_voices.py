"""Look for each line the game says it spoke in a recording of its sound.
  check_voices.py <game.log> <heard.raw, 44.1 kHz mono s16>
Started by check_voices.sh. The file of the Hub is looked for in pieces of a
tenth of a second, up to where the next line may have cut it: a busy computer
stutters, which moves the rest of a line by some hundredths of a second. A line
is heard when half of its pieces or more are there, one after the other."""
import glob
import os
import re
import sys
import wave
from datetime import datetime

import numpy as np

MEDIA = os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media"))
BORROWED = {"dwarf-hero": "dwarf-lord"}
RATE = 44100
PIECE = RATE // 10
heard = np.fromfile(sys.argv[2], "<i2").astype(np.float64)
said = [(datetime.strptime(when, "%Y.%m.%d-%H.%M.%S:%f").timestamp(), unit, line) for when, unit, line in
        re.findall(r"^\[([^\]]+)\].*Voice of (\S+): (\S+)", open(sys.argv[1], errors="replace").read(), re.M)]


def place(piece, begin, end):
    """Where it fits best between two places, and how well."""
    part = heard[max(begin, 0):end]
    if len(part) <= len(piece):
        return 0, 0.0
    size = 1 << int(np.ceil(np.log2(len(part) + len(piece))))
    fits = np.fft.irfft(np.fft.rfft(part, size) * np.conj(np.fft.rfft(piece, size)), size)[:len(part) - len(piece)]
    power = np.concatenate([[0], np.cumsum(part ** 2)])
    fits = fits / (np.sqrt((power[len(piece):] - power[:-len(piece)])[:len(fits)] * np.sum(piece ** 2)) + 1e5)
    at = int(np.argmax(fits))
    return at + max(begin, 0), fits[at]


# Nothing else makes a sound: the first noise is the first line. From there the clock of the game tells where to look.
noise = np.flatnonzero(np.abs(heard) > 100)
if not len(noise):
    sys.exit("VOICES FAIL: the recording is silent")
failed, known = not said, None
for index, (when, unit, line) in enumerate(said):
    path = sorted(glob.glob(f"{MEDIA}/art/*/{BORROWED.get(unit, unit)}/voice/lines/*/{line}.wav"))[-1]
    with wave.open(path) as f:
        assert (f.getframerate(), f.getnchannels()) == (RATE, 1), path
        wav = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(np.float64)
    seconds = said[index + 1][0] - when if index + 1 < len(said) else 9.0  # the end of a cut line is mixed with the next
    wav = wav[:int(min(seconds, 1.0) * RATE)]
    begin_at, end_at = noise[0] - RATE, noise[0] + 3 * RATE
    if known:
        expected = known[0] + int((when - known[1]) * RATE)
        begin_at, end_at = expected - RATE, expected + len(wav) + RATE
    starts, pieces = [], 0
    for begin in range(0, len(wav) - PIECE + 1, PIECE):
        piece = wav[begin:begin + PIECE]
        if np.sqrt(np.mean(piece ** 2)) < 200:
            continue  # silence fits anywhere
        pieces += 1
        at, fit = place(piece, begin_at, end_at)
        if fit > 0.8:
            starts.append(at - begin)
    start = int(np.median(starts)) if starts else 0
    there = sum(abs(each - start) < 0.2 * RATE for each in starts)
    ok = pieces > 0 and there >= 0.5 * pieces
    failed |= not ok
    known = (start, when) if ok else known
    print(f"{'heard' if ok else 'NOT HEARD'} {unit} {line} at {start / RATE:.2f} s, {there} of {pieces} pieces")
print("VOICES FAIL" if failed else f"VOICES OK: {len(said)} lines heard")
sys.exit(failed)
