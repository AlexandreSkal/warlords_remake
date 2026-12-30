#!/usr/bin/env python3
"""Building sites, levels of the White Tower, walls and corrected pictures of the High Elves into the Hub, as review (T664). Approves nothing.
publish_stages.py stage <building> <1|2> | level <2..5> | walls | bright <unit>... | scorpion      Slots that are there already are left alone."""
import json,os,shutil,subprocess,sys
from PIL import Image
from cut import load,M
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.abspath(H+'/../../..'); TOOL='{"provider":"tripo-studio","model":"GPT 2.5 Sunburst"}'
def art(*a):
    r=subprocess.run(['node','hub/server/art-cli.js',*a],cwd=W,capture_output=True,text=True)
    if r.returncode: sys.exit(' '.join(a)+'\n'+r.stderr+r.stdout)
    return r.stdout.strip()
NOTE={'white-tower-level-5':'The round steps are missing in the two side views: they are as in views/body','white-tower-level-3':'The round steps hardly show in the two side views: they are as in views/body','white-tower-stage-2':'The round steps are missing in the two side views: they are as in views/stage-1 and views/body'}
def slots(u): return json.load(open(f'{W}/content/art/high-elves/{u}/art.json'))['slots']
def put(u,stage,slot,files,reason,again=False,tool=TOOL):
    if f'{stage}/{slot}' in slots(u) and not again: return
    v=None
    for f in files:
        out=art('add','high-elves',u,stage,slot,f,'--author','claude',*(['--version',v] if v else ['--tool',tool,'--verdict','pass','--reason',reason])); v=v or out.split()[1]
    print(u,f'{stage}/{slot}',v,len(files)); return v
def picture(src,dst,size):
    os.makedirs(os.path.dirname(dst),exist_ok=True); load(M+src+'.jpg').resize(size,Image.LANCZOS).save(dst); return dst
def set_(u,name,reason):   # one stage or level: its drawing, its picture in the game, its four sides
    d=f'{M}hub/{u}/{name}'; p=f'{u}-{name}'
    subprocess.run([sys.executable,H+'/cut.py','views',u,p+'-sides.jpg',name,'front,left,back,right'],check=True)
    put(u,'concept',name,[picture(p,d+'/sheet.png',(2560,1460)),picture(p+'-in-game',d+'/in-game.png',(1672,954))],reason)
    put(u,'views',name,[f'{d}/{n}.png' for n in ('front','left','back','right')],NOTE.get(p,'Looked at against the sheet; crane and stock are loose and left out'))
k,*a=sys.argv[1:]
if k not in ('stage','level','walls','bright','scorpion'): sys.exit('unknown: '+k)
if k=='stage': set_(a[0],'stage-'+a[1],'Looked at against the finished building: same plot, less of it stands')
elif k=='level': set_('white-tower','level-'+a[0],f'Looked at against level {int(a[0])-1} and BKE{int(a[0])-1} of WBC2')
elif k=='walls':
    if not os.path.exists(W+'/content/art/high-elves/walls/art.json'): art('create','high-elves','walls','Walls and gate','--unit-id','bwg0','--kind','building')
    d=M+'hub/walls/'; P={n:picture('walls-'+n,d+n+'.png',(2560,1460) if n in('sheet','pieces') else (1672,954)) for n in ('sheet','in-game','slots','stage-1','stage-2','pieces')}
    why='Same pieces, sizes and rules as the stone wall of the Dwarves (common/walls v003): walkway, steps, doors, archers on top'
    put('walls','concept','option-a',[P['sheet'],P['in-game']],why); put('walls','concept','character',[P['sheet'],P['in-game'],P['slots']],why)
    for s in ('stage-1','stage-2'): os.makedirs(d+s,exist_ok=True); shutil.copy(P[s],d+s+'/sheet.png'); put('walls','concept',s,[d+s+'/sheet.png'],'Looked at against the finished wall')
    n=['gate-front','block-front','section-front','gate-back','-','block-side']   # the section cut across came out without its walkway: common/walls has it
    subprocess.run([sys.executable,H+'/cut.py','views','walls','walls-pieces.jpg','body',','.join(n)],check=True); put('walls','views','body',[f'{d}body/{x}.png' for x in n if x!='-'],'The pieces straight on; sizes come from common/walls')
else:   # corrections of T632: a new version of the concept, the views stay and are linked to it
    for u in (a or ['scorpion']):
        c=slots(u)['concept/character']['versions'][-1]; d=f'{W}/content/art/high-elves/{u}/concept/character/{c["id"]}/'
        if k=='bright':
            v=put(u,'concept','character',[d+f['name'] if f['name']!='in-game.png' else shutil.copy(f'{M}bright/{u}.png',f'{M}hub/{u}/concept/in-game.png') for f in c['files']],'Same drawing, the battle scene brighter',True)
            for s,x in slots(u).items():
                if s.startswith('views/'): art('link','high-elves',u,*s.split('/'),x['versions'][-1]['id'],'concept/character@'+v)
        else:
            put(u,'views','body',[f'{M}hub/{u}/body/{n}.png' for n in ('front','left','back','right')],'Four rows of six bolts, as on the sheet',True)
            shutil.copy(f'{M}hub/{u}/body/front.png',f'{M}hub/{u}/body-tpose-front.png'); put(u,'concept','body',[f'{M}hub/{u}/body-tpose-front.png'],'Four rows of six bolts',True)
