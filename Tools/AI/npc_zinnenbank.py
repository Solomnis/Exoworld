"""Zinnenbank: Qwen3 4B laat elke NPC-soort vooraf veel zinnen zeggen, het script filtert en laat ze beoordelen, de beste
8 per beroep x sleutel gaan naar Saved/NPCZinnen/bank_kandidaten.json. Claude leest die na en zet de goede in
Config/EWZinnenBank.json (handwerk: het eigen cijfer van het model is te mild, proef 2026-11-26); het spel kiest daaruit (UEWFeelingsComponent::PickLine). Geen taalmodel tijdens
het spelen (keuze gebruiker 2026-11-26: "qwen3 4b, laat ze vooraf meerdere zinnen zeggen, filter de beste eruit").

Per beroep x sleutel (de sleutels van GetLineKey: noden + kwadranten) en per sleutel "_algemeen":
  1. maken: één verzoek vraagt KANDIDATEN zinnen (één per regel), temperatuur 1.0;
  2. filter: lengte, opdracht-echo, nieuwerwetse woorden, dubbelen (ook bijna-dubbel);
  3. keuren: het model geeft elke overgebleven zin een cijfer 1-10 (taal, past bij persoon en gevoel, 1535);
  4. bewaren: de beste BEWAAR met cijfer >= MIN_CIJFER als kandidaten; nakijken met de hand (zie boven).
Proef 2026-11-26: Qwen3 "thinking" 5-20x trager en niet beter; temperatuur 0,8 geeft minder onzin dan 1,0.
Ruwe kandidaten met cijfers: Saved/NPCZinnen/bank_ruw.json (om na te kijken).

Gebruik: python Tools/AI/npc_zinnenbank.py [--rollen Smid,Koster] [--sleutels honger,moe] [--model pad.gguf]
Bestaande regels in de bank blijven staan voor rollen/sleutels die niet opnieuw gemaakt worden.
"""
import argparse
import json
import re
import subprocess
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LLAMA = Path("C:/ExoTools/llama")
SERVER = LLAMA / "bin" / "llama-server.exe"
MODEL = LLAMA / "models" / "Qwen3-4B-Q4_K_M.gguf"
BANK = REPO / "Saved" / "NPCZinnen" / "bank_kandidaten.json"
RUW = REPO / "Saved" / "NPCZinnen" / "bank_ruw.json"
PORT = 8642
THREADS = 6
KANDIDATEN = int(__import__('os').environ.get('EW_KANDIDATEN', '12'))
BEWAAR = 8
MIN_CIJFER = 5

# beroep (heel woord uit de naam boven de ondertitel) -> wie dat is
ROLLEN = {
    "Smid": "smid, ambachtsman aan het aambeeld, nuchter",
    "Smidsknecht": "jonge knecht van de smid, haalt kolen en trekt de blaasbalg",
    "Marktvrouw": "verkoopt groente op de Markt, kletserig",
    "Koster": "koster van de Sint-Andreaskerk, vroom en stipt",
    "Pastoor": "pastoor van Hattem, geleerd, vermaant graag",
    "Waard": "waard van de herberg, schenkt bier, kent iedereen",
    "Weduwe": "oudere weduwe, alleen thuis, vroom",
    "Dienstmeid": "dienstmeid in een burgerhuis, jong en ijverig",
    "Boer": "boer, werkt op het land, eenvoudig en praktisch",
    "Boerin": "boerin, melkt, hoedt kippen en werkt in de moestuin",
    "Keuterboer": "arme keuterboer met een klein lapje grond",
    "Bakker": "bakker, staat vroeg op voor de oven",
    "Molenaar": "molenaar van de rosmolen, maalt graan tot meel",
    "Pottenbakker": "pottenbakker, draait kruiken en kommen van klei",
    "Kaasboer": "kaasboer, verkoopt kaas op de markt",
    "Eierboerin": "boerin die eieren verkoopt op de markt",
    "Groenteboerin": "boerin die groente uit haar tuin verkoopt",
    "Metselaar": "metselaar, werkt aan de stadsmuur met stenen en kalk",
    "Timmerman": "timmerman, zaagt balken en maakt deuren",
    "Poortwachter": "wacht bij de stadspoort met een hellebaard, wantrouwig",
    "Tolgaarder": "tolgaarder bij de Dijkpoort, int tol van de schippers",
    "Koopman": "koopman uit Deventer, handelt in laken en zout",
    "Knecht": "knecht, sjouwt en doet wat hem gezegd wordt",
    "Buurvrouw": "buurvrouw, weet alles van iedereen in de straat",
    "Huisvrouw": "huisvrouw, kookt, wast en zorgt voor de kinderen",
    "Tuinvrouw": "vrouw die de moestuin achter het huis bijhoudt",
    "Varkenshoeder": "varkenshoeder, drijft de varkens naar de eikels",
    "Veerman": "veerman op de IJssel, zet mensen over",
    "Visvrouw": "verkoopt vis uit de IJssel op de Markt, luid en gevat",
}

