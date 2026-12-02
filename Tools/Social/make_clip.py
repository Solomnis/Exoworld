"""Maakt van een paar beelden en een korte tekst een staande video (1080 x 1920) met stem en ondertitels (2026-12-01).

  <venv>/python Tools/Social/make_clip.py <verhaal.json> <uit.mp4>

Werkwijze en regels: docs/SOCIAL_MEDIA.md. De uitvoer hoort in Saved/Social/ (niet in git). Dit script plaatst niets online.
Nodig: Pillow, numpy en imageio-ffmpeg (aparte venv). Stem: de Nederlandse Windows-stem (Frank) via say.ps1, of
eigen wav-bestanden ("wav" per scène, bijv. uit Chatterbox).

verhaal.json: {"titel": "...", "scenes": [{"beeld": "pad.png", "zeg": "...", "pan": [0.2, 0.8], "wav": null,
"uitsnede": [x0, y0, x1, y1]}]}. Paden zijn vanaf het jsonbestand. pan = plek van links (0) naar rechts (1) aan het begin en eind
van de scène; uitsnede (optioneel) = deel van het beeld, in fracties van 0 tot 1.
Bewegend beeld (2026-12-02, voorkeur gebruiker): "video": "clip.mp4" in plaats van "beeld", met optioneel "start" (s).
Het filmpje vult de beeldstrook (midden of plek "pan"[0]); is het korter dan de zin, dan blijft het laatste beeld staan.
Opnemen in het spel: ew.Cam + ew.CamTo + ew.Record (EWTestCommands.cpp), daarna ffmpeg van de png's naar mp4.
"""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
IMG_H, IMG_Y = 1060, 430                            # beeldstrook; erboven de titel, eronder de ondertitels
SUB_Y = 1330                                        # ondertitels: boven de knoppen en tekst van de app
PAUSE = 0.35                                        # seconden rust na elke scène
RATE = 44100
HERE = Path(__file__).resolve().parent


def font(size, bold=True):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if bold else "segoeui.ttf"), size)


def speak(text, out):
    txt = out.with_suffix(".txt")
    txt.write_text(text, encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "say.ps1"), str(txt), str(out)],
                   check=True)


