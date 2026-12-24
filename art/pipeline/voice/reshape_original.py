"""Change the timbre of the WBC2 lines and keep the acting (T267, third round).

    python reshape_original.py <WBC2 speech folder> <out folder> --files ADGXReady,ADGXOrder2 --throat .96 --pitch .96 [--grit .3]

--throat below 1 makes a bigger body, --pitch below 1 a lower voice, --grit adds
a rough layer. The length and the melody stay. The result is still the WBC2
recording: development only, never in a release.
"""
import argparse
from pathlib import Path

import librosa
import numpy as np
import parselmouth
import soundfile as sf
from parselmouth.praat import call
from scipy.signal import butter, sosfiltfilt

from pick_takes import master, trim

RATE = 44100


def reshape(wave, rate, throat, pitch, grit):
    sound = parselmouth.Sound(wave.astype('float64'), rate)
    heights = sound.to_pitch(pitch_floor=70, pitch_ceiling=450).selected_array['frequency']
    middle = float(np.median(heights[heights > 0]))
    # Praat: pitch floor and ceiling, throat ratio, new middle pitch, melody range, length
    wave = call(sound, 'Change gender', 70, 450, throat, middle * pitch, 1.0, 1.0).values[0]
    wave = librosa.resample(wave, orig_sr=rate, target_sr=RATE)
    if grit:
        middle_band = sosfiltfilt(butter(2, [250, 2800], 'bandpass', fs=RATE, output='sos'), wave)
        layer = np.tanh(middle_band / (np.abs(middle_band).max() + 1e-9) * 9)
        level = librosa.feature.rms(y=wave, frame_length=1024, hop_length=256)[0]
        layer *= np.interp(np.arange(len(wave)), np.arange(len(level)) * 256, level)
        wave = wave + grit * sosfiltfilt(butter(2, [200, 3500], 'bandpass', fs=RATE, output='sos'), layer)
    return wave


def main():
    args = argparse.ArgumentParser()
    args.add_argument('speech', type=Path)
    args.add_argument('out', type=Path)
    args.add_argument('--files', required=True)
    args.add_argument('--throat', type=float, default=.96)
    args.add_argument('--pitch', type=float, default=.96)
    args.add_argument('--grit', type=float, default=0)
    args = args.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in args.files.split(','):
        wave, rate = librosa.load(args.speech / (name + '.wav'), sr=None)
        wave = trim(reshape(wave, rate, args.throat, args.pitch, args.grit), RATE)
        sf.write(args.out / (name + '.wav'), master(wave, RATE), RATE, subtype='PCM_16')


if __name__ == '__main__':
    main()
