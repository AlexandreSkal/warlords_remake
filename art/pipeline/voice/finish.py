"""Cut the silence of a line and bring it to the loudness of every other line (T267)."""
import librosa
import numpy as np
import pyloudnorm

LOUDNESS = -18.0
PEAK = 10 ** (-1.5 / 20)


def trim(wave, rate):
    _, (start, end) = librosa.effects.trim(wave, top_db=38, frame_length=1024, hop_length=128)
    return wave[max(0, start - int(.015 * rate)):end + int(.06 * rate)]


def master(wave, rate):
    padded = np.pad(wave, (0, max(0, int(.5 * rate) - len(wave))))
    wave = wave * 10 ** ((LOUDNESS - pyloudnorm.Meter(rate).integrated_loudness(padded)) / 20)
    loud = np.abs(wave) > PEAK * .7  # soft knee, so shouts do not clip
    knee = PEAK * .7
    wave[loud] = np.sign(wave[loud]) * (knee + (PEAK - knee) * np.tanh((np.abs(wave[loud]) - knee) / (PEAK - knee)))
    fade = int(.008 * rate)
    wave[:fade] *= np.linspace(0, 1, fade)
    wave[-fade * 3:] *= np.linspace(1, 0, fade * 3)
    return wave