def load_wav(path):
    """Wav (16 bit) als mono float op RATE."""
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2:
            raise SystemExit(f"{path}: alleen 16 bit wav")
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        data = data.reshape(-1, w.getnchannels()).mean(axis=1)
        rate = w.getframerate()
    loud = np.nonzero(np.abs(data) > 0.01)[0]       # stilte aan begin en eind weg
    if not len(loud):
        raise SystemExit(f"{path}: geen geluid")
    data = data[max(0, loud[0] - rate // 20):loud[-1] + rate // 10]
    n = int(len(data) * RATE / rate)
    data = np.interp(np.linspace(0, len(data) - 1, n), np.arange(len(data)), data)
    return (data * 0.85 / max(0.05, float(np.abs(data).max()))).astype(np.float32)


def chunks(text, size=4):
    """Korte stukken van hooguit `size` woorden, en nooit over het einde van een zin."""
    out = []
    for sentence in re.split(r"(?<=[.!?:])\s+", text.strip()):
        words = sentence.split()
        n = max(1, -(-len(words) // size))
        step = len(words) / n
        out += [" ".join(words[round(i * step):round((i + 1) * step)]) for i in range(n)]
    return [c for c in out if c]


def text_box(d, text, y, f, width, color="white"):
    lines, line = [], ""
    for word in text.split():
        test = f"{line} {word}".strip()
        if d.textlength(test, font=f) > width and line:
            lines.append(line)
            line = word
        else:
            line = test
    for ln in [*lines, line]:
        d.text((W / 2, y), ln, font=f, fill=color, anchor="ma", stroke_width=max(4, f.size // 13), stroke_fill="black")
        y += int(f.size * 1.18)
    return y


def video_frames(path, start=0.0):
    """Beelden van een filmpje als PIL-beelden (op FPS)."""
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    gen = imageio_ffmpeg.read_frames(str(path), input_params=["-ss", str(start)], output_params=["-r", str(FPS)])
    meta = next(gen)
    w, h = meta["size"]
    for raw in gen:
        yield Image.frombytes("RGB", (w, h), raw)


def video_scene(enc, path, sc, n, spoken, title, f_title, f_sub, f_brand):
    frames = video_frames(path, sc.get("start", 0.0))
    first = next(frames)
    scale = max(IMG_H / first.height, W / first.width)
    size = (int(first.width * scale + 0.5), int(first.height * scale + 0.5))
    px = sc.get("pan", [0.5, 0.5])[0]
    x = int((size[0] - W) * px)
    y = (size[1] - IMG_H) // 2
    back = first.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
    back = Image.eval(back, lambda p: int(p * 0.38))
    d = ImageDraw.Draw(back)
    text_box(d, title, 150, f_title, W - 140, "#ffd479")
    d.text((W / 2, IMG_Y + IMG_H + 50), "EXOWORLD - spel in ontwikkeling", font=f_brand, fill="#d8d8d8", anchor="ma")
    parts = chunks(sc["zeg"])
    weight = np.cumsum([len(p) + 3 for p in parts]) / sum(len(p) + 3 for p in parts)
    cur = first
    for k in range(n):
        if k:
            cur = next(frames, cur)
        frame = back.copy()
        frame.paste(cur.resize(size, Image.LANCZOS).crop((x, y, x + W, y + IMG_H)), (0, IMG_Y))
        now = min(1.0, k / FPS / spoken)
        text_box(ImageDraw.Draw(frame), parts[min(int(np.searchsorted(weight, now)), len(parts) - 1)], SUB_Y, f_sub, W - 160)
        enc.stdin.write(frame.tobytes())
    frames.close()
    return n


def main():
    story, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    data = json.loads(story.read_text(encoding="utf-8"))
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.parent / "tmp"
    tmp.mkdir(exist_ok=True)
    scenes, audio = [], []
    for i, sc in enumerate(data["scenes"]):
        wav = (story.parent / sc["wav"]) if sc.get("wav") else tmp / f"stem_{i}.wav"
        if not sc.get("wav"):
            speak(sc["zeg"], wav)
        voice = load_wav(wav)
        n = int(np.ceil((len(voice) / RATE + PAUSE) * FPS))
        track = np.zeros(int(n * RATE / FPS), np.float32)
        track[:len(voice)] = voice
        audio.append(track)
        scenes.append((sc, n, len(voice) / RATE))
    sound = np.concatenate(audio)
    with wave.open(str(tmp / "geluid.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((sound * 32767).astype(np.int16).tobytes())

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    enc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", str(tmp / "geluid.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-map_metadata", "-1", "-movflags", "+faststart",
                            "-shortest", str(out)], stdin=subprocess.PIPE)
    f_title, f_sub, f_brand = font(84), font(76), font(38, False)
    total = 0
    for sc, n, spoken in scenes:
        if sc.get("video"):
            total += video_scene(enc, story.parent / sc["video"], sc, n, spoken, data["titel"], f_title, f_sub, f_brand)
            continue
        img = Image.open(story.parent / sc["beeld"]).convert("RGB")
        if sc.get("uitsnede"):
            x0, y0, x1, y1 = sc["uitsnede"]
            img = img.crop((int(x0 * img.width), int(y0 * img.height), int(x1 * img.width), int(y1 * img.height)))
        scale = max(IMG_H * 1.08 / img.height, W * 1.08 / img.width)
        big = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
        back = img.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
        back = Image.eval(back, lambda p: int(p * 0.38))
        d = ImageDraw.Draw(back)
        text_box(d, data["titel"], 150, f_title, W - 140, "#ffd479")
        d.text((W / 2, IMG_Y + IMG_H + 50), "EXOWORLD - spel in ontwikkeling", font=f_brand, fill="#d8d8d8", anchor="ma")
        parts = chunks(sc["zeg"])
        weight = np.cumsum([len(p) + 3 for p in parts]) / sum(len(p) + 3 for p in parts)
        p0, p1 = sc.get("pan", [0.5, 0.5])
        for k in range(n):
            t = k / max(1, n - 1)
            x = int((big.width - W) * (p0 + (p1 - p0) * t))
            y = int((big.height - IMG_H) * (0.3 + 0.4 * t))
            frame = back.copy()
            frame.paste(big.crop((x, y, x + W, y + IMG_H)), (0, IMG_Y))
            now = min(1.0, k / FPS / spoken)
            text_box(ImageDraw.Draw(frame), parts[min(int(np.searchsorted(weight, now)), len(parts) - 1)], SUB_Y, f_sub, W - 160)
            enc.stdin.write(frame.tobytes())
        total += n
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("video maken mislukt")
    print(f"[EW] clip: {total / FPS:.1f} s, {len(scenes)} scènes, {out.stat().st_size / 1e6:.1f} MB -> {out}")


if __name__ == "__main__":
    main()
