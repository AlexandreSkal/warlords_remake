#!/usr/bin/env python3
"""The sounds of rain and thunder, cut from free recordings (T558, T573).

  python3 unreal/scripts/make_weather_sounds.py [folder]

What is taken from where, and under which licence: content/effects/weather-sounds.json.
Recordings are fetched once into ~/Projects/warlords-media/sounds/weather/sources/, and
light.wav, storm.wav (loops), near-N.wav and far-N.wav are written beside that folder.
Then bring them into the game: ue/import_weather_sounds.py.

Rain keeps minutes of the recording, so that nobody hears it come round. Its slow swells
are evened out and its loudest single drops held down: those are what tires the ear.

Loudness is measured as small speakers give it (heard()). Those of WBC2, to compare, are
made as loud as ours into the folder wbc2, when they were extracted on this computer; they
stay out of git and of any release. At the end the mix of a match is checked: music over
rain, thunder over both."""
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
WBC2 = next((p for p in (os.path.join(r, "reverse-engineering/extracted/sounds/sfx") for r in (REPO, os.path.expanduser("~/Projects/warlords"))) if os.path.isdir(p)), None)
THEIRS = {"light": "Rain", "storm": "Rain", "near-1": "LightningH1", "near-2": "LightningH2", "near-3": "LightningM1", "near-4": "LightningH2",
          "far-1": "LightningL1", "far-2": "LightningM2", "far-3": "LightningL2", "far-4": "LightningM2"}
MUSIC = -26.0  # dB of the music of a match as it is played, by the measure of heard()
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
    """seconds: None for all of it."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), *(["-t", str(seconds)] if seconds else []), "-i", path,
                          "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    if seconds and len(x) < (seconds - 0.1) * RATE:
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


def eased(x, most):
    """No peak past `most`, by a gain that takes a sixth of a second to change. Thunder is deep:
    a gain that follows each wave of it, as held() does, crackles and trembles (T577)."""
    size, wide = 64, 55
    peak = np.pad(np.abs(x).max(axis=1), (0, -len(x) % size)).reshape(-1, size).max(axis=1)
    goal = np.pad(np.minimum(1.0, most * 0.98 / np.maximum(peak, 1e-9)), 2 * wide + 2, mode="edge")
    least = np.lib.stride_tricks.sliding_window_view(goal, 2 * wide + 3).min(axis=1)
    bell = np.hanning(2 * wide + 3)
    gain = np.convolve(least, bell / bell.sum(), "valid")
    return x * np.interp(np.arange(len(x)), np.arange(len(gain)) * size + size / 2, gain)[:, None]


def even(x, seconds=8):
    """Takes out what changes more slowly than some seconds."""
    size = RATE // 2
    level = np.array([rms(x[i:i + size]) for i in range(0, len(x) - size + 1, size)])
    wide = 2 * seconds + 1
    slow = np.exp(np.convolve(np.pad(np.log(level), wide // 2, mode="edge"), np.ones(wide) / wide, "valid"))
    return x / np.interp(np.arange(len(x)), np.arange(len(slow)) * size + size / 2, slow)[:, None]


def heard(x):
    """As a television or a small speaker gives it: hardly anything below 180 Hz."""
    hz = np.maximum(np.fft.rfftfreq(len(x), 1 / RATE), 1e-3)
    return np.fft.irfft(np.fft.rfft(x, axis=0) / np.sqrt(1 + (180 / hz) ** 8)[:, None], len(x), axis=0)


def loudest(x):
    """Of any half second."""
    x, half = heard(x), RATE // 2
    return max(rms(x[i:i + half]) for i in range(0, max(1, len(x) - half), RATE // 10))


def rain(x, piece):
    x = even(band(x, piece.get("low"), piece.get("high")))
    x = held(x / rms(x), db(piece["crest"]))
    lap = int(CROSS * RATE)
    t = np.linspace(0, np.pi / 2, lap)[:, None]
    x = np.concatenate([x[-lap:] * np.cos(t) + x[:lap] * np.sin(t), x[lap:-lap]])
    return x / rms(x) * db(piece["level"])


def thunder(x, piece):
    x = band(x, piece.get("low", 25), piece.get("high"))
    for _ in range(4):  # easing the peaks takes some loudness away
        x = eased(x / loudest(x) * db(piece["level"]), 0.97)
    begin, end = int(piece.get("rise", 0.005) * RATE), int(piece["fade"] * RATE)
    x[:begin] *= np.linspace(0, 1, begin)[:, None]
    x[-end:] *= np.cos(np.linspace(0, np.pi / 2, end))[:, None] ** 2
    return x


def write(name, x):
    peak = np.abs(x).max()
    if peak >= 1:
        raise SystemExit(f"{name} is too loud: {peak:.2f}")
    path = os.path.join(OUT, name + ".wav")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(RATE)
        f.writeframes((x * 32767).round().astype("<i2").tobytes())


def main():
    with open(os.path.join(REPO, "content/effects/weather-sounds.json")) as f:
        recipe = json.load(f)
    with open(os.path.join(REPO, "content/effects/weather.json")) as f:
        played = json.load(f)["sound"]
    match = {}
    for name, piece in recipe["pieces"].items():
        falls = name in ("light", "storm")
        x = cut(fetch(recipe["sources"][piece["source"]]), piece["start"], piece["seconds"])
        x = rain(x, piece) if falls else thunder(x, piece)
        write(name, x)
        level = rms(heard(x)) if falls else loudest(x)
        match[name] = 20 * np.log10(level * played[name.split("-")[0]])
        print(f"{name}: {len(x) / RATE:.0f} s, in a match {match[name]:.1f} dB, peak {np.abs(x).max():.2f}")
        if WBC2:
            y = cut(os.path.join(WBC2, THEIRS[name] + ".wav"), 0, None)
            for _ in range(4):
                y = (held if falls else eased)(y * level / (rms(heard(y)) if falls else loudest(y)), 0.97)
            write("wbc2/" + name, y)
    for name, level in match.items():
        least, most = {"light": (-99, MUSIC - 8), "storm": (-99, MUSIC - 5), "near": (MUSIC + 7, 0), "far": (MUSIC + 4, 0)}[name.split("-")[0]]
        if not least <= level <= most:
            raise SystemExit(f"{name} does not fit the mix: {level:.1f} dB, wanted {least} to {most}")
    print("the mix fits: rain under the music, thunder over both")


if __name__ == "__main__":
    main()
