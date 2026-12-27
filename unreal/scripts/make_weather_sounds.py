#!/usr/bin/env python3
"""The sounds of rain and thunder (T547), made from nothing: no recording is in them.

  python3 unreal/scripts/make_weather_sounds.py [folder]

Writes light.wav and storm.wav, loops without a seam, and near-1..3.wav and
far-1..3.wav to ~/Projects/warlords-media/sounds/weather/. The same numbers come
out every time. Then bring them into the game: ue/import_weather_sounds.py.

Rain is noise with the colour of rain, gusts, and thousands of single drops.
Thunder is worked out as it happens: a crooked channel some kilometres long
bangs everywhere at once, and what is farther away arrives later, weaker and
duller; then the land throws it back."""
import os
import sys
import wave

import numpy as np

RATE = 44100
SOUND = 343.0  # m/s
MEDIA = os.environ.get("WARLORDS_MEDIA", os.path.expanduser("~/Projects/warlords-media"))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MEDIA, "sounds", "weather")


def db(x):
    return 10.0 ** (x / 20.0)


def coloured(rng, count, points):
    """Noise that ends as it begins, with these levels (Hz: dB) in its spectrum."""
    hz = np.fft.rfftfreq(count, 1 / RATE)
    level = np.interp(np.log10(np.maximum(hz, 1.0)), np.log10(list(points)), list(points.values()))
    bins = (rng.normal(size=hz.size) + 1j * rng.normal(size=hz.size)) * db(level)
    bins[hz < 20] = 0
    x = np.fft.irfft(bins, count)
    return x / x.std()


def swell(rng, count, waves, depth):
    """Slow gusts, whole waves so that the loop has no seam."""
    t = np.arange(count) / count
    x = sum(rng.uniform(0.5, 1) * np.sin(2 * np.pi * (n * t + rng.uniform())) for n in waves)
    return db(depth * x / np.abs(x).max())


def drops(rng, count, many, low, high, loudest):
    """Single drops: a short tick, some of them ringing as on wood or in a puddle."""
    x = np.zeros((count, 2))
    for _ in range(many):
        hz = np.exp(rng.uniform(np.log(low), np.log(high)))
        ring = rng.uniform(0.0015, 0.006) if rng.uniform() < 0.8 else rng.uniform(0.008, 0.02)
        n = int(ring * 6 * RATE)
        t = np.arange(n) / RATE
        up = 1.0 + rng.uniform(0.0, 0.5) * t / t[-1]  # a bubble rises in pitch
        tick = np.sin(2 * np.pi * hz * up * t + rng.uniform(0, 6.28)) * np.exp(-t / ring)
        tick += 0.5 * rng.normal(size=n) * np.exp(-t / 0.0012)
        side = rng.uniform(0.15, 0.85)
        at = (rng.integers(count) + np.arange(n)) % count
        loud = loudest * rng.uniform(0.05, 1) ** 2.5
        x[at, 0] += tick * loud * np.sqrt(1 - side)
        x[at, 1] += tick * loud * np.sqrt(side)
    return x


def rain(seed, seconds, colour, gust, many, loudest, rms):
    rng = np.random.default_rng(seed)
    count = int(seconds * RATE)
    both, wide = coloured(rng, count, colour), [coloured(rng, count, colour) for _ in range(2)]
    bed = np.stack([0.55 * both + 0.83 * each for each in wide], axis=1)
    bed *= swell(rng, count, (1, 2, 3, 5, 7), gust)[:, None]
    x = bed + drops(rng, count, many, 900, 6500, loudest)
    return x * db(rms) / x.std()


