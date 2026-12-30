# Layout guides made of approved views: four T-poses of the Barbarian, and left, front and back of the Knight's horse
import os
from PIL import Image
A=os.path.expanduser('~/Projects/warlords/content/art/'); R=os.path.expanduser('~/Projects/warlords-media/barbarians-concepts/refs/')
def guide(src,names,H,out):
    ims=[]
    for n in names:
        im=Image.open(A+src+n+'.png').convert('RGB'); b=im.convert('L').point(lambda v:255*(v<235)).getbbox(); c=im.crop(b); ims.append(c.resize((round(c.width*H/c.height),H),Image.LANCZOS))
    g=(3840-sum(i.width for i in ims))//(len(ims)+1); o=Image.new('RGB',(3840,2160),'white'); x=g
    for i in ims: o.paste(i,(x,(2160-H)//2)); x+=i.width+g
    o.save(R+out,quality=93); print(out,g)
guide('barbarians/barbarian/views/body/v001/',('front','left','back','right'),1290,'guide-man.jpg')
guide('humans/knight/views/horse/v001/',('left','front','back'),1720,'guide-horse.jpg')
