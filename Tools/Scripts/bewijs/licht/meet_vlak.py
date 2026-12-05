# meet_vlak.py cfg.json: {bestand: [[naam, rect], ...]} -> gemiddelde sRGB, lineaire luminantie, R/B
import sys, json
from meet_patch import patch
from PIL import Image
for fn, rs in json.load(open(sys.argv[1])).items():
    im = Image.open(fn)
    for n, r in rs:
        s, Y, L, c = patch(im, r)
        print(f"{n:34s} sRGB {s.round()}  Y {Y:.3f}  R/B {L[0]/L[2]:.2f}  geclipt {c:.0%}")
