"""Change the timbre of the WBC2 lines and keep the acting (T267).

    python reshape_original.py <job.json>

The job: { "recipe": {"throat": .96, "pitch": .96, "grit": 0}, "lines": [{"from": "a.wav", "to": "b.wav"}] }.
The Hub writes it (hub/server/voice.js) with the recipe the owner chose,
content/voice/recipe.json. throat below 1 makes a bigger body, pitch below 1 a
lower voice, grit adds a rough layer. Length and melody stay. The result is still
the WBC2 recording: development only, never in a release.
"""
import json
import sys

import librosa
import numpy as np
import parselmouth
import soundfile as sf
from parselmouth.praat import call
from scipy.signal import butter, sosfiltfilt

from finish import master, trim

RATE = 44100


def middle_pitch(sound, floor, ceiling):
    heights = sound.to_pitch(pitch_floor=floor, pitch_ceiling=ceiling).selected_array['frequency']
    heights = heights[heights > 0]
    return float(np.median(heights)) if len(heights) else 0.0


def reshape(wave, rate, throat, pitch, grit=0):
    short = int(.2 * rate) - len(wave)  # Praat needs a few periods of sound
    sound = parselmouth.Sound(np.pad(wave, (0, max(0, short))).astype('float64'), rate)
    floor, ceiling = 70, 450
    middle = middle_pitch(sound, floor, ceiling)
    if middle > 300:  # women, children and small creatures
        floor, ceiling = 100, 700
        middle = middle_pitch(sound, floor, ceiling)
    # Praat: pitch floor and ceiling, throat ratio, new middle pitch (0 keeps it: a roar has none), melody range, length
    wave = call(sound, 'Change gender', floor, ceiling, throat, middle * pitch, 1.0, 1.0).values[0]
    wave = librosa.resample(wave, orig_sr=rate, target_sr=RATE)
    if grit:
        band = sosfiltfilt(butter(2, [250, 2800], 'bandpass', fs=RATE, output='sos'), wave)
        layer = np.tanh(band / (np.abs(band).max() + 1e-9) * 9)
        level = librosa.feature.rms(y=wave, frame_length=1024, hop_length=256)[0]
        layer *= np.interp(np.arange(len(wave)), np.arange(len(level)) * 256, level)
        wave = wave + grit * sosfiltfilt(butter(2, [200, 3500], 'bandpass', fs=RATE, output='sos'), layer)
    return wave


def main():
    with open(sys.argv[1]) as file:
        job = json.load(file)
    for line in job['lines']:
        wave, rate = librosa.load(line['from'], sr=None)
        wave = master(trim(reshape(wave, rate, **job['recipe']), RATE), RATE)
        if not np.isfinite(wave).all():
            sys.exit('Broken sound: ' + line['from'])
        sf.write(line['to'], wave, RATE, subtype='PCM_16')


if __name__ == '__main__':
    main()