# sleutels zoals UEWFeelingsComponent::GetLineKey ze geeft -> hoe de NPC zich voelt
SLEUTELS = {
    "honger": "heeft honger, al lang niets gegeten",
    "moe": "is doodmoe en wil slapen",
    "koud": "heeft het koud",
    "eenzaam": "voelt zich eenzaam, niemand praat met hem of haar",
    "verveeld": "verveelt zich, elke dag hetzelfde",
    "bang": "is bang, er gebeurde iets onheilspellends",
    "blij_wakker": "is vrolijk en vol energie",
    "blij_rustig": "is tevreden en rustig",
    "boos_wakker": "is boos en geprikkeld",
    "boos_moe": "is chagrijnig en moe",
    "gewoon": "voelt zich gewoon, groet iemand die langsloopt",
}

# antwoorden in een praatje tussen twee NPC's (2026-11-26, gedachtenlogboek: "eenzaam | niemand om mee te praten"):
# B reageert op wat A net zei, naar B's stemming; rol _algemeen
ANTWOORDEN = {
    "antwoord_blij": "is vrolijk en reageert instemmend of opbeurend op wat een buur net tegen hem of haar zei",
    "antwoord_rustig": "is kalm en reageert bedaard en wijs op wat een buur net zei",
    "antwoord_boos": "is geprikkeld en reageert kortaf of mopperend op wat een buur net zei",
    "antwoord_moe": "is moe en reageert loom en kort op wat een buur net zei",
    "antwoord_gewoon": "reageert gewoon en vriendelijk op wat een buur net zei (instemmen, iets vragen, troosten)",
}

# situatie (2026-11-26, verfijnpunt "zinnen per context"): wat iemand zegt over waar hij is en het weer; rol _algemeen
CONTEXT = {
    "ctx_regen": "staat buiten in de regen en wordt nat",
    "ctx_nacht": "is laat in de avond buiten, het is donker op straat",
    "ctx_werk": "is bezig met zijn of haar werk en praat erover",
    # v2 (2026-11-26): "weekmarkt tussen de kramen" gaf geen bruikbare zin; nu concreet (prijzen, waren, drukte, kopen)
    "ctx_markt": "loopt over de markt van Hattem en praat over de waren, de prijzen, de drukte of wat hij of zij wil kopen",
    "ctx_thuis": "is thuis in een eenvoudig huis bij de haard",
}

# antwoord op een nood van de ander (2026-11-26): A klaagt over honger/moe/... -> B reageert daarop
ANTWOORD_NOOD = {
    "antwoord_honger": "reageert op een buur die zegt honger te hebben: medeleven, een raad, of iets aanbieden",
    "antwoord_moe": "reageert op een buur die doodmoe is: medeleven of een raad om te rusten",
    "antwoord_koud": "reageert op een buur die het koud heeft: medeleven of een raad om warm te worden",
    "antwoord_eenzaam": "reageert op een buur die zich eenzaam voelt: vriendelijk, nodigt uit of troost",
    "antwoord_bang": "reageert op een buur die bang is: geruststellend of zelf ook ongerust",
    "antwoord_verveeld": "reageert op een buur die zich verveelt: een nieuwtje, een idee, of instemming",
}

