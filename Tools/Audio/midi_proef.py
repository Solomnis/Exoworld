"""Route B (V10, 2026-12-02): brief A (thema Hamani / karavaanland overdag) als eigen MIDI-compositie, gespeeld met
opnames van echte instrumenten. Brief: docs/design/muziek/BRIEF_A_THEMA_HAMANI_KARAVAANLAND.md. Eigen melodie.

Samples (CC0, publiek domein, ook commercieel; licenties zelf gelezen 2026-12-02), buiten OneDrive in
C:/Users/<naam>/.ew-tools/samples/:
- VSCO 2 Community Edition, https://github.com/sgossner/VSCO-2-CE (LICENSE = CC0 1.0): strijkers, klarinet, hoorn,
  trombone, tuba, harp, pauken.
- Versilian Community Sample Library (VCSL), https://github.com/sgossner/VCSL (LICENSE = CC0 1.0): lijsttrommel,
  darbuka, psalter (getokkeld; vervanger voor santur), grote trom, bekken, gong.
Geen duduk of oud in deze CC0-sets: de duduk wordt hier gespeeld door een lage klarinet met vibrato ❓.

Afspelen: een eigen kleine sampler in numpy (dichtstbijzijnde opname per toon, toonhoogte bijgesteld door
herbemonstering, lus met overvloeier voor lange tonen, velocity-lagen, round-robin) en een kunstmatige zaalgalm.
Geen synthesizer: elk geluid is een opname van een echt instrument.

Gebruik (eigen venv: uv venv ~/.ew-tools/midi-venv; uv pip install numpy scipy soundfile mido):
  C:/Users/<naam>/.ew-tools/midi-venv/Scripts/python.exe Tools/Audio/midi_proef.py
Uitvoer: Saved/Muziek/proef2/midi_a_thema_hamani.mid en .wav (48 kHz, 24 bit, stereo).
"""
import glob
import os
import re
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, lfilter

SR = 48000
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Saved" / "Muziek" / "proef2"
SAMPLES = Path(os.environ.get("EW_SAMPLES", Path.home() / ".ew-tools" / "samples"))
rng = np.random.default_rng(1535)

BPM = 72
BEAT = 60.0 / BPM
BAR = 4 * BEAT
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def n(name):
    """'D4' -> 62, 'Eb4' -> 63, 'F#3' -> 54."""
    m = re.fullmatch(r"([A-G])(#|b)?(-?\d)", name)
    return 12 * (int(m.group(3)) + 1) + NOTE[m.group(1)] + {"#": 1, "b": -1, None: 0}[m.group(2)]


