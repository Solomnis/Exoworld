# hue.py cfg.json: tint (hue), verzadiging (HSV van het gemiddelde sRGB) per vlak
import sys, json, colorsys
from PIL import Image
from meet_patch import patch
for fn, rs in json.load(open(sys.argv[1])).items():
    im = Image.open(fn)
    for n, r in rs:
        s, Y, L, c = patch(im, r); h, sat, v = colorsys.rgb_to_hsv(*(s / 255))
        print(f"{n:30s} sRGB {s.round()} tint {h*360:5.1f} verz {sat:.2f} helder {v:.2f}")
