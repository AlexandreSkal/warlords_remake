"""Front view of the Scorpion with four rows of SIX bolts (T664): the drawing has seven columns, and no prompt changed that.
The middle column goes, cut along the seams of its plank; the planks beside it are widened to fill the rack. six-columns.py <front.png> <out.png>"""
import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); y0,y1=900,1278; a,b,c,d=790,992,1077,1251
w=d-a; l=round(w*(b-a)/((b-a)+(d-c)))
im2=im.copy(); im2.paste(im.crop((a,y0,b,y1)).resize((l,y1-y0),Image.LANCZOS),(a,y0)); im2.paste(im.crop((c,y0,d,y1)).resize((w-l,y1-y0),Image.LANCZOS),(a+l,y0)); im2.save(sys.argv[2])
