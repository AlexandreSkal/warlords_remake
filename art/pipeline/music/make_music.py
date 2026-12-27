"""Compose the music of the game (T556): our own pieces, each with the mood, the key,
the pace and the length of the one WBC2 plays at that moment, never its melody.

  P=~/.local/opt/warlords/voice/.venv/bin/python
  $P make_music.py compose <piece> <seed> [<cpus>]   one take, about ten minutes on the processor
  $P make_music.py compare <piece>                   how each take measures beside WBC2's
  $P make_music.py finish <piece> <seed>             that take goes to warlords-media/sounds/music
  $P make_music.py theirs                            and those of WBC2 beside them, to compare

What each piece shall be is in content/music/pieces.json. ACE-Step 1.5 (MIT, weights too) writes
and plays it through acestep.cpp; README.md says how it was installed. On the
processor only: a model hung the graphics card once, and the owner may be playing."""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = Path(os.environ.get("WARLORDS_ACESTEP", "~/.local/opt/warlords/music/acestep.cpp")).expanduser()
MEDIA = Path(os.environ.get("WARLORDS_MEDIA", "~/Projects/warlords-media")).expanduser() / "sounds/music"
WBC2 = next((p for p in (HERE.parents[2] / "game-files/wbc2/Music", Path("~/Projects/warlords/game-files/wbc2/Music").expanduser()) if p.is_dir()), None)
PIECES = json.loads((HERE.parents[2] / "content/music/pieces.json").read_text())
LOUD = -18.0  # LUFS


def take(piece, seed):
    return MEDIA / "takes" / f"{piece}-{seed}.wav"


def compose(piece, seed, cpus=None):
    wanted = PIECES["pieces"][piece]
    MEDIA.joinpath("takes").mkdir(parents=True, exist_ok=True)
    request = MEDIA / "takes" / f"{piece}-{seed}.json"
    request.write_text(json.dumps({
        "caption": wanted["caption"] + ". " + PIECES["always"], "lyrics": "[Instrumental]", "vocal_language": "unknown",
        "lm_negative_prompt": PIECES["never"], "duration": wanted["seconds"], "bpm": wanted["bpm"], "keyscale": wanted["key"],
        "timesignature": wanted["time"], "seed": int(seed), "output_format": "wav16",
        "lm_model": "acestep-5Hz-lm-4B-Q8_0.gguf", "synth_model": "acestep-v15-turbo-Q8_0.gguf"}, indent=1))
    on = ["nice", "-n", "10"] + (["taskset", "-c", cpus] if cpus else [])
    for tool, asked in (("ace-lm", request), ("ace-synth", request.with_name(f"{piece}-{seed}0.json"))):
        subprocess.run([*on, TOOL / "build" / tool, "--models", TOOL / "models", "--device", "CPU", "--request", asked], check=True)
    request.with_name(f"{piece}-{seed}00.wav").rename(take(piece, seed))
    print(take(piece, seed))


def features(path):
    import librosa
    import numpy as np
    y, rate = librosa.load(path, sr=22050)
    chroma = librosa.feature.chroma_stft(y=y, sr=rate, n_fft=8192, hop_length=512).mean(1)
    power = np.abs(librosa.stft(y)) ** 2
    notes = librosa.fft_frequencies(sr=rate)
    level = 20 * np.log10(librosa.feature.rms(y=y)[0] + 1e-6)
    return {"seconds": len(y) / rate, "chroma": chroma / np.linalg.norm(chroma), "bass": power[notes < 150].sum() / power.sum(),
            "bright": float(librosa.feature.spectral_centroid(y=y, sr=rate).mean()), "pace": float(librosa.feature.tempo(y=y, sr=rate)[0]),
            "beats": float(librosa.onset.onset_strength(y=y, sr=rate).mean()), "swell": float(np.percentile(level, 90) - np.percentile(level, 20)),
            "silent": float((level < -55).mean()), "peak": float(np.abs(y).max())}


def compare(piece):
    theirs = features(WBC2 / PIECES["pieces"][piece]["like"]) if WBC2 else None
    for path in ([WBC2 / PIECES["pieces"][piece]["like"]] if WBC2 else []) + sorted(MEDIA.glob(f"takes/{piece}-*.wav")):
        now = features(path)
        same = f"notes {float(now['chroma'] @ theirs['chroma']):.2f}  " if theirs else ""
        print(f"{path.name:22} {same}" + "  ".join(f"{name} {value:.2f}" for name, value in now.items() if name != "chroma"))


def level(y, rate):
    """As loud as every other piece; what the gain pushes up is bent, not cut."""
    import numpy as np
    import pyloudnorm
    y = y * 10 ** ((LOUD - pyloudnorm.Meter(rate).integrated_loudness(y)) / 20)
    loud = np.abs(y) > 0.7
    y[loud] = np.sign(y[loud]) * (0.7 + 0.19 * np.tanh((np.abs(y[loud]) - 0.7) / 0.19))
    return y


def keep(name, y, rate):
    """The WAV is for the game, the MP3 for the Hub."""
    import soundfile as sf
    wav = MEDIA / f"{name}.wav"
    sf.write(wav, y, rate, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", wav, "-b:a", "192k", wav.with_suffix(".mp3")], check=True)
    print(f"{wav}: {len(y) / rate:.0f} s, peak {abs(y).max():.2f}")


def finish(piece, seed):
    import numpy as np
    import soundfile as sf
    y, rate = sf.read(take(piece, seed))
    heard = np.flatnonzero(np.abs(y).max(axis=1) > 0.003)
    y = level(y[max(heard[0] - rate // 20, 0):heard[-1] + rate // 2], rate)
    end = min(4 * rate, len(y))
    y[-end:] *= np.linspace(1, 0, end)[:, None] ** 2
    y[:rate // 50] *= np.linspace(0, 1, rate // 50)[:, None]
    keep(piece, y, rate)


def theirs():
    import soundfile as sf
    MEDIA.mkdir(parents=True, exist_ok=True)
    for piece, wanted in PIECES["pieces"].items():
        y, rate = sf.read(WBC2 / wanted["like"])
        keep(f"{piece}-wbc2", level(y, rate), rate)


if __name__ == "__main__":
    {"compose": compose, "compare": compare, "finish": finish, "theirs": theirs}[sys.argv[1]](*sys.argv[2:])
