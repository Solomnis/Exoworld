"""Proef: kleine lokale taalmodellen laten NPC-zinnen maken (roadmap "NPC's maken zelf zinnen", 2026-11-26).

Start per model `llama-server` (llama.cpp, CPU) op localhost, vraagt voor een aantal NPC's in verschillende toestanden
een korte zin in 1535-stijl (Nederlands) en schrijft de uitkomst + tijd per zin naar Saved/NPCZinnen/<model>.txt.
Achtergrond en keuzes: docs/research/NPC_TAALMODEL.md.

Gebruik: python Tools/AI/npc_zinnen_test.py [modelbestand ...]   (standaard alle .gguf in C:/ExoTools/llama/models)
"""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LLAMA = Path("C:/ExoTools/llama")
SERVER = LLAMA / "bin" / "llama-server.exe"
OUT = REPO / "Saved" / "NPCZinnen"
PORT = 8642
THREADS = 6

SYSTEEM = (
    "Je bent een inwoner van het stadje Hattem in het jaar 1535. Je zegt één korte zin (hoogstens 15 woorden) in het "
    "Nederlands, hardop, tegen jezelf of een voorbijganger. Spreek eenvoudig en ouderwets, zonder moderne woorden "
    "(geen 'oké', 'stress', 'super', geen techniek). Verzin geen namen. Alleen de zin, zonder aanhalingstekens of uitleg."
)

GEVALLEN = [
    ("Smid", "smid, ambachtsman, nuchter en hardwerkend", "moe en een beetje knorrig", "hamert aan het aambeeld in de smidse", "half drie 's middags, droog"),
    ("Marktvrouw", "verkoopt groente op de markt, opgewekt en kletserig", "tevreden en druk", "staat achter haar kraam op de Markt", "tien uur 's ochtends, zon"),
    ("Koster", "koster van de Sint-Andreaskerk, vroom en plichtsgetrouw", "rustig maar hongerig", "veegt de kerk", "elf uur 's ochtends, motregen"),
    ("Weduwe", "oudere weduwe, eenzaam, een beetje somber", "somber en koud", "zit thuis bij de haard", "zeven uur 's avonds, wind"),
    ("Boer", "boer van buiten de stad, eenvoudig en praktisch", "moe na het werk op het land", "loopt met een zak graan naar de molen", "vijf uur 's middags, bewolkt"),
    ("Poortwachter", "wacht bij de Dijkpoort, wantrouwig en verveeld", "verveeld en koud", "staat met zijn hellebaard bij de poort", "negen uur 's avonds, donker"),
]


def ask(prompt):
    body = json.dumps({
        "messages": [{"role": "system", "content": SYSTEEM}, {"role": "user", "content": prompt}],
        "temperature": 0.9, "max_tokens": 60,
        "chat_template_kwargs": {"enable_thinking": False},
    }).encode("utf-8")
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", body, {"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"].strip(), time.time() - t


def run(model):
    proc = subprocess.Popen([str(SERVER), "-m", str(model), "--port", str(PORT), "-t", str(THREADS), "-c", "2048",
                             "-ngl", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2)
                break
            except Exception:  # noqa: BLE001
                time.sleep(1)
        lines = [f"# {model.name} (CPU, {THREADS} threads)"]
        times = []
        for naam, wie, gevoel, doet, wanneer in GEVALLEN:
            prompt = (f"Jij bent: {wie}. Je voelt je {gevoel}. Je {doet}. Het is {wanneer}. Zeg één korte zin.")
            lines.append(f"\n## {naam} ({gevoel}; {doet})")
            for _ in range(3):
                txt, dt = ask(prompt)
                times.append(dt)
                lines.append(f"- {txt.splitlines()[0] if txt else '(leeg)'}   [{dt:.1f} s]")
        lines.append(f"\ngemiddeld {sum(times) / len(times):.1f} s per zin, max {max(times):.1f} s")
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{model.stem}.txt").write_text("\n".join(lines), encoding="utf-8")
        print(f"[EW] zinnen: {model.name}: gemiddeld {sum(times) / len(times):.1f} s per zin")
    finally:
        proc.terminate()
        proc.wait(timeout=30)


def main():
    models = [Path(a) for a in sys.argv[1:]] or sorted((LLAMA / "models").glob("*.gguf"))
    for m in models:
        run(m)


if __name__ == "__main__":
    main()
