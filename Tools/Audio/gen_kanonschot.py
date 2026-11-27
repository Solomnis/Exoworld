"""Synthetisch kanonschot (2026-11-27, feedback 2 "ik kan het cannon niet gebruiken"): er was geen schotgeluid in het
project. Knal (ruis met snelle aanzet), laag gedreun (dalende sinus 55->30 Hz) en nagalm (gefilterde ruis, ~3 s), mono
44,1 kHz 16 bit. Uitvoer: Art/Export/Audio/SW_Kanonschot.wav (niet in git; reproduceerbaar met dit script).
Import in Unreal: Tools/Unreal/setup_cannons.py (zet de bussen ook neer).

Gebruik:  python Tools/Audio/gen_kanonschot.py
"""
import wave
from pathlib import Path

import numpy as np

SR = 44100
DUR = 3.6
OUT = Path(__file__).resolve().parents[2] / "Art/Export/Audio/SW_Kanonschot.wav"

rng = np.random.default_rng(1535)
t = np.arange(int(SR * DUR)) / SR


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


noise = rng.standard_normal(t.size)
# knal: breedband, 2 ms aanzet, ~60 ms verval
crack = noise * np.minimum(t / 0.002, 1.0) * np.exp(-t / 0.06)
# gedreun: dalende sinus met verval 0,5 s
freq = 30 + 25 * np.exp(-t / 0.25)
boom = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t / 0.5) * np.minimum(t / 0.004, 1.0)
# rommel/nagalm: laagdoorlaat-ruis, langzaam verval (echo tegen de muren)
rumble = lowpass(noise, 180.0) * np.exp(-t / 1.1) * np.minimum(t / 0.03, 1.0)
echo = np.zeros_like(t)
d = int(0.21 * SR)                                   # één echo van de stadsmuur ~35 m verderop
echo[d:] = 0.35 * lowpass(crack, 900.0)[:-d]
sig = 0.55 * lowpass(crack, 3500.0) + 0.9 * boom + 2.2 * rumble + echo
sig /= np.max(np.abs(sig)) * 1.05
fade = np.ones_like(t)
fade[-int(0.3 * SR):] = np.linspace(1, 0, int(0.3 * SR))
pcm = (sig * fade * 32767).astype("<i2")

OUT.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(OUT), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"[EW] kanonschot -> {OUT} ({DUR} s)")
