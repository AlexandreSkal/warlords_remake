# From the big drawings to the files of the Hub: sheet 2560 wide, battle 1672 wide, and the first view alone on a white square
import os; from PIL import Image,ImageDraw,ImageFilter
M=os.path.dirname(os.path.abspath(__file__))
seed={'thrall':(330,340),'reaver':(340,500),'rider':(250,600),'war-dog':(400,400),'titan-barbarian':(220,600)}  # a point on the first view, on a picture 1800 wide
pick={'thrall':'','reaver':'-3','rider':'','war-dog':'-2','titan-barbarian':'-3'}
for u,v in pick.items():
    im=Image.open(f'{M}/{u}-sheet{v}.jpg').convert('RGB'); d=f'{M}/hub/{u}'; os.makedirs(d,exist_ok=True)
    im.resize((2560,1460),Image.LANCZOS).save(d+'/sheet.png')
    s=im.resize((im.width//4,im.height//4)).convert('L').point(lambda v:255 if v<232 else 0).filter(ImageFilter.MaxFilter(5))
    x,y=seed[u]; ImageDraw.floodfill(s,(x*s.width//1800,y*s.height//1027),128); keep=s.point(lambda v:255 if v==128 else 0).filter(ImageFilter.MaxFilter(5)); x0,y0,x1,y1=keep.getbbox()
    mask=keep.resize(im.size,Image.BILINEAR)
    c=Image.composite(im,Image.new('RGB',im.size,'white'),mask).crop((x0*4,y0*4,x1*4,y1*4))
    k=1880/max(c.size); c=c.resize((round(c.width*k),round(c.height*k)),Image.LANCZOS); o=Image.new('RGB',(2048,2048),'white'); o.paste(c,((2048-c.width)//2,(2048-c.height)//2)); o.save(d+'/character-front.png')
    p=next((p for p in (f'{M}/{u}-battle-2.jpg',f'{M}/{u}-battle.jpg') if os.path.exists(p)),None)
    if p: Image.open(p).convert('RGB').resize((1672,954),Image.LANCZOS).save(d+'/in-game.png')
    print(u,(x0,y0,x1,y1))
