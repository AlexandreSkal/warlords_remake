"""Films and contact sheet of one clip, and the film beside the WBC2 sprites (T179).

python3 film.py <out dir of make_clips.py> <renders dir> <clip>
Renders: render_compare.py <clip> -90,30 <renders>/<clip>-s all, and -45,30 <renders>/<clip>-q all.
The -vs-wbc2 film and -check image hold WBC2 art: media folder only, never in git.
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image

REF = Path(os.environ.get('WBC2_REF', '/home/asantos/Projects/warlords/reverse-engineering'))  # extracted/ exists only in the primary checkout
sys.path.insert(0, str(REF / 'scripts'))
import rle_sprite

SHEET = {'w': 16, 'f': 17, 'd': 16, 'a': 16, '': 1}                                # frames per direction row


def cells(k, row):
    im = rle_sprite.decode((REF / f'extracted/xcr/GamePicts/ADIX{k}.RLE').read_bytes()); h = im.height // 8; w = im.width // SHEET[k]
    return [im.crop((i * w, row * h, (i + 1) * w, (row + 1) * h)) for i in range(SHEET[k])]


src, out, name = sys.argv[1:]
info=json.load(open(os.path.join(src, 'clips.json'))); c=info[name]; P=480
fr=[[Image.open(f).convert('RGB').resize((P,P),Image.LANCZOS) for f in sorted(Path(f'{out}/{name}-{v}').glob('*.png'))] for v in 'sq']; n=len(fr[0]); bg=fr[0][0].getpixel((4,P-4))
seq=list(range(n))*max(2,round(96/n)) if c['loop'] else ([0]*8+list(range(n))+[n-1]*(24 if name=='Death' else 12))*(3 if name!='IdleShield' else 2)
pair=lambda i:(lambda o:(o.paste(fr[0][i],(0,0)),o.paste(fr[1][i],(P,0)),o)[2])(Image.new('RGB',(2*P,P)))
def write(path,ims,size):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%size,'-r','24','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',path],stdin=subprocess.PIPE)
    for i in ims: p.stdin.write(i.tobytes())
    p.stdin.close(); assert p.wait()==0
ours=[pair(i) for i in range(n)]; write(f'{out}/{name}.mp4',(ours[i] for i in seq),(2*P,P))
if name!='Idle' and 'motion' not in c:
    k=c['wbc2']; ortho=3.0 if name=='Death' else 2.35; y0=P/2+.537*P/ortho; art=[]
    for row in (2,3):
        st=cells('',row)[0]; op=lambda im:im.getchannel('A').point(lambda a:255 if a==255 else 0).getbbox(); b=op(st); z=1.40*.87*P/ortho/(b[3]-b[1])*1.12
        L=[]
        for im in cells(k,row):
            # cells of every sheet are centred on the unit
            w,h=round(im.width*z),round(im.height*z); o=Image.new('RGB',(P,P),bg); big=im.resize((w,h),0); ax=(im.width/2)*z; ay=(im.height/2+(b[3]-st.height/2))*z; o.paste(big,(round(P/2-ax),round(y0+.1*P/ortho-ay)),big); L.append(o)
        art.append(L)
    at=c['wbc2Frames']; k_of=lambda i:max(j for j,f in enumerate(at) if f<=i+1)
    def both(i):
        o=Image.new('RGB',(2*P,2*P)); [o.paste(art[v][k_of(i)],(v*P,0)) for v in (0,1)]; o.paste(ours[i],(0,P)); return o
    vs=[both(i) for i in range(n)]; write(f'{out}/{name}-vs-wbc2.mp4',(vs[i] for i in seq),(2*P,2*P))
    m=[vs[at[j]-1].resize((320,320)) for j in (0,3,5,8,11,len(at)-1)]; o=Image.new('RGB',(1920,320)); [o.paste(x,(i*320,0)) for i,x in enumerate(m)]; o.save(f'{out}/{name}-check.png')
idx=[f-1 for f in c['wbc2Frames']] if len(c['wbc2Frames'])>8 else [round(i*(n-1)/7) for i in range(8)]
idx=idx[:16]; s=200; R=(len(idx)+7)//8; o=Image.new('RGB',(8*s,2*R*s),bg)
for v in (0,1):
    for j,i in enumerate(idx): o.paste(fr[v][i].resize((s,s),Image.LANCZOS),(j%8*s,(v*R+j//8)*s))
o.save(f'{out}/{name}-sheet.png'); print(name,n,len(seq),bg)