STIJL = (
    "Je schrijft korte gesproken zinnen voor mensen in het stadje Hattem in 1535. Eenvoudig Nederlands zoals mensen "
    "toen spraken (soms 'gij' of 'ge', soms God of de heiligen, het weer, het werk), maar wel goed te verstaan. "
    "Geen moderne woorden. Geen namen. Het beroep en het gevoel noem je niet letterlijk: het blijkt uit wat de persoon "
    "zegt. Elke zin hoogstens 12 woorden, elke zin anders."
)
VOORBEELDEN = ("Voorbeelden van de toon (niet overnemen): 'Mijn maag knort al sinds de middag.' / "
               "'Brr, die wind snijdt door alles heen.' / 'Laat me met rust, ik heb geen tijd.' / "
               "'Het zit mee vandaag, God zij geloofd.'")

VERBODEN = ["oké", "okay", "stress", "super", "koffie", "thee", "lunch", "kassa", "geweldig", "sociaal", "optimistis",
            "aardappel", "tomaat", "suiker", "chocola", "minuten", "seconde", "auto", "telefoon", "computer", "euro",
            "zeg me", "jij bent", "ik ben een", "helaas", "1535", "zin:", "zinnen", "voorbeeld", "als een ai",
            "gevoel:", "beroep", "hattem in"]

# handmatig nagekeken en afgekeurd (blijven eruit, ook bij opnieuw maken)
AFGEKEURD = set()


def chat(messages, temperature, max_tokens):
    body = json.dumps({"messages": messages, "temperature": temperature, "max_tokens": max_tokens,
                       "chat_template_kwargs": {"enable_thinking": False}}).encode("utf-8")
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", body,
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]


def schoon(regel):
    t = re.sub(r"^\s*(\d+[.)]|[-*•])\s*", "", regel).strip().strip('"').strip("'").strip("“”‘’").strip()
    return t


def norm(t):
    return re.sub(r"[^a-zà-ÿ ]", "", t.lower()).strip()


def goed(t):
    low = t.lower()
    woorden = t.split()
    if len(woorden) < 2 or len(woorden) > 14:
        return False
    if any(v in low for v in VERBODEN) or any(c in t for c in "():*#[]{}<>") or t in AFGEKEURD:
        return False
    if not re.search(r"[.!?]$", t):
        return False
    # "gij" en "ge" niet in elke zin: hoogstens één keer
    return len(re.findall(r"\b(gij|ge)\b", low)) <= 1


VOORBEELDEN_ANTWOORD = ("Voorbeelden van de toon (niet overnemen): 'Zo is het maar net, buurman.' / "
                        "'Ach, morgen is er weer een dag.' / 'Wat gaat mij dat aan?' / 'Gij zegt het.'")


def maak(wie, gevoel):
    voorb = VOORBEELDEN_ANTWOORD if "reageert" in gevoel else VOORBEELDEN
    prompt = (f"Persoon: {wie}. Gevoel nu: {gevoel}.\n{voorb}\n"
              f"Schrijf {KANDIDATEN} verschillende korte zinnen die deze persoon hardop zegt, één per regel, zonder "
              f"nummers.")
    tekst = chat([{"role": "system", "content": STIJL}, {"role": "user", "content": prompt}], 0.8, 450)
    return [schoon(r) for r in tekst.splitlines() if schoon(r)]


def keur(wie, gevoel, zinnen):
    lijst = "\n".join(f"{i + 1}. {z}" for i, z in enumerate(zinnen))
    prompt = (f"Persoon: {wie}. Gevoel: {gevoel}.\nGeef elke zin een cijfer van 1 tot 10. Hoog alleen als de zin: "
              f"goed Nederlands is, logisch en zinnig is, past bij deze persoon en dit gevoel, en klinkt alsof het in "
              f"1535 gezegd wordt (geen moderne woorden). Onzin of rare beeldspraak: laag.\n{lijst}\n"
              f"Antwoord alleen met regels 'nummer: cijfer'.")
    tekst = chat([{"role": "user", "content": prompt}], 0.0, 200)
    cijfers = {}
    for m in re.finditer(r"(\d+)\s*[:.)-]\s*(\d+(?:[.,]\d)?)", tekst):
        i, c = int(m.group(1)) - 1, float(m.group(2).replace(",", "."))
        if 0 <= i < len(zinnen) and 0 <= c <= 10:
            cijfers[i] = c
    return [cijfers.get(i, 0.0) for i in range(len(zinnen))]


