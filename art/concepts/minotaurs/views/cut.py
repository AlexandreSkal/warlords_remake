"""Views of the Minotaurs, cut from their sheets into white 2048 squares (T637).
Sheets: ~/Projects/warlords-media/minotaurs-concepts/views/<name>-<round>.jpg; result: <unit>/<piece>/<view>.png there.
Run: python3 cut.py [first body machine gear] (all when empty)"""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../barbarians/views'))
import sheets
from sheets import figures,squares,reach
from PIL import Image,ImageDraw,ImageOps
V=sheets.V=os.path.expanduser('~/Projects/warlords-media/minotaurs-concepts/views/')
FOUR=('front','left','back','right')
def mirror(d,a,b): ImageOps.mirror(Image.open(f'{V}{d}/{a}.png')).save(f'{V}{d}/{b}.png')
def middle(im):
    b=ImageOps.invert(im.convert('L')).point(lambda v:255*(v>30)).getbbox(); o=Image.new('RGB',im.size,'white'); o.paste(im.crop((b[0],0,b[2],2048)),(1024-(b[2]-b[0])//2,0)); return o
def four(sheet,out,xs,y,u0=320):
    squares(figures(V+sheet,{n:(x,y) for n,x in zip(FOUR,xs)}),V+out); reach(out,u0)
def first():
    four('minotaur-views-1.jpg','minotaur/body',(373,840,1327,1813),500)
    four('bearer-views-1.jpg','titan-minotaur/bearer',(407,893,1387,1867),560)
def body():
    four('king-views-2.jpg','minotaur-king/body',KING,480)
    four('hero-views-2.jpg','minatour-hero/body',(353,807,1280,1787),440)
    four('shaman-views-2.jpg','horned-skull/body',(400,867,1347,1840),620)
KING=(373,820,1327,1813)
def machine():
    squares(figures(V+'../basilisk-options/body-views-2.jpg',{'left':(560,520),'front':(1360,560),'back':(1790,520)}),V+'basilisk/body',rows=False); mirror('basilisk/body','left','right')
    # the back is from the third sheet; there its horn tip touches the front, so the front's horn is painted out first
    im=Image.open(V+'cauldron-views-3.jpg').convert('RGB'); k=im.width/1500; d=ImageDraw.Draw(im)
    d.polygon([(x*k,y*k) for x,y in((0,0),(1012,0),(1012,185),(1017,235),(1024,330),(1024,860),(0,860))],fill='white'); im.save(V+'cauldron-back.png')
    f=figures(V+'cauldron-views-2.jpg',{'left':(360,600),'front':(1000,600)}); f.update(figures(V+'cauldron-back.png',{'back':(1650,600)}))
    squares(f,V+'titan-minotaur/body',rows=False); mirror('titan-minotaur/body','left','right')
    squares(figures(V+'wheel-views-1.jpg',{'front':(620,560),'left':(1640,560)}),V+'titan-minotaur/wheel'); mirror('titan-minotaur/wheel','front','back'); mirror('titan-minotaur/wheel','left','right')
def gear():
    for f,out,up,low in(('minotaur-flail','minotaur/flail',(400,280),(400,830)),('king-axe','minotaur-king/axe',(800,400),(800,950)),('hero-axe','minatour-hero/axe',(800,400),(800,920))):
        squares(figures(f'{V}{f}-1.jpg',{'front':up,'left':low}),V+out,rows=False)
        for n in('front','left'): p=f'{V}{out}/{n}.png'; middle(Image.open(p).rotate(90)).save(p)
        mirror(out,'front','back'); mirror(out,'left','right')
    squares(figures(V+'hero-standard-1.jpg',{'front':(545,900),'right':(983,900),'back':(1436,900)}),V+'minatour-hero/standard'); mirror('minatour-hero/standard','right','left')
    squares(figures(V+'shaman-staff-1.jpg',{'front':(549,615),'left':(1010,615),'back':(1448,615)}),V+'horned-skull/staff'); mirror('horned-skull/staff','left','right')
if __name__=='__main__': [globals()[a]() for a in sys.argv[1:] or('first','body','machine','gear')]