# --------------------------------------------------------------------------------------------------- sampler
class Instrument:
    """Pitched instrument: folder + label offset (VSCO names notes an octave low, checked by measuring f0)."""

    def __init__(self, folder, offset=12, pan=0.0, gain=1.0, loop=True, release=0.5):
        self.pan, self.gain, self.loop, self.release = pan, gain, loop, release
        self.zones = {}  # midi -> {layer: [arrays]}
        for f in glob.glob(str(SAMPLES / folder / "*.wav")):
            base = os.path.basename(f)
            m = re.search(r"_([A-G]#?-?\d)_", base)
            if not m:
                continue
            lay = re.search(r"_v[l]?(\d+)", base)
            midi = n(m.group(1)) + offset
            self.zones.setdefault(midi, {}).setdefault(int(lay.group(1)) if lay else 1, []).append(f)
        if not self.zones:
            raise SystemExit(f"geen samples in {folder}")
        self.cache = {}

    def load(self, f):
        if f not in self.cache:
            x, sr = sf.read(f, always_2d=True, dtype="float32")
            if x.shape[1] == 1:
                x = np.repeat(x, 2, axis=1)
            x = x[:, :2]
            if sr != SR:
                t = np.arange(int(len(x) * SR / sr)) * sr / SR
                x = np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in range(2)], 1).astype("float32")
            # trim leading silence (keep a few ms)
            env = np.abs(x).max(1)
            start = max(0, int(np.argmax(env > env.max() * 0.02)) - int(0.004 * SR))
            self.cache[f] = x[start:]
        return self.cache[f]

    def pick(self, midi, vel):
        key = min(self.zones, key=lambda k: (abs(k - midi), k < midi))
        layers = sorted(self.zones[key])
        lay = layers[min(len(layers) - 1, int(vel / 128 * len(layers)))]
        return self.load(rng.choice(self.zones[key][lay])), key

    def render(self, midi, vel, dur, attack=0.0):
        x, key = self.pick(midi, vel)
        ratio = 2 ** ((midi - key) / 12)
        need = int((dur + self.release) * SR) + 1
        src_len = int(need * ratio) + 2
        if self.loop and src_len > len(x):  # loop the stable middle with crossfades
            a, b = int(len(x) * 0.35), int(len(x) * 0.85)
            seg, xf = x[a:b], int(0.25 * SR)
            out = x[:b].copy()
            while len(out) < src_len:
                fade = np.linspace(0, 1, xf)[:, None]
                tail = out[-xf:] * (1 - fade) + seg[:xf] * fade
                out = np.concatenate([out[:-xf], tail, seg[xf:]])
            x = out
        t = np.arange(need) * ratio
        t = t[t < len(x) - 1]
        y = np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
        env = np.ones(len(y))
        r0 = int(dur * SR)
        if r0 < len(y):
            rl = len(y) - r0
            env[r0:] = np.exp(-np.linspace(0, 6, rl))
        if attack > 0:
            k = min(len(y), int(attack * SR))
            env[:k] *= np.linspace(0, 1, k) ** 1.5
        amp = (vel / 127) ** 1.6 * self.gain
        lr = np.array([np.cos((self.pan + 1) * np.pi / 4), np.sin((self.pan + 1) * np.pi / 4)]) * np.sqrt(2)
        return y * env[:, None] * amp * lr


class Hits(Instrument):
    """Unpitched percussion: named sample groups, random round robin."""

    def __init__(self, groups, pan=0.0, gain=1.0):
        self.pan, self.gain, self.loop, self.release = pan, gain, False, 0.0
        self.groups = {k: sorted(glob.glob(str(SAMPLES / p))) for k, p in groups.items()}
        for k, v in self.groups.items():
            if not v:
                raise SystemExit(f"geen samples voor {k}: {groups[k]}")
        self.cache = {}

    def hit(self, kind, vel, pitch_shift=0.0):
        x = self.load(rng.choice(self.groups[kind]))
        if pitch_shift:
            r = 2 ** (pitch_shift / 12)
            t = np.arange(int(len(x) / r)) * r
            x = np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
        lr = np.array([np.cos((self.pan + 1) * np.pi / 4), np.sin((self.pan + 1) * np.pi / 4)]) * np.sqrt(2)
        return x * (vel / 127) ** 1.6 * self.gain * lr


# --------------------------------------------------------------------------------------------------- composition
# Theme of Hamani (4 bars, D dorian). (note, start in beats within the bar group, length in beats)
THEME = [("A3", 0, .5), ("D4", .5, 1.5), ("E4", 2, .5), ("F4", 2.5, .5), ("G4", 3, 1),          # vraag: stijgt
         ("A4", 4, 2.5), ("G4", 6.5, .5), ("F4", 7, .5), ("E4", 7.5, .5),                     # naar de kwint
         ("F4", 8, 1), ("G4", 9, .5), ("A4", 9.5, .5), ("C5", 10, 1), ("B4", 11, .5), ("A4", 11.5, .5),
         ("G4", 12, 1), ("E4", 13, .5), ("F4", 13.5, .5), ("D4", 14, 2)]                       # antwoord: terug naar D
# Hijaz colour (bars 11-12 of section B): D Eb F# G A Bb C, Phrygian cadence Eb -> D
HIJAZ = [("A4", 0, 1), ("Bb4", 1, .5), ("A4", 1.5, .5), ("G4", 2, .5), ("F#4", 2.5, .5), ("Eb4", 3, 1),
         ("G4", 4, 1), ("F#4", 5, .5), ("Eb4", 5.5, .5), ("D4", 6, 2)]
