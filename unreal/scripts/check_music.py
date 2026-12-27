"""Look for the music, and for the hero over it, in a recording of a match (T556).
  check_music.py <game.log> <heard.raw, 44.1 kHz mono s16>
Started by check_voices.sh --music. Each piece the game says it plays is looked
for in pieces of half a second; the same place in the recording tells how loud
it was: in the quiet, and while a unit spoke."""
import glob
import os
import re
import sys
from datetime import datetime

import numpy as np
import subprocess

MEDIA = os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media"))
MUSIC = next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../game-files/wbc2/Music"),
                         os.path.expanduser("~/Projects/warlords/game-files/wbc2/Music")) if os.path.isdir(p))
RATE = 11025  # enough to know a piece again, and quick
PART = RATE // 2


def sound(*source):
    raw = subprocess.run(["ffmpeg", "-v", "error", *source, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<i2").astype(np.float64)


def clock(when):
    return datetime.strptime(when, "%Y.%m.%d-%H.%M.%S:%f").timestamp()


def fits(part, within):
    size = 1 << int(np.ceil(np.log2(len(part) + len(within))))
    match = np.fft.irfft(np.fft.rfft(within, size) * np.conj(np.fft.rfft(part, size)), size)[:len(within) - len(part)]
    power = np.concatenate([[0], np.cumsum(within ** 2)])
    match = match / (np.sqrt((power[len(part):] - power[:-len(part)])[:len(match)] * np.sum(part ** 2)) + 1e4)
    at = int(np.argmax(match))
    gain = np.dot(within[at:at + len(part)], part) / np.sum(part ** 2)
    return at, match[at], gain


log = open(sys.argv[1], errors="replace").read()
heard = sound("-f", "s16le", "-ar", "44100", "-ac", "1", "-i", sys.argv[2])
played = [(clock(w), piece, moment) for w, piece, moment in re.findall(r"^\[([^\]]+)\].*Music: (\S+), (\S+)", log, re.M)]
voices = [(clock(w), unit, line) for w, unit, line in re.findall(r"^\[([^\]]+)\].*Voice of (\S+): (\S+)", log, re.M)]
failed = not played or not voices
offset = None  # the place in the recording of the clock's zero, known after the first piece
for index, (when, piece, moment) in enumerate(played):
    wav = sound("-i", f"{MUSIC}/{piece.replace('-', '').capitalize()}.mp3")
    seconds = min(played[index + 1][0] - when if index + 1 < len(played) else 8.0, 25.0)
    quiet, spoken, parts = [], [], 0
    for begin in range(0, int((seconds - 0.5) * RATE), PART):
        part = wav[begin:begin + PART]
        if np.sqrt(np.mean(part ** 2)) < 150:
            continue
        first = 0 if offset is None else int((when + offset - 1.5) * RATE) + begin
        window = heard[max(first, 0):] if offset is None else heard[max(first, 0):first + 3 * RATE + PART]
        if len(window) <= PART:
            break
        parts += 1
        at, fit, gain = fits(part, window)
        talk = any(-0.5 < when + begin / RATE - v[0] < 2 for v in voices)
        if fit > (0.3 if talk else 0.7):
            (spoken if talk else quiet).append(gain)
            if offset is None:
                offset = (max(first, 0) + at - begin) / RATE - when
    ok = len(quiet) + len(spoken) >= 0.5 * parts > 0
    failed |= not ok
    say = lambda gains: f"{np.median(gains):.2f}" if gains else "-"
    print(f"{'heard' if ok else 'NOT HEARD'} {piece} ({moment}) for {seconds:.0f} s, {len(quiet) + len(spoken)} of {parts} parts, "
          f"loudness {say(quiet)}, under a voice {say(spoken)}")
for when, unit, line in voices if offset is not None else []:
    path = sorted(glob.glob(f"{MEDIA}/art/*/{unit}/voice/lines/*/{line}.wav"))[-1]
    wav = sound("-i", path)[:PART]  # its beginning: the next line may cut the rest
    first = max(int((when + offset - 1.5) * RATE), 0)
    at, fit, gain = fits(wav, heard[first:first + 3 * RATE + PART])
    loud = lambda part: np.sqrt(np.mean(part ** 2))
    music = loud(heard[max(first + at - RATE, 0):max(first + at - RATE // 10, 1)])
    ok = fit > 0.7
    failed |= not ok
    print(f"{'heard' if ok else 'NOT HEARD'} {unit} {line}, fit {fit:.2f}: {gain * loud(wav):.0f}, {music:.0f} before it")
print("MUSIC FAIL" if failed else "MUSIC OK")
sys.exit(failed)
