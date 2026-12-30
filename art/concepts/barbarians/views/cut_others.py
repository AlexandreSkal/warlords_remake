# Views of the other units, from their sheets (T630). Squares in <unit>/<piece>/
from sheets import *
from PIL import ImageOps
def mirror(d,a='left',b='right'): ImageOps.mirror(Image.open(f'{V}{d}/{a}.png')).save(f'{V}{d}/{b}.png')
def bodies():
    squares(figures(V+'thrall-views.jpg',{'front':(363,416),'left':(879,416),'back':(1360,416),'right':(1881,416)}),V+'thrall/body')
    squares(figures(V+'rider-views.jpg',{'front':(370,393),'left':(840,393),'back':(1337,393),'right':(1833,393)}),V+'rider/body'); reach('thrall/body',360); reach('rider/body')
def beasts():
    squares(figures(V+'rider-horse.jpg',{'left':(352,475),'front':(1305,528),'back':(1671,457)}),V+'rider/horse')
    squares(figures(V+'titan-horse.jpg',{'left':(352,473),'front':(1310,473),'back':(1689,438)}),V+'titan-barbarian/horse'); mirror('titan-barbarian/horse')
    squares(figures(V+'dog-views.jpg',{'left':(528,389),'front':(1293,389),'back':(1768,422)}),V+'war-dog/body',rows=False); mirror('war-dog/body')
    squares(figures(V+'titan-wing.jpg',{'front':(528,211),'back':(528,739)}),V+'titan-barbarian/wing'); mirror('titan-barbarian/wing','back','back')  # seen from behind the root is on the other side
def titan():
    """The first sheet is the sharp one, but there the hand of the front lies over the chest of the left profile. The hand is cut out along
    its outline; the chest under it comes from the second sheet, where the figures stand apart and are smaller."""
    im=Image.open(V+'titan-views.jpg').convert('RGB'); two=Image.open(V+'titan-views-2.jpg').convert('RGB'); z=1880/1284
    hand=[(1420+x/2,720+y/2) for x,y in [(298,741),(345,751),(395,763),(418,769),(404,786),(345,796),(298,799)]]
    m=Image.new('L',im.size,0); d=ImageDraw.Draw(m); d.rectangle((0,0,1480,im.height),fill=255); d.rectangle((1480,1060,1545,1145),fill=255); d.rectangle((1545,1060,1570,1122),fill=255); d.polygon(hand,fill=255); m=m.filter(ImageFilter.GaussianBlur(1))
    Image.composite(im,Image.new('RGB',im.size,'white'),m).save(V+'titan-a.png')
    x0,y0=1888-1840*z,2484-1852*z; big=two.resize((round(two.width*z),round(two.height*z)),Image.LANCZOS); lay=Image.new('RGB',im.size,'white'); lay.paste(big,(round(x0),round(y0)))
    p=Image.new('L',im.size,0); ImageDraw.Draw(p).polygon([(1420+x/2,720+y/2) for x,y in [(0,650),(300,690),(420,735),(434,770),(424,800),(300,840),(0,900)]],fill=255)
    im.paste(lay,(0,0),p.filter(ImageFilter.GaussianBlur(3))); ImageDraw.Draw(im).rectangle((0,0,1500,im.height),fill='white'); im.save(V+'titan-b.png')
    f=figures(V+'titan-a.png',{'front':(390,560)}); f.update(figures(V+'titan-b.png',{'left':(830,600),'back':(1300,560),'right':(1830,560)}))
    squares(f,V+'titan-barbarian/body'); reach('titan-barbarian/body',names=('front','back'))
def late():
    gear(V+'titan-spear-2.jpg','titan-barbarian/spear',(800,390),(800,775))
    squares(figures(V+'rider-horse-right-2.jpg',{'right':(700,650)}),V+'rider/horse')
def neck():
    """Right side of the Rider's horse: the new drawing came out a little flat, so it gets the box of the left side; a red tint on the saddle goes back to brown"""
    d=V+'rider/horse/'; box=lambda i:i.convert('L').point(lambda v:255*(v<220)).getbbox()
    A=box(ImageOps.mirror(Image.open(d+'left.png').convert('RGB'))); n=Image.open(d+'right.png').convert('RGB')
    o=Image.new('RGB',n.size,'white'); o.paste(n.crop(box(n)).resize((A[2]-A[0],A[3]-A[1]),Image.LANCZOS),A[:2])
    x=np.asarray(o,float).copy(); p=x[480:900,600:1000]; r=p[...,0]/np.maximum(p[...,1],1); w=np.asarray(Image.fromarray((255*((r-1.45)/.25).clip(0,1)).astype('uint8')).filter(ImageFilter.GaussianBlur(5)),float)[...,None]/255
    l=(p@[.3,.59,.11])[...,None]; p[:]=p*(1-w)+l*np.array([1.27,.94,.72])*w; Image.fromarray(x.clip(0,255).astype('uint8')).save(d+'right.png')
def gear(path,out,up,low):
    """A long piece in two rows, upright as the other gear: front, left; back and right are mirrored"""
    squares(figures(path,{'front':up,'left':low}),V+out,rows=False)
    for n in('front','left'): p=f'{V}{out}/{n}.png'; Image.open(p).rotate(90).save(p)
    mirror(out,'front','back'); mirror(out,'left','right')
def pieces():
    gear(V+'axe-side.jpg','reaver/axe',(800,340),(800,853)); gear(V+'rider-spear.jpg','rider/spear',(800,384),(800,751))
if __name__=='__main__':
    import sys; [globals()[a]() for a in sys.argv[1:]]