def doe(wie, gevoel):
    kand, gezien = [], set()
    for _ in range(2):  # zo nodig een tweede ronde als het filter te veel weghaalt
        for z in maak(wie, gevoel):
            n = norm(z)
            if goed(z) and n not in gezien and not any(n[:25] == g[:25] for g in gezien):
                gezien.add(n)
                kand.append(z)
        if len(kand) >= BEWAAR:
            break
    if not kand:
        return [], []
    cijfers = keur(wie, gevoel, kand)
    ruw = sorted(zip(kand, cijfers), key=lambda p: -p[1])
    beste = [z for z, c in ruw if c >= MIN_CIJFER][:BEWAAR]
    return beste, ruw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rollen", default="")
    ap.add_argument("--sleutels", default="")
    ap.add_argument("--model", default=str(MODEL))
    ap.add_argument("--antwoorden", action="store_true", help="antwoorden voor een praatje (rol _algemeen)")
    ap.add_argument("--context", action="store_true", help="zinnen per situatie (regen, nacht, werk, markt, thuis)")
    ap.add_argument("--nood", action="store_true", help="antwoorden op een nood van de ander (honger, moe, ...)")
    a = ap.parse_args()
    if a.antwoorden:
        SLEUTELS.update(ANTWOORDEN)
    if a.context:
        SLEUTELS.update(CONTEXT)
    if a.nood:
        SLEUTELS.update(ANTWOORD_NOOD)
    rollen = [r for r in a.rollen.split(",") if r] or ["_algemeen"] + list(ROLLEN)
    sleutels = [s for s in a.sleutels.split(",") if s] or (list(ANTWOORDEN) if a.antwoorden else list(CONTEXT) if a.context else list(ANTWOORD_NOOD) if a.nood else list(SLEUTELS))

    bank = json.loads(BANK.read_text(encoding="utf-8")) if BANK.exists() else {}
    bank.setdefault("_opmerking", "Gemaakt door Tools/AI/npc_zinnenbank.py (Qwen3 4B, gefilterd en gekeurd). Per sleutel "
                    "(GetLineKey) -> beroep (heel woord uit de naam) of _algemeen -> zinnen. Na wijzigen: "
                    "ew.ReloadGevoelensZinnen.")
    zinnen = bank.setdefault("zinnen", {})
    ruw_all = json.loads(RUW.read_text(encoding="utf-8")) if RUW.exists() else {}

    proc = subprocess.Popen([str(SERVER), "-m", a.model, "--port", str(PORT), "-t", str(THREADS), "-c", "4096",
                             "-ngl", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(180):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2)
                break
            except Exception:  # noqa: BLE001
                time.sleep(1)
        t0 = time.time()
        for rol in rollen:
            wie = "een gewone inwoner van het stadje" if rol == "_algemeen" else ROLLEN[rol]
            for s in sleutels:
                beste, ruw = doe(wie, SLEUTELS[s])
                zinnen.setdefault(s, {})[rol] = beste
                ruw_all.setdefault(s, {})[rol] = ruw
                print(f"[EW] bank: {rol:14s} {s:12s} {len(beste)} van {len(ruw)}  ({time.time() - t0:.0f} s)", flush=True)
                BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")
                RUW.parent.mkdir(parents=True, exist_ok=True)
                RUW.write_text(json.dumps(ruw_all, ensure_ascii=False, indent=1), encoding="utf-8")
    finally:
        proc.terminate()
        proc.wait(timeout=30)


if __name__ == "__main__":
    main()
