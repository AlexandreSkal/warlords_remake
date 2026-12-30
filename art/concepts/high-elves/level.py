#!/usr/bin/env python3
"""Brings front and back of an animal to the size of its side views (T694): the sheet draws them a little larger, and Tripo wants one size.
level.py <folder with front, back, left, right.png> <height of front from head to feet / height of the side from head to feet, 0: measured>
The head tops are put on one line; what hangs lower at the back, as a tail toward the camera, does not count."""
import sys
import numpy as np
from PIL import Image
d,k=sys.argv[1],float(sys.argv[2])
def box(im): m=np.asarray(im.convert('L'))<238; y=np.where(m.any(1))[0]; x=np.where(m.any(0))[0]; return x[0],y[0],x[-1]+1,y[-1]+1
I={n:Image.open(f'{d}/{n}.png').convert('RGB') for n in ('front','back','left','right')}; B={n:box(i) for n,i in I.items()}
side=B['left'][3]-B['left'][1]; k=k or (B['front'][3]-B['front'][1])/side
for n in ('front','back'):
    c=I[n].crop(B[n]); c=c.resize((round(c.width/k),round(c.height/k)),Image.LANCZOS); o=Image.new('RGB',I[n].size,'white'); o.paste(c,((o.width-c.width)//2,B['left'][1])); o.save(f'{d}/{n}.png')
for n in ('left','right'):
    c=I[n].crop(B[n]); o=Image.new('RGB',I[n].size,'white'); o.paste(c,((o.width-c.width)//2,B['left'][1])); o.save(f'{d}/{n}.png')
print(d.split('/')[-2],'front was',round(k,3))
