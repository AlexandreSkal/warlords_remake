"""Pick the best take of each line and master it (T267).

    python pick_takes.py <voice.json> <takes folder> <WBC2 speech folder> <out folder>

A take must say the right words (Whisper). Among those, the best one sounds
most like the other takes of the same voice (speaker embedding) and is closest
to the WBC2 line in length, melody and height. The WBC2 file is only measured here; the
voice model never receives it.
"""
import json
import re
import sys
from pathlib import Path

import librosa
import numpy as np
import pyloudnorm
import soundfile as sf
import torch
from faster_whisper import WhisperModel

LOUDNESS = -18.0
PEAK = 10 ** (-1.5 / 20)


def words(text):
    return re.sub(r"[^a-z ]", "", text.lower().replace("'", "")).split()


def errors(heard, wanted):
    row = list(range(len(wanted) + 1))
    for i, a in enumerate(heard, 1):
        last, row[0] = row[0], i
        for j, b in enumerate(wanted, 1):
            last, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, last + (a != b))
    return row[-1] / max(1, len(wanted))


def trim(wave, rate):
    _, (start, end) = librosa.effects.trim(wave, top_db=38, frame_length=1024, hop_length=128)
    return wave[max(0, start - int(.015 * rate)):end + int(.06 * rate)]


def melody(wave, rate):
    """Pitch over the line in semitones around its own middle, 24 points."""
    f0, voiced, _ = librosa.pyin(wave, fmin=60, fmax=450, sr=rate, frame_length=1024, hop_length=256)
    if voiced.sum() < 5:
        return None, None
    middle = float(np.median(f0[voiced]))
    at = np.linspace(0, len(f0) - 1, 24)
    return 12 * np.log2(np.interp(at, np.flatnonzero(voiced), f0[voiced]) / middle), middle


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


def embeddings(waves):
    from qwen_tts import Qwen3TTSModel
    model = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
    out = []
    for wave, rate in waves:
        item = model.create_voice_clone_prompt(ref_audio=(wave, rate), x_vector_only_mode=True)[0]
        vector = item.ref_spk_embedding.float().cpu().numpy().ravel()
        out.append(vector / np.linalg.norm(vector))
    return np.array(out)


def main():
    voice_file, takes_dir, speech, out = map(Path, sys.argv[1:5])
    voice = json.loads(voice_file.read_text())
    out.mkdir(parents=True, exist_ok=True)
    whisper = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=8)
    rows = []
    for line in voice['lines']:
        source, _ = librosa.load(speech / line['reference'], sr=22050)
        source = trim(source, 22050)
        want, height = melody(source, 22050)
        for path in sorted(takes_dir.glob(line['id'] + '_t*.wav')):
            wave, rate = sf.read(path, dtype='float32')
            wave = trim(wave, rate)
            heard = ' '.join(s.text for s in whisper.transcribe(
                librosa.resample(wave, orig_sr=rate, target_sr=16000), language='en', beam_size=5)[0]).strip()
            shape, pitch = melody(librosa.resample(wave, orig_sr=rate, target_sr=22050), 22050)
            rows.append(dict(line=line['id'], take=path.stem, wave=wave, rate=rate, heard=heard,
                             wrong=errors(words(heard), words(line['text'])), pitch=pitch,
                             high=6. if not (height and pitch) else abs(12 * np.log2(pitch / height)),
                             seconds=len(wave) / rate, source=len(source) / 22050,
                             tune=6. if want is None or shape is None else float(np.abs(want - shape).mean())))
    vectors = embeddings([(row['wave'], row['rate']) for row in rows])
    centre = np.median(vectors[[row['wrong'] == 0 for row in rows]], axis=0)
    centre /= np.linalg.norm(centre)
    report = []
    for line in voice['lines']:
        group = [(row, float(vectors[i] @ centre)) for i, row in enumerate(rows) if row['line'] == line['id']]
        def cost(pair):
            row, same = pair
            return row['wrong'] * 6 + (1 - same) * 8 + abs(np.log(row['seconds'] / row['source'])) * 1.5 + row['tune'] * .15 + row['high'] * .15
        ranked = sorted(group, key=cost)
        for place, (row, same) in enumerate(ranked[:3]):
            report.append(dict(line=line['id'], place=place + 1, take=row['take'], heard=row['heard'], wrong=round(row['wrong'], 2),
                               same_voice=round(same, 3), seconds=round(row['seconds'], 2), wbc2_seconds=round(row['source'], 2),
                               melody_off=round(row['tune'], 1), high_off=round(row['high'], 1), pitch=row['pitch'] and round(row['pitch'])))
            print(report[-1], flush=True)
        best = ranked[0][0]
        sf.write(out / (line['id'] + '.wav'), master(best['wave'].copy(), best['rate']), best['rate'], subtype='PCM_16')
    (out / 'report.json').write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