# Chords per bar of the theme (root, tones)
CH_THEME = [("D", ["D", "F", "A"]), ("F", ["F", "A", "C"]), ("C", ["C", "E", "G"]), ("C", ["C", "G", "D"])]
CH_HIJAZ = [("D", ["D", "F#", "A"]), ("Eb", ["Eb", "G", "Bb"])]


def shift(mel, semis, t0_beats, vel_from=80, vel_to=None):
    vel_to = vel_from if vel_to is None else vel_to
    out = []
    for i, (p, s, d) in enumerate(mel):
        v = vel_from + (vel_to - vel_from) * s / max(1e-6, mel[-1][1])
        out.append((n(p) + semis, t0_beats + s, d, int(v)))
    return out


def compose():
    """Returns {track: [(midi or kind, start_s, dur_s, vel, opts)]}. Bars: 1-4 intro, 5-8 A, 9-12 B, 13-16 C, 17-18 uitloop."""
    T = {k: [] for k in ["cello_drone", "bass", "psalter", "clarinet", "violas", "cellos", "violins", "horns",
                         "trombones", "tuba", "harp", "timpani", "frame", "darbuka", "bassdrum", "cymbal", "gong"]}
    bt = lambda bar, beat=0.0: ((bar - 1) * 4 + beat) * BEAT  # bar is 1-based

    def add(track, notes, attack=0.0, legato=0.06):
        for p, s, d, v in notes:
            T[track].append((p, s * BEAT, d * BEAT + legato, v, attack))

    # ---- drone (cellos D3+A3, contrabass D2) through bars 1-12 and 17-18 (cello + contrabass), swell in and out
    for bar0, bars, v in [(1, 4, 74), (5, 4, 76), (9, 4, 82)]:
        add("cello_drone", [(n("D3"), (bar0 - 1) * 4, bars * 4, v), (n("A3"), (bar0 - 1) * 4, bars * 4, v - 8)], attack=1.5)
        add("bass", [(n("D2"), (bar0 - 1) * 4, bars * 4, v + 4)], attack=1.5)
    add("cello_drone", [(n("D3"), 64, 8, 70), (n("A3"), 64, 8, 62)], attack=0.8)
    add("bass", [(n("D2"), 64, 8, 72)], attack=0.8)

    # ---- psalter ostinato 3+3+2 eighths (bars 1-12), follows the chords
    def ost(root_tones):
        r, ts = root_tones
        lo = {"D": "D4", "F": "F4", "C": "C4", "Eb": "D#4"}[r]
        base = n(lo)
        tones = [base, base + 7, base + 12, base, base + 7, base + 12, base + 9 if r != "Eb" else base + 8, base + 7]
        return tones

    chords_by_bar = {}
    for b in range(1, 19):
        if 9 <= b <= 10:
            chords_by_bar[b] = CH_THEME[(b - 9) % 4]
        elif b in (11, 12):
            chords_by_bar[b] = CH_HIJAZ[b - 11]
        else:
            chords_by_bar[b] = CH_THEME[(b - 1) % 4]
    for b in list(range(1, 13)) + [17]:
        for i, p in enumerate(ost(chords_by_bar[b])):
            acc = i in (0, 3, 6)
            v = (88 if acc else 68) + (b - 1) * 1 + rng.integers(-5, 6)
            T["psalter"].append((p, bt(b, i * .5) + rng.normal(0, .008), .9, int(min(v, 100)), 0.0))

    # ---- A: duduk stand-in (low clarinet with vibrato) plays the theme, bars 5-8
    add("clarinet", shift(THEME, 0, 16, 92, 98), attack=0.06)
    # ---- outro: clarinet fragment (first 2 bars), bars 17-18, ends on D
    add("clarinet", [(n("A3"), 64, .5, 80), (n("D4"), 64.5, 1.5, 82), (n("E4"), 66, .5, 76), (n("F4"), 66.5, .5, 76),
                     (n("E4"), 67, 1, 72), (n("D4"), 68, 4, 68)], attack=0.08)

    # ---- B: violas + cellos take the theme (bars 9-10 = first half), then Hijaz (11-12)
    b_mel = [x for x in THEME if x[1] < 8] + [(p, s + 8, d) for p, s, d in HIJAZ]
    add("violas", shift(b_mel, 0, 32, 72, 92), attack=0.12)
    add("cellos", shift(b_mel, -12, 32, 70, 92), attack=0.12)
    # violins: long high tones (chord tones), swelling
    for b in range(9, 13):
        r, ts = chords_by_bar[b]
        top = {"D": "A4", "F": "A4", "C": "G4", "Eb": "G4"}[r]
        mid = {"D": "D4" if b != 11 else "F#4", "F": "F4", "C": "E4", "Eb": "Eb4"}[r]
        if b == 12:  # Phrygian cadence inside the bar: Eb major -> D major
            add("violins", [(n("G4"), 44, 2, 84), (n("Eb4"), 44, 2, 78), (n("A4"), 46, 2, 88), (n("F#4"), 46, 2, 82)], attack=0.3)
            continue
        add("violins", [(n(top), (b - 1) * 4, 4, 66 + (b - 9) * 8), (n(mid), (b - 1) * 4, 4, 60 + (b - 9) * 8)], attack=0.6)
    # horns countermelody
    add("horns", [(n("F3"), 32, 4, 64), (n("A3"), 36, 2, 66), (n("G3"), 38, 2, 66),
                  (n("F#3"), 40, 4, 74), (n("G3"), 44, 2, 80), (n("F#3"), 46, 2, 84)], attack=0.25)
    # timpani (bars 9, 11, 12) and roll into the climax
    T["timpani"] += [("hit", bt(9), 0, 70, 0), ("hit", bt(11), 0, 78, 0), ("hit", bt(12), 0, 84, 0),
                     ("roll", bt(12, 2), 0, 90, 0)]
    T["cymbal"] += [("swell", bt(13), 0, 90, 0)]

    # ---- C: climax, theme in octaves, bars 13-16
    add("violins", shift(THEME, 12, 48, 96, 104), attack=0.03)
    add("violins", shift(THEME, 0, 48, 90, 98), attack=0.03)
    add("violas", shift(THEME, 0, 48, 92, 100), attack=0.03)
    add("cellos", shift(THEME, -12, 48, 96, 104), attack=0.03)
    add("clarinet", shift(THEME, 0, 48, 84, 90), attack=0.03)
    for i, (r, ts) in enumerate(CH_THEME):
        s = 48 + i * 4
        if i == 3:  # end of climax: C then D major (open, hopeful)
            add("trombones", [(n("C3"), s, 2, 92), (n("E3"), s, 2, 88), (n("G3"), s, 2, 88),
                              (n("D3"), s + 2, 2.5, 96), (n("F#3"), s + 2, 2.5, 92), (n("A3"), s + 2, 2.5, 92)], attack=0.05)
            add("tuba", [(n("C2"), s, 2, 96), (n("D2"), s + 2, 2.5, 100)], attack=0.05)
            add("horns", [(n("G3"), s, 2, 92), (n("A3"), s + 2, 2.5, 96)], attack=0.05)
            continue
        oct3 = [n(t + "3") for t in ts]
        add("trombones", [(p, s, 4, 88) for p in oct3], attack=0.05)
        add("tuba", [(n(r + "2"), s, 4, 94)], attack=0.05)
        add("horns", [(n(ts[1] + "3"), s, 4, 88), (n(ts[2] + "3"), s, 4, 84)], attack=0.05)
        add("harp", [(n(t + "4") + o, s + k * .25, 1, 70) for k, (t, o) in
                     enumerate([(ts[0], 0), (ts[1], 0), (ts[2], 0), (ts[0], 12)] * 4)], attack=0)
    for b in range(13, 17):
        T["bassdrum"].append(("hit", bt(b), 0, 100, 0))
        T["timpani"].append(("hit", bt(b, 2), 0, 86, 0))
    T["gong"].append(("hit", bt(13), 0, 80, 0))
    T["timpani"].append(("hit", bt(17), 0, 70, 0))

    # ---- frame drum (3+3+2) from bar 1 (soft) and darbuka from bar 9; bar 17-18 sparse
    for b in range(1, 17):
        for i in range(8):
            if i in (0, 3, 6):
                v = 76 + b * 2
                T["frame"].append(("open" if i == 0 else "muted", bt(b, i * .5) + rng.normal(0, .006), 0, min(v, 110), 0))
            elif b >= 5 and i in (2, 5, 7):
                T["frame"].append(("muted", bt(b, i * .5) + rng.normal(0, .006), 0, 52 + b * 2, 0))
        if b >= 9:
            for i in (1, 2, 4, 5, 7):
                T["darbuka"].append(("tek", bt(b, i * .5) + rng.normal(0, .005), 0, 40 + (b - 9) * 5 + rng.integers(-6, 6), 0))
    T["frame"].append(("open", bt(18, 2), 0, 50, 0))
    return T


