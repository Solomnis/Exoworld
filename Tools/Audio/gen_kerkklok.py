"""Synthetische kerkklok (2026-12-01, blok 1.4 d): een slag van een middelgrote klok, zelf berekend (geen opname van een
bestaande kerk). Klokdeeltonen ten opzichte van de prime: hum 0,5, prime 1, tierce 1,2 (kleine terts), quint 1,5,
nominaal 2, en hogere, licht onharmonische tonen. Elke deeltoon is een paar met een klein toonverschil (zweving), lage
tonen klinken langer na. Daarbij een korte tik van de klepel. Mono 44,1 kHz 16 bit, ~7 s.
Uitvoer: Art/Export/Audio/SW_Kerkklok.wav (niet in git; reproduceerbaar). Import en gebruik: Tools/Unreal/setup_church_bell.py,
UEWChurchBellSubsystem. Toonhoogte en klank zijn ❓ (gebruiker luistert).

Gebruik:  python Tools/Audio/gen_kerkklok.py [prime_hz=196]
"""
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
DUR = 7.0
PRIME = float(sys.argv[1]) if len(sys.argv) > 1 else 196.0      # ~G3: een dorpsklok, geen grote stadsklok
OUT = Path(__file__).resolve().parents[2] / "Art/Export/Audio/SW_Kerkklok.wav"

rng = np.random.default_rng(1535)
t = np.arange(int(SR * DUR)) / SR
# (verhouding, sterkte, uitklinktijd in s tot 1/e, zweving in Hz)
PARTIALS = [
    (0.50, 0.45, 3.2, 0.35),     # hum
    (1.00, 0.55, 2.0, 0.6),      # prime (slagtoon-steun)
    (1.19, 0.50, 1.7, 0.5),      # tierce, iets onder 1,2
    (1.50, 0.22, 1.1, 0.8),      # quint
    (2.00, 1.00, 1.3, 0.9),      # nominaal: bepaalt wat je hoort
    (2.51, 0.30, 0.8, 1.1),
    (2.66, 0.22, 0.7, 1.3),
    (3.01, 0.26, 0.55, 1.5),
    (4.03, 0.14, 0.35, 2.0),
    (5.08, 0.08, 0.22, 2.5),
    (6.20, 0.05, 0.15, 3.0),
]

y = np.zeros_like(t)
for ratio, amp, tau, beat in PARTIALS:
    f = PRIME * ratio
    if f > SR / 2 - 500:
        continue
    ph1, ph2 = rng.uniform(0, 2 * np.pi, 2)
    env = np.exp(-t / tau)
    # aanzet 2 ms; hoge tonen iets sneller
    env *= np.minimum(1.0, t / 0.002)
    y += amp * env * (0.6 * np.sin(2 * np.pi * f * t + ph1) + 0.4 * np.sin(2 * np.pi * (f + beat) * t + ph2))

# klepeltik: kort, gefilterd ruisje
n = rng.standard_normal(len(t))
k = np.exp(-t / 0.006) * n
k = np.convolve(k, np.ones(6) / 6, mode="same")
y += 0.35 * k

y *= np.minimum(1.0, (DUR - t) / 0.4)          # zacht einde
y /= np.max(np.abs(y)) * 1.12
pcm = (y * 32767).astype(np.int16)
OUT.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(OUT), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"{OUT} ({DUR} s, prime {PRIME:.0f} Hz, nominaal {PRIME * 2:.0f} Hz)")
