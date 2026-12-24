"""Choose and finish the takes of one fixed voice (T267, second round).

    python pick_lines.py <voice.json> <takes folder> <anchor.wav> <out folder> [--lower 1.5]

Right words first, then the timbre nearest to the anchor in darkness and
hoarseness. --lower makes the body bigger (pitch and throat, in semitones).
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import librosa
import numpy as np
import parselmouth
import soundfile as sf
from faster_whisper import WhisperModel
from parselmouth.praat import call

from finish import master, trim
from pick_takes import errors, words


def timbre(wave, rate):
    """Middle of the spectrum in Hz (low is dark) and harmonics to noise in dB (low is hoarse)."""
    power = np.abs(np.fft.rfft(wave)) ** 2
    centre = float((power * np.fft.rfftfreq(len(wave), 1 / rate)).sum() / power.sum())
    values = call(parselmouth.Sound(wave.astype('float64'), rate), 'To Harmonicity (cc)', .01, 60, .1, 1.).values
    return centre, float(values[values > -100].mean())


def finish(wave, rate, lower, chest):
    """Bigger body, more chest, less hiss, a little grit."""
    chain = (f"asetrate={rate}*{2 ** (-lower / 12):.5f},aresample={rate},atempo={2 ** (lower / 12):.5f},"
             f"highpass=f=60,bass=g={chest}:f=170,treble=g={-4 if chest > 0 else 0}:f=3800")
    with tempfile.TemporaryDirectory() as folder:
        sf.write(folder + '/in.wav', wave, rate, subtype='FLOAT')
        subprocess.run(['ffmpeg', '-v', 'error', '-i', folder + '/in.wav', '-af', chain, '-c:a', 'pcm_f32le', folder + '/out.wav'], check=True)
        wave, _ = sf.read(folder + '/out.wav', dtype='float32')
    wave = wave / np.abs(wave).max()
    return master(np.tanh(wave * 2.2), rate)


def main():
    args = argparse.ArgumentParser()
    args.add_argument('voice', type=Path)
    args.add_argument('takes', type=Path)
    args.add_argument('anchor')
    args.add_argument('out', type=Path)
    args.add_argument('--lower', type=float, default=1.5)
    args.add_argument('--chest', type=float, default=4, help='bass in dB; below zero for a muffled voice')
    args = args.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    whisper = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=4)
    for line in json.loads(args.voice.read_text())['lines']:
        found = []
        for path in sorted(args.takes.glob(line['id'] + '_t*.wav')):
            wave, rate = sf.read(path, dtype='float32')
            wave = trim(wave, rate)
            heard = ' '.join(s.text for s in whisper.transcribe(
                librosa.resample(wave, orig_sr=rate, target_sr=16000), language='en')[0]).strip()
            wrong = errors(words(heard)[-len(words(line['text'].replace('Hrrm!', ''))):], words(line['text'].replace('Hrrm!', '')))
            centre, clean = timbre(wave, rate)
            f0, voiced, _ = librosa.pyin(wave, fmin=60, fmax=450, sr=rate)
            pitch = float(np.median(f0[voiced])) if voiced.any() else 0
            found.append((wrong * 10 + centre / 300 + clean / 6 + pitch / 80, path.stem, heard, round(centre), round(clean, 1), round(pitch), wave, rate))
        found.sort(key=lambda item: item[0])
        for item in found:
            print(args.takes.name, *item[1:6], round(len(item[6]) / item[7], 2), flush=True)
        best = finish(found[0][6], found[0][7], args.lower, args.chest)
        sf.write(args.out / (line['id'] + '.wav'), best, found[0][7], subtype='PCM_16')
        print('  ->', [round(value, 1) for value in timbre(best, found[0][7])], flush=True)


if __name__ == '__main__':
    main()