# --------------------------------------------------------------------------------------------------- midi + render
GM = {"clarinet": 71, "violas": 41, "cellos": 42, "cello_drone": 42, "bass": 43, "violins": 48, "horns": 60,
      "trombones": 57, "tuba": 58, "harp": 46, "psalter": 15}
DRUM = {"open": 61, "muted": 60, "tek": 62, "hit": 36, "roll": 47, "swell": 55}


def write_midi(T, path):
    mf = mido.MidiFile(ticks_per_beat=480)
    tick = lambda s: int(round(s / BEAT * 480))
    meta = mido.MidiTrack()
    meta += [mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM)), mido.MetaMessage("time_signature", numerator=4, denominator=4),
             mido.MetaMessage("key_signature", key="Dm")]
    mf.tracks.append(meta)
    for ch_i, (name, notes) in enumerate(T.items()):
        if not notes:
            continue
        drum = name in ("timpani", "frame", "darbuka", "bassdrum", "cymbal", "gong")
        ch = 9 if drum else ch_i % 9
        ev = []
        for p, s, d, v, _ in notes:
            key = DRUM[p] if drum else p
            ev += [(tick(s), mido.Message("note_on", note=key, velocity=int(np.clip(v, 1, 127)), channel=ch)),
                   (tick(s + max(d, 0.1)), mido.Message("note_off", note=key, velocity=0, channel=ch))]
        ev.sort(key=lambda e: (e[0], e[1].type == "note_on"))
        tr = mido.MidiTrack([mido.MetaMessage("track_name", name=name)])
        if not drum:
            tr.append(mido.Message("program_change", program=GM[name], channel=ch))
        last = 0
        for t, m in ev:
            tr.append(m.copy(time=max(0, t - last)))
            last = t
        mf.tracks.append(tr)
    mf.save(path)


