# Tools to cut a sheet of several figures into white 2048 squares (T630)
import os
import numpy as np
from PIL import Image,ImageChops,ImageDraw,ImageFilter
V=os.path.dirname(os.path.abspath(__file__))+'/'
def figures(path,seeds):
    """The figure under each seed (x,y on a picture 2000 wide), alone on white: name -> (picture, box)"""
    im=Image.open(path).convert('RGB'); k=im.width/2000
    q=im.resize((im.width//4,im.height//4)); s=ImageChops.darker(ImageChops.darker(*q.split()[:2]),q.split()[2]).point(lambda v:255 if v<226 else 0).filter(ImageFilter.MaxFilter(3)); r={}
    for n,(x,y) in seeds.items():
        t=s.copy(); p=(int(x*k/4),int(y*k/4)); assert t.getpixel(p)==255,(n,'seed on white'); ImageDraw.floodfill(t,p,128)
        m=t.point(lambda v:255 if v==128 else 0).filter(ImageFilter.MaxFilter(5)); b=[v*4 for v in m.getbbox()]
        r[n]=(Image.composite(im,Image.new('RGB',im.size,'white'),m.resize(im.size,Image.BILINEAR)),b)
    return r
def squares(figs,out,height=1785,width=1900,ground=1916,rows=True):
    """One scale and one ground line for all views of a body; each figure in the middle of its square"""
    os.makedirs(out,exist_ok=True); hs={n:b[3]-b[1] for n,(_,b) in figs.items()}; ws=[b[2]-b[0] for _,b in figs.values()]
    print({n:b for n,(_,b) in figs.items()}); z=min(height/max(hs.values()),width/max(ws)); g=ground if z*max(hs.values())>1500 else 1024+int(z*max(hs.values())/2)
    for n,(im,b) in figs.items():
        c=im.crop(b); f=z*max(hs.values())/hs[n] if rows else z; c=c.resize((round(c.width*f),round(c.height*f)),Image.LANCZOS)
        o=Image.new('RGB',(2048,2048),'white'); o.paste(c,((2048-c.width)//2,g-c.height)); o.save(f'{out}/{n}.png')
def reach(d,u0=300,names=('front','back')):
    """The same arm length in front and back: outside the shoulder each arm is scaled along itself to the mean reach"""
    A={}
    for n in names:
        a=np.asarray(Image.open(f'{V}{d}/{n}.png').convert('RGB'),float); on=lambda y0,y1:np.where((a.min(2)<225)[y0:y1].any(0))[0]
        h=on(150,380); cx=int((h[0]+h[-1])/2); w=on(380,900); A[n]=(a,cx,{-1:cx-w[0],1:w[-1]-cx})
    to=int(np.mean([v for _,_,h in A.values() for v in h.values()])); print(d,'reach',{n:(c,h) for n,(_,c,h) in A.items()},'->',to)
    for n,(a,cx,h) in A.items():
        x=np.arange(2048)-cx; src=x.astype(float)
        for g in(-1,1): o=x*g>u0; src[o]=g*(u0+(x[o]*g-u0)*(h[g]-u0)/(to-u0))
        src=(src+cx).clip(0,2046); i=src.astype(int); w=(src-i)[None,:,None]; Image.fromarray((a[:,i]*(1-w)+a[:,i+1]*w).round().astype('uint8')).save(f'{V}{d}/{n}.png')
