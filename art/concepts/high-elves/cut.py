#!/usr/bin/env python3
"""Cuts the drawn sheets of the High Elves into the files of the Hub (T632). The drawings are in ~/Projects/warlords-media/high-elves-concepts/.
cut.py concept <unit>   sheet.png, character-front.png and in-game.png
cut.py views <unit> <drawing> <set> <name,name,...>   the figures of a drawing, found by themselves in reading order; '-' skips one.
Output: hub/<unit>/<set>/. Figures of one set keep one scale and one ground line."""
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
M=os.path.expanduser('~/Projects/warlords-media/high-elves-concepts/')
def mask(im,step=4,grow=5,white=236):
    g=im.resize((im.width//step,im.height//step)).convert('L').point(lambda v:255 if v<white else 0).filter(ImageFilter.MaxFilter(grow))
    return np.array(g)>0
def load(p):   # some drawings come with a transparent background, dark under it
    im=Image.open(p)
    if im.mode in ('RGBA','LA','P'): im=im.convert('RGBA'); im=Image.alpha_composite(Image.new('RGBA',im.size,'white'),im)
    return im.convert('RGB')
def label(m):
    """Connected areas by union of runs: [(size, x0, y0, x1, y1, id)], id map"""
    h,w=m.shape; ids=np.zeros((h,w),int); parent=[0]
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
        return a
    prev=[]
    for y in range(h):
        d=np.diff(np.concatenate(([0],m[y].astype(int),[0]))); runs=[]
        for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]):
            n=0
            for pa,pb,pi in prev:
                if pa<=b and a<=pb:
                    r=find(pi)
                    if n and find(n)!=r: parent[max(find(n),r)]=min(find(n),r)
                    n=find(r)
            if not n: n=len(parent); parent.append(n)
            ids[y,a:b]=n; runs.append((a,b,n))
        prev=runs
    look=np.array([find(i) for i in range(len(parent))]); ids=look[ids]; out=[]
    for i in np.unique(ids[ids>0]):
        ys,xs=np.where(ids==i); out.append((len(ys),xs.min(),ys.min(),xs.max()+1,ys.max()+1,i))
    return out,ids
def solid(k):   # a white animal: pale spots inside the outline are coat, not background
    f=Image.fromarray(np.pad(k,1).astype('uint8')*255).copy(); ImageDraw.floodfill(f,(0,0),128); return (np.array(f)!=128)[1:-1,1:-1]
def figures(path,count,fill=False):
    im=load(path)
    for grow,white in ((5,236),(1,236),(1,215),(1,190)):   # figures that nearly touch come apart without the growing
        areas,ids=label(mask(im,4,grow,white)); areas.sort(reverse=True); big=areas[:count]
        if len(big)==count and big[-1][0]>=big[0][0]*0.25: break
    if len(big)<count or big[-1][0]<big[0][0]*0.01: sys.exit(f'{path}: found {[a[0] for a in areas[:count+2]]}, wanted {count}')
    groups=[[b] for b in big]
    for a in areas[count:]:   # small loose pieces belong to the figure whose box holds them
        if a[0]<12: continue
        for g in groups:
            b=g[0]
            if b[1]-6<=(a[1]+a[3])/2<=b[3]+6 and b[2]-6<=(a[2]+a[4])/2<=b[4]+6: g.append(a); break
    rows=[]
    for g in sorted(groups,key=lambda g:(g[0][2]+g[0][4])/2):
        c=(g[0][2]+g[0][4])/2
        if rows and rows[-1][0][0][2]<=c<=rows[-1][0][0][4]: rows[-1].append(g)
        else: rows.append([g])
    r=[]
    for row in rows:
        for g in sorted(row,key=lambda g:g[0][1]):
            k=np.isin(ids,[a[5] for a in g])
            if fill: k=solid(k)
            m=Image.fromarray((k*255).astype('uint8')).resize(im.size,Image.BILINEAR)
            box=[min(a[1] for a in g)*4,min(a[2] for a in g)*4,max(a[3] for a in g)*4,max(a[4] for a in g)*4]
            r.append((Image.composite(im,Image.new('RGB',im.size,'white'),m).crop(box),box))
    return r
def square(c,z,ground):
    c=c.resize((max(1,round(c.width*z)),max(1,round(c.height*z))),Image.LANCZOS); o=Image.new('RGB',(2048,2048),'white'); o.paste(c,((2048-c.width)//2,ground-c.height)); return o
if __name__=='__main__':
    kind,u=sys.argv[1:3]; d=f'{M}hub/{u}'
    if kind=='concept':
        os.makedirs(d+'/concept',exist_ok=True); p=f'{M}{u}-sheet.jpg'; load(p).resize((2560,1460),Image.LANCZOS).save(d+'/concept/sheet.png')
        c,_=sorted(figures(p,3,u=='unicorn'),key=lambda f:f[1][0])[0]; z=1880/max(c.size); square(c,z,1024+round(c.height*z/2)).save(d+'/concept/character-front.png')
        for n in ('battle','in-game'):
            q=f'{M}{u}-{n}.jpg'
            if os.path.exists(q): load(q).resize((1672,954),Image.LANCZOS).save(d+'/concept/in-game.png')
    else:
        drawing,out,names=sys.argv[3:6]; names=names.split(','); f=figures(M+drawing,len(names),u=='unicorn' and out=='body'); keep=[(n,c) for n,(c,_) in zip(names,f) if n!='-']
        even=len({'front','back'}&set(names))==2 and 'top' not in names and out!='gear'
        z=min(1785/max(c.height for _,c in keep),1900/max(c.width for _,c in keep)); H=max(c.height for _,c in keep); g=1916 if z*H>1500 else 1024+round(z*H/2)
        os.makedirs(f'{d}/{out}',exist_ok=True)
        for n,c in keep: square(c,z,g).save(f'{d}/{out}/{n}.png')
        print(u,out,{n:c.size for n,c in keep},'heights even' if not even or max(c.height for _,c in keep)<1.03*min(c.height for _,c in keep) else 'HEIGHTS DIFFER')
