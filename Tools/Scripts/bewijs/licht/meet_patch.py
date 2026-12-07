# meet_patch.py: vergelijkt zon- en schaduwvlakken (genormaliseerde rechthoeken) op foto's; lineaire luminantie + sRGB-gemiddelde
import sys, json
import numpy as np
from PIL import Image
def lin(a): a=a/255.0; return np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4)
def pixels(im,r):
    # r = rechthoek [x0,y0,x1,y1] (0-1) of een lijst rechthoeken (pixels samen; oordeel v06: pijlers links en rechts)
    W,H=im.size
    if isinstance(r[0],list): return np.concatenate([pixels(im,q) for q in r])
    return np.asarray(im.crop((int(r[0]*W),int(r[1]*H),int(r[2]*W),int(r[3]*H))).convert('RGB'),dtype=np.float64).reshape(-1,3)
def patch(im,r):
    a=pixels(im,r)
    L=lin(a); Y=L@[0.2126,0.7152,0.0722]
    return a.mean(0), Y.mean(), L.mean(0), (a>=250).any(1).mean()
def meet(fn, pairs):
    im=Image.open(fn); out=[]
    for name,sun,sh in pairs:
        s=patch(im,sun); d=patch(im,sh)
        out.append((name, s[0].round(), d[0].round(), d[1]/s[1], (d[2][0]/d[2][2])/(s[2][0]/s[2][2]), s[3]))
        print(f"{name:28s} zon {s[0].round()} schaduw {d[0].round()}  lin-ratio {d[1]/s[1]:.2f}  sRGB-luma-ratio {(d[0]@[.2126,.7152,.0722])/(s[0]@[.2126,.7152,.0722]):.2f}  schaduw R/B t.o.v. zon {out[-1][4]:.2f}  geclipt {s[3]:.0%}")
    return out
if __name__=='__main__':
    cfg=json.load(open(sys.argv[1]))
    for fn,pairs in cfg.items(): meet(fn,pairs)
