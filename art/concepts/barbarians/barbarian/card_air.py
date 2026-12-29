# gives air above the spear: 170 px of painted sky on top, the end of the stone tip drawn on
import sys; from PIL import Image, ImageDraw, ImageFilter; import numpy as np
im=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(im).astype(float); H=170; n=56
row=a[:n].copy(); r=row[0]; warm=(r[:,0]>r[:,2])   # stone is warmer than sky
xs=np.where(warm[:1400])[0]; x0,x1=xs.min(),xs.max(); print('tip at the edge',x0,x1)
w=x1-x0+140; s=x0-70; row[:,s:s+w]=a[:n,s-w-20:s-20]
strip=np.concatenate([row[::-1] if i%2==0 else row for i in range(4)][::-1])[-H:]
soft=np.asarray(Image.fromarray(strip.astype('uint8')).filter(ImageFilter.GaussianBlur(5))).astype(float); strip=(strip+soft)/2
out=Image.fromarray(np.concatenate([strip,a])[:4096].astype('uint8'))
k=4; L=int((x1-x0)*1.5); box=(x0-40,H-L-20,x1+40,H+6); c=out.crop(box); big=c.resize((c.width*k,c.height*k)); d=ImageDraw.Draw(big)
f=lambda x,y:((x-box[0])*k,(y-box[1])*k); m=x0+(x1-x0)*.45; ap=f(m+2,H-L)
lc=tuple(int(v) for v in np.median(a[2:14,x0+3:int(m)-2],axis=(0,1))); rc=tuple(int(v) for v in np.median(a[2:14,int(m)+3:x1-2],axis=(0,1)))
d.polygon([f(x0,H+2),ap,f(m,H+2)],fill=lc); d.polygon([f(m,H+2),ap,f(x1,H+2)],fill=rc)
out.paste(big.resize(c.size,Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2)),box[:2]); out.save(sys.argv[2],quality=95)