def channel(rng, high, away):
    """The middles of the pieces of a crooked channel, from the cloud to the ground, with branches."""
    step = 6.0

    def walk(at, way, metres):
        pieces, turn = [], np.zeros(3)
        for _ in range(int(metres / step)):
            turn = 0.93 * turn + 0.22 * rng.normal(size=3)
            go = way + turn
            at = at + step * go / np.linalg.norm(go)
            if at[2] < 0:
                break
            pieces.append(at.copy())
        return pieces

    trunk = walk(np.array([away + rng.uniform(-200, 200), rng.uniform(-300, 300), high]), np.array([0, 0, -1.0]), high * 1.7)
    places, loud = [trunk], [np.ones(len(trunk))]
    # In the cloud it runs on for a long way: that is the rumble afterwards.
    cloud = walk(trunk[0], np.array([rng.choice([-0.4, 1.0]), rng.uniform(-1, 1), 0.02]), rng.uniform(2200, 3200))
    places.append(cloud)
    loud.append(np.full(len(cloud), 0.75))
    for _ in range(5):
        side = rng.normal(size=3) * [1, 1, 0.3] + [0, 0, -0.5]
        branch = walk(trunk[rng.integers(len(trunk))], side, rng.uniform(150, 700))
        if branch:
            places.append(branch)
            loud.append(np.linspace(0.6, 0.1, len(branch)))
    return np.concatenate([np.array(p) for p in places]), np.concatenate(loud)


def dull(x, corner, order=1.0):
    hz = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (hz / corner) ** 2) ** (order / 2), len(x))


def thunder(seed, away, seconds, corner, peak):
    rng = np.random.default_rng(seed)
    at, loud = channel(rng, rng.uniform(1300, 1900), away)
    count = int(seconds * RATE)
    ears = []
    far = np.linalg.norm(at, axis=1)
    begins = far.min() / SOUND
    rough = np.repeat(rng.uniform(0.25, 1.6, size=len(at) // 14 + 1), 14)[:len(at)]  # claps: some stretches face us
    for ear in (-1, 1):
        x = np.zeros(count * 2)  # room for the filters
        d = np.linalg.norm(at - np.array([0.0, ear * 6.0, 1.7]), axis=1)
        # In bands of distance: what comes from farther is duller.
        for low in np.arange(0, 6000, 400):
            here = (d >= far.min() + low) & (d < far.min() + low + 400)
            if not here.any():
                continue
            part = np.zeros(count * 2)
            when = ((d[here] / SOUND - begins + 0.004) * RATE).astype(int)
            good = when < count - 2000
            np.add.at(part, when[good], (loud * rough / d * 300.0)[here][good])
            n = int(rng.uniform(0.0025, 0.0045) * RATE)  # the N-shaped bang of one piece
            bang = np.zeros(count * 2)
            bang[:n] = np.linspace(1, -1, n)
            part = np.fft.irfft(np.fft.rfft(part) * np.fft.rfft(bang), count * 2)
            x += dull(part, corner / (1 + low / 700.0), 1.6)
        # What hills and woods throw back.
        t = np.arange(count) / RATE
        echo = rng.normal(size=count) * np.exp(-t / 1.1) * (1 - np.exp(-t / 0.12))
        echo = dull(np.pad(echo, (0, count)), corner * 0.35, 2)
        echo *= 0.9 / np.sqrt((echo ** 2).sum())
        x = x + np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(echo), count * 2)
        ears.append(x[:count])
    x = np.stack(ears, axis=1)
    x = np.stack([np.fft.irfft(np.fft.rfft(c) * (np.fft.rfftfreq(count, 1 / RATE) > 28), count) for c in x.T], axis=1)
    x /= np.abs(x).max()
    x = np.tanh(x * 2.0)  # the first clap would drown the rest
    fade = np.ones(count)
    tail = int(2.5 * RATE)
    fade[-tail:] = np.cos(np.linspace(0, np.pi / 2, tail)) ** 2
    fade[:60] = np.linspace(0, 1, 60)
    x *= fade[:, None]
    return x * peak / np.abs(x).max()


def save(name, x):
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    print(f"{name}: {len(x) / RATE:.1f} s, peak {np.abs(x).max():.2f}, {20 * np.log10(x.std()):.1f} dB")


if __name__ == "__main__":
    save("light", rain(1, 17, {30: -24, 120: -20, 400: -15, 1200: -11, 3000: -10, 7000: -13, 20000: -22}, 1.2, 9000, 3.0, -27))
    save("storm", rain(2, 19, {30: -6, 120: -6, 400: -8, 1200: -13, 3000: -17, 7000: -22, 20000: -32}, 2.6, 14000, 1.6, -22))
    for i in (1, 2, 3):
        save(f"near-{i}", thunder(10 + i, 250 + 80 * i, 9.5, 5200, 0.92))
        save(f"far-{i}", thunder(20 + i, 1700 + 350 * i, 11, 900, 0.7))
