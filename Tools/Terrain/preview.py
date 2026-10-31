"""Reliëfkaart (hillshade + kleur op hoogte) van een AHN-GeoTIFF, met een raster om de km (RD)."""
import sys, numpy as np, tifffile
from PIL import Image, ImageDraw
src, out, x0, y1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])  # linksboven in RD
res = float(sys.argv[5]) if len(sys.argv) > 5 else 5.0
a = tifffile.imread(src).astype('f8')
nod = ~((a > -50) & (a < 200))
a[nod] = np.nan
fill = np.where(nod, np.nanmedian(a), a)
gy, gx = np.gradient(fill, res)
shade = np.clip((-gx * 0.7 + gy * 0.7) / np.sqrt(gx**2 + gy**2 + 1) * 0.5 + 0.6, 0, 1)
h = np.clip((fill - 0) / 30.0, 0, 1)
rgb = np.stack([0.35 + 0.6*h, 0.55 + 0.25*h, 0.35 + 0.1*h], -1) * shade[..., None]
rgb[nod] = [0.2, 0.3, 0.6]
img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype('u1'))
d = ImageDraw.Draw(img)
for k in range(0, int(a.shape[1]*res)+1, 1000):
    d.line([(k/res, 0), (k/res, a.shape[0])], fill=(255, 255, 255))
    d.text((k/res+3, 3), str(int(x0+k)), fill=(255, 255, 0))
for k in range(0, int(a.shape[0]*res)+1, 1000):
    d.line([(0, k/res), (a.shape[1], k/res)], fill=(255, 255, 255))
    d.text((3, k/res+3), str(int(y1-k)), fill=(255, 255, 0))
img.save(out)
