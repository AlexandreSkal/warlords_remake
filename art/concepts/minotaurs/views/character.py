# The first view of each approved sheet, alone on a white square: character-front.png (T637)
import os,sys
from PIL import Image
R=os.popen('git rev-parse --show-toplevel').read().strip(); sys.path.insert(0,R+'/art/concepts/barbarians/views')
from sheets import figures
M=os.path.expanduser('~/Projects/warlords-media/minotaurs-concepts/')
for u,(f,p) in {'minotaur':('minotaur-sheet-2',(333,333)),'minotaur-king':('king-sheet-4',(373,333)),'minatour-hero':('hero-sheet-2',(294,412)),'horned-skull':('shaman-sheet-2',(318,412)),'basilisk':('basilisk-sheet-2',(222,633)),'titan-minotaur':('titan-sheet-2',(385,569))}.items():
    im,b=figures(M+f+'.jpg',{'a':p})['a']
    if u=='titan-minotaur':  # the sparks above the cauldron do not touch it
        s=Image.open(M+f+'.jpg').convert('RGB'); k=s.width/1300; r=tuple(int(v*k) for v in (236,20,345,150)); im.paste(s.crop(r),r[:2])
    c=im.crop(b); z=1880/max(c.size); c=c.resize((round(c.width*z),round(c.height*z)),Image.LANCZOS)
    o=Image.new('RGB',(2048,2048),'white'); o.paste(c,((2048-c.width)//2,(2048-c.height)//2)); o.save(f'{M}hub/{u}/character-front.png'); print(u,b)
