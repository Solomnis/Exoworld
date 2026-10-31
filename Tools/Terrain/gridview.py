"""Luchtfoto + reliëf met een 100 m-raster (RD-labels) voor een uitsnede; om coördinaten af te lezen."""
import sys, numpy as np, tifffile
from PIL import Image, ImageDraw
dtm, foto, out = sys.argv[1], sys.argv[2], sys.argv[3]
X0, Y1 = 200000, 499732          # linksboven van de rasters (RD)
cx0, cy0, cx1, cy1 = map(int, sys.argv[4:8])   # uitsnede in RD: xmin ymin xmax ymax
scale = float(sys.argv[8]) if len(sys.argv) > 8 else 0.5
a = tifffile.imread(dtm).astype('f8'); nod = ~((a > -50) & (a < 200)); a[nod] = np.nanmedian(a[~nod])
gy, gx = np.gradient(a); shade = np.clip((-gx*0.7+gy*0.7)/np.sqrt(gx**2+gy**2+1)*0.6+0.6, 0.2, 1.2)
img = np.asarray(Image.open(foto).convert('RGB')).astype('f8') * shade[..., None]
img[nod] = img[nod]*0.5 + np.array([0, 0, 120])
c = (slice(Y1-cy1, Y1-cy0), slice(cx0-X0, cx1-X0))
im = Image.fromarray(np.clip(img[c], 0, 255).astype('u1'))
im = im.resize((int(im.width*scale), int(im.height*scale)))
d = ImageDraw.Draw(im)
for x in range((cx0//100)*100, cx1+1, 100):
    if x < cx0: continue
    px = (x-cx0)*scale; d.line([(px,0),(px,im.height)], fill=(255,255,0) if x%500==0 else (255,255,255), width=1)
    d.text((px+2, 2), str(x), fill=(255,255,0))
for y in range((cy0//100)*100, cy1+1, 100):
    if y < cy0: continue
    py = (cy1-y)*scale; d.line([(0,py),(im.width,py)], fill=(255,255,0) if y%500==0 else (255,255,255), width=1)
    d.text((2, py+2), str(y), fill=(255,255,0))
im.save(out)
