# Four figures of the turnaround sheet -> white squares 2048 on one height and one ground line; left.png is the right profile mirrored
import os
from PIL import Image,ImageDraw,ImageFilter
import math
def arc(c,r,a,b):  # one brush stroke round the arm, as a curve of four points, angles in degrees
    a,b=math.radians(a),math.radians(b); k=4/3*math.tan((b-a)/4)*r; p=lambda t:(c[0]+r*math.cos(t),c[1]+r*math.sin(t)); q,w=p(a),p(b)
    return (q,(q[0]-k*math.sin(a),q[1]+k*math.cos(a)),(w[0]+k*math.sin(b),w[1]-k*math.cos(b)),w)
STROKES=[(arc((286,107),87,-128,-22),12),(arc((277,114),74,-136,-6),13),(arc((267,121),61,-132,6),11)]
M=os.path.dirname(os.path.abspath(__file__)); im=Image.open(M+'/reaver-views.jpg').convert('RGB'); k=im.width/2000
# Eyes of the front: the new ones looked like dark glasses, those of the approved sheet fit in the same place
e=Image.open(M+'/../reaver-sheet-4.jpg').convert('RGB').crop((835,535,985,593)); em=Image.new('L',e.size,0); ImageDraw.Draw(em).rounded_rectangle((8,7,141,50),14,fill=255); im.paste(e,(831,533),em.filter(ImageFilter.GaussianBlur(3)))
s=im.resize((im.width//4,im.height//4)).convert('L').point(lambda v:255 if v<232 else 0).filter(ImageFilter.MaxFilter(3))
s.paste(0,(int(846*k/4),0,int(850*k/4),s.height))  # the finger tips of the front touch the left profile, which is not used
s.paste(0,(int(842*k/4),int(412*k/4),int(850*k/4),s.height))
B={}
for i,(n,p) in enumerate({'front':(440,480),'back':(1358,540),'right':(1830,450)}.items()):
    t=s.copy(); ImageDraw.floodfill(t,(int(p[0]*k/4),int(p[1]*k/4)),128); m=t.point(lambda v:255 if v==128 else 0)
    # holes inside the figure stay as drawn: only what is outside goes white
    m=m.filter(ImageFilter.MaxFilter(5)); B[n]=(m,m.getbbox()); print(n,[v*4 for v in m.getbbox()])
top=min(b[1] for _,b in B.values())*4; bot=max(b[3] for _,b in B.values())*4; w=max(b[2]-b[0] for _,b in B.values())*4
z=min(1785/(bot-top),1860/w); print('scale',z)
for n,(m,b) in B.items():
    c=Image.composite(im,Image.new('RGB',im.size,'white'),m.resize(im.size,Image.BILINEAR)).crop((b[0]*4,top,b[2]*4,bot))
    c=c.resize((round(c.width*z),round(c.height*z)),Image.LANCZOS); o=Image.new('RGB',(2048,2048),'white'); o.paste(c,((2048-c.width)//2,1916-c.height)); o.save(f'{M}/{n}.png')

# Left profile: the right one mirrored (the drawn one had its arm hanging), with the three strokes of the left upper arm painted on
import random,math
import numpy as np
L=Image.open(M+'/right.png').transpose(Image.FLIP_LEFT_RIGHT); random.seed(4); q=4; X0,Y0=OFF=(L.width//2-240,470)
mk=Image.new('L',(480*q,420*q),0); d=ImageDraw.Draw(mk)
for pts,w in STROKES:
    n=60; up=[];dn=[]
    for i in range(n+1):
        t=i/n; u=1-t; a,b,c,e=pts
        x=u**3*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t**3*e[0]; y=u**3*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t**3*e[1]
        dx=3*u*u*(b[0]-a[0])+6*u*t*(c[0]-b[0])+3*t*t*(e[0]-c[0]); dy=3*u*u*(b[1]-a[1])+6*u*t*(c[1]-b[1])+3*t*t*(e[1]-c[1]); l=math.hypot(dx,dy)
        h=w/2*min(1,.45+3*min(t,u)); r=lambda:random.uniform(-.8,.8)
        up.append(((x-dy/l*(h+r()))*q,(y+dx/l*(h+r()))*q)); dn.append(((x+dy/l*(h+r()))*q,(y-dx/l*(h+r()))*q))
    d.polygon(up+dn[::-1],fill=235)
mk=np.asarray(mk.resize((480,420),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)),float)[...,None]/255
A=np.asarray(L,float).copy(); R=A[Y0:Y0+420,X0:X0+480]; lum=R@[.3,.59,.11]
blue=np.array([56,80,130.])*np.clip(lum/125,.35,1.5)[...,None]
A[Y0:Y0+420,X0:X0+480]=R*(1-mk)+blue*mk; Image.fromarray(A.clip(0,255).astype('uint8')).save(M+'/left.png')
# Arms of front and back drawn with different lengths: each arm is scaled along itself, outside the shoulder, to the same reach
def reach(n,cx,u0=300,to=815):
    a=np.asarray(Image.open(f'{M}/{n}.png').convert('RGB'),float); on=np.where((a.min(2)<225)[300:900].any(0))[0]; h={-1:cx-on[0],1:on[-1]-cx}; print(n,'reach',h)
    x=np.arange(2048)-cx; src=x.astype(float)
    for sg in(-1,1):
        f=(to-u0)/(h[sg]-u0); o=x*sg>u0; src[o]=sg*(u0+(x[o]*sg-u0)/f)
    src=(src+cx).clip(0,2046); i=src.astype(int); w=(src-i)[None,:,None]; r=a[:,i]*(1-w)+a[:,i+1]*w; r[:,cx+to+2:]=255; r[:,:cx-to-2]=255; Image.fromarray(r.round().astype('uint8')).save(f'{M}/{n}.png')
reach('front',1049); reach('back',1008)
