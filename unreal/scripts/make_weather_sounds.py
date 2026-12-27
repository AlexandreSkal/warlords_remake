#!/usr/bin/env python3
"""The sounds of rain and thunder, cut from free recordings (T558).

  python3 unreal/scripts/make_weather_sounds.py [folder]

What is taken from where, and under which licence: content/effects/weather-sounds.json.
Recordings are fetched once into ~/Projects/warlords-media/sounds/weather/sources/, and
light.wav, storm.wav (loops), near-N.wav and far-N.wav are written beside that folder.
Then bring them into the game: ue/import_weather_sounds.py.

Rain keeps minutes of the recording, so that nobody hears it come round. Its slow swells
are evened out and its loudest single drops held down: those are what tires the ear."""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request
import wave

import numpy as np

RATE = 44100
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MEDIA = os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media"))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MEDIA, "sounds", "weather")
SOURCES = os.path.join(MEDIA, "sounds", "weather", "sources")
CROSS = 6.0  # seconds in which the end of a loop goes over into its beginning


def db(x):
    return 10.0 ** (x / 20.0)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def fetch(source):
    path = os.path.join(SOURCES, source["file"])
    if not os.path.exists(path):
        os.makedirs(SOURCES, exist_ok=True)
        request = urllib.request.Request(source["url"], headers={"User-Agent": "game-build-script/1.0"})
        with urllib.request.urlopen(request, timeout=120) as answer:
            data = answer.read()
        with open(path, "wb") as f:
            f.write(data)
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != source["sha256"]:
            raise SystemExit(f"{path} is not the recording that was chosen")
    return path


def cut(path, start, seconds):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(seconds), "-i", path,
                          "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    if len(x) < (seconds - 0.1) * RATE:
        raise SystemExit(f"{path} ends before {start + seconds} s")
    return x


def band(x, low=None, high=None):
    """Gentle ends of the spectrum, without a shift in time."""
    hz = np.maximum(np.fft.rfftfreq(len(x), 1 / RATE), 1e-3)
    gain = np.ones(hz.size)
    if low:
        gain /= np.sqrt(1 + (low / hz) ** 4)
    if high:
        gain /= np.sqrt(1 + (hz / high) ** 4)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * gain[:, None], len(x), axis=0)


def held(x, most):
    """Peaks bent over softly, both sides alike; none goes past `most`."""
    peak = np.abs(x).max(axis=1)
    knee = most * 0.6
    over = np.maximum(peak - knee, 0)
    goal = np.where(peak > knee, (knee + (most - knee) * np.tanh(over / (most - knee))) / np.maximum(peak, 1e-9), 1.0)
    # The gain goes down before the peak and comes back slowly: no click of its own.
    size = 64
    blocks = np.pad(goal, (0, -len(goal) % size), constant_values=1.0).reshape(-1, size).min(axis=1)
    near = np.minimum.reduce([np.roll(blocks, n) for n in range(-2, 5)])
    smooth = np.convolve(np.pad(near, 2, mode="edge"), np.ones(5) / 5, "valid")
    return x * np.interp(np.arange(len(x)), np.arange(len(smooth)) * size + size / 2, smooth)[:, None]


def even(x, seconds=8):
    """Takes out what changes more slowly than some seconds."""
    size = RATE // 2
    level = np.array([rms(x[i:i + size]) for i in range(0, len(x) - size + 1, size)])
    wide = 2 * seconds + 1
    slow = np.exp(np.convolve(np.pad(np.log(level), wide // 2, mode="edge"), np.ones(wide) / wide, "valid"))
    return x / np.interp(np.arange(len(x)), np.arange(len(slow)) * size + size / 2, slow)[:, None]


def rain(x, piece):
    x = even(band(x, piece.get("low"), piece.get("high")))
    x = held(x / rms(x), db(piece["crest"]))
    lap = int(CROSS * RATE)
    t = np.linspace(0, np.pi / 2, lap)[:, None]
    x = np.concatenate([x[-lap:] * np.cos(t) + x[:lap] * np.sin(t), x[lap:-lap]])
    return x / rms(x) * db(piece["level"])


def thunder(x, piece):
    x = band(x, piece.get("low", 25), piece.get("high"))
    loudest = max(rms(x[i:i + RATE]) for i in range(0, len(x) - RATE, RATE // 4))
    x = held(x / loudest * db(piece["level"]), 0.97)
    begin, end = int(piece.get("rise", 0.005) * RATE), int(piece["fade"] * RATE)
    x[:begin] *= np.linspace(0, 1, begin)[:, None]
    x[-end:] *= np.cos(np.linspace(0, np.pi / 2, end))[:, None] ** 2
    return x


def main():
    with open(os.path.join(REPO, "content/effects/weather-sounds.json")) as f:
        recipe = json.load(f)
    os.makedirs(OUT, exist_ok=True)
    for name, piece in recipe["pieces"].items():
        x = cut(fetch(recipe["sources"][piece["source"]]), piece["start"], piece["seconds"])
        x = rain(x, piece) if name in ("light", "storm") else thunder(x, piece)
        peak = np.abs(x).max()
        if peak >= 1:
            raise SystemExit(f"{name} is too loud: {peak:.2f}")
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as f:
            f.setnchannels(2), f.setsampwidth(2), f.setframerate(RATE)
            f.writeframes((x * 32767).round().astype("<i2").tobytes())
        print(f"{name}: {len(x) / RATE:.0f} s, {20 * np.log10(rms(x)):.1f} dB, peak {peak:.2f}")


if __name__ == "__main__":
    main()