def reverb_ir(rt60=2.6, length=3.2, predelay=0.022):
    t = np.arange(int(length * SR)) / SR
    ir = np.zeros((len(t) + int(predelay * SR), 2))
    for c in range(2):
        noise = rng.standard_normal(len(t)) * np.exp(-6.91 * t / rt60)
        # darker tail: one-pole lowpass whose cutoff falls over time (in 4 blocks)
        out = np.zeros_like(noise)
        for k, (a, b) in enumerate(zip(np.linspace(0, 1, 5)[:-1], np.linspace(0, 1, 5)[1:])):
            i0, i1 = int(a * len(t)), int(b * len(t))
            alpha = [0.35, 0.6, 0.78, 0.88][k]
            out[i0:i1] = lfilter([1 - alpha], [1, -alpha], noise[i0:i1])
        ir[int(predelay * SR):, c] = out
    # early reflections
    for d, g in [(0.011, .5), (0.019, .4), (0.027, .35), (0.041, .3), (0.053, .25)]:
        ir[int((predelay + d) * SR), 0] += g
        ir[int((predelay + d * 1.13) * SR), 1] += g
    return ir / np.abs(ir).sum(0).max() * 6


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    T = compose()
    mid_path = OUT / "midi_a_thema_hamani.mid"
    write_midi(T, mid_path)

    V, VC = "VSCO-2-CE/", "VCSL/"
    inst = {
        "cello_drone": Instrument(V + "Strings/Cello Section/susvib", pan=0.2, gain=0.55),
        "bass": Instrument(V + "Strings/Solo Contrabass/SusVib", pan=0.35, gain=0.6),
        "psalter": Instrument(VC + "Chordophones/Zithers/Psaltery, Bowed and Plucked/Pluck", pan=-0.35, gain=0.5, loop=False, release=0.8),
        "clarinet": Instrument(V + "Woodwinds/Clarinet/susLong", pan=0.0, gain=0.85),
        "violas": Instrument(V + "Strings/Viola Section/susvib", pan=0.15, gain=0.6),
        "cellos": Instrument(V + "Strings/Cello Section/susvib", pan=0.3, gain=0.6),
        "violins": Instrument(V + "Strings/Violin Section/susVib", pan=-0.4, gain=0.5),
        "horns": Instrument(V + "Brass/F Horn/sus", pan=-0.2, gain=0.55),
        "trombones": Instrument(V + "Brass/Tenor Trombone/sus", pan=0.25, gain=0.45),
        "tuba": Instrument(V + "Brass/Tuba/sus", pan=0.3, gain=0.5),
        "harp": Instrument(V + "Strings/Harp", offset=0, pan=-0.5, gain=0.35, loop=False, release=1.5),
    }
    hits = {
        "timpani": Hits({"hit": V + "Percussion/Timpani/Timpani2_Hit_v*.wav", "roll": V + "Percussion/Timpani/Rolls/Timpani2_Roll_v5*.wav"}, pan=0.1, gain=0.6),
        "frame": Hits({"open": VC + "Membranophones/Struck Membranophones/Frame Drum/HDrumL_Hit_v*.wav",
                       "muted": VC + "Membranophones/Struck Membranophones/Frame Drum/HDrumS_HitMuted_v*.wav"}, pan=-0.15, gain=0.55),
        "darbuka": Hits({"tek": VC + "Membranophones/Struck Membranophones/Darbuka/Darbuka_*_hit_vl*.wav"}, pan=0.3, gain=0.35),
        "bassdrum": Hits({"hit": VC + "Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_f*.wav"}, pan=0.0, gain=0.7),
        "cymbal": Hits({"swell": VC + "Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_2s.wav"}, pan=-0.1, gain=0.4),
        "gong": Hits({"hit": VC + "Idiophones/Struck Idiophones/Gong 1/gong_mf.wav"}, pan=0.1, gain=0.35),
    }
    total = int(18 * BAR * SR) + 4 * SR
    dry = np.zeros((total, 2))
    send = {"cello_drone": .35, "bass": .3, "psalter": .3, "clarinet": .3, "violas": .4, "cellos": .35, "violins": .45,
            "horns": .45, "trombones": .4, "tuba": .3, "harp": .4, "timpani": .35, "frame": .2, "darbuka": .2,
            "bassdrum": .35, "cymbal": .4, "gong": .5}
    wet_in = np.zeros_like(dry)
    for name, notes in T.items():
        for p, s, d, v, att in notes:
            if name in hits:
                y = hits[name].hit(p, v, pitch_shift=(-2 if name == "timpani" else 0))
                s = s - (1.9 if p == "swell" else 0)  # cymbal swell peaks on the downbeat
            else:
                y = inst[name].render(p, v + int(rng.integers(-3, 4)), d, attack=att)
            i0 = max(0, int((s + rng.normal(0, 0.004)) * SR))
            i1 = min(total, i0 + len(y))
            dry[i0:i1] += y[: i1 - i0]
            wet_in[i0:i1] += y[: i1 - i0] * send[name]
    wet = np.stack([fftconvolve(wet_in[:, c], reverb_ir()[:, c])[:total] for c in range(2)], 1)
    mix = dry * 0.85 + wet * 0.55
    # gentle master: fade the last 2 s, peak to -1 dBFS
    end = int((18 * BAR + 2.0) * SR)
    mix = mix[:end]
    mix[-int(2 * SR):] *= np.linspace(1, 0, int(2 * SR))[:, None] ** 2
    mix *= 10 ** (-1 / 20) / np.abs(mix).max()
    wav = OUT / "midi_a_thema_hamani.wav"
    sf.write(wav, mix.astype("float32"), SR, subtype="PCM_24")
    print("klaar:", mid_path, wav, f"{len(mix) / SR:.1f} s")


if __name__ == "__main__":
    main()
