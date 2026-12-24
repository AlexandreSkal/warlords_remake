"""Design voices from words, to choose the one a unit keeps (T267). Writes anchors/ in the current folder."""
from pathlib import Path
import time,torch,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(12)  # processor only, see README.md
Path('anchors').mkdir(exist_ok=True)
m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',device_map='cpu',dtype=torch.float32)
common=" Big barrel chest, words pushed out from the throat with a growl. Hoarse, coarse, gritty, phlegmy, as after years of smoke, ale and battle shouting. Never clean, never smooth, never high. Live-action epic fantasy film acting, not a cartoon."
V={'a':"Old dwarf warrior, male, about sixty-five. Extremely deep, gravelly, raspy bass voice with constant vocal fry and a rumble in the throat, thick Scottish accent."+common,
'b':"Veteran dwarf axe fighter, male, about fifty-five. Booming, rough, gruff baritone, proud and stubborn, rolled r's, a British accent with a Welsh and Scottish burr, clears his throat with a grunt."+common,
'c':"Ancient dwarf lord, male, about seventy. Low, husky, broken, sandpaper voice, worn out and hoarse, slow and heavy, Scottish accent, growling every word."+common}
T="Hrrm! Come on then, lad. My axe is sharp, my beard is long, and these old bones have one more war in them."
for s in (1,2,3):
    t=time.time(); torch.manual_seed(100+s)
    w,sr=m.generate_voice_design(text=[T]*3,language=['English']*3,instruct=list(V.values()),max_new_tokens=170)
    for k,x in zip(V,w): sf.write(f'anchors/{k}{s}.wav',x,sr)
    print('round',s,round(time.time()-t),flush=True)
