# contrast.py cfg.json: variatiecoefficient (std/gemiddelde) van de lineaire luminantie per vlak (textuurcontrast)
import sys, json
import numpy as np
from PIL import Image
from meet_patch import lin
for fn, rs in json.load(open(sys.argv[1])).items():
    im = Image.open(fn).convert('RGB'); W, H = im.size
    for n, r in rs:
        a = np.asarray(im.crop((int(r[0]*W), int(r[1]*H), int(r[2]*W), int(r[3]*H))), dtype=float).reshape(-1, 3)
        Y = lin(a) @ [0.2126, 0.7152, 0.0722]
        print(f"{n:30s} contrast {Y.std()/Y.mean():.2f}")
