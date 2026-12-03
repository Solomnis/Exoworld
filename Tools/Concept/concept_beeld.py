"""Conceptbeelden met SDXL (lokaal, OpenRAIL++; geen account nodig), 2026-12-02. Wens gebruiker: eerst een beeld, dan
pas het model in Blender (docs/research/BEELDEN_AI.md). Alleen als voorbeeld; de historische keuzes komen uit het
onderzoek (HUIZEN_RANGEN_KLEDING.md), het beeld kan fouten maken. Geen kunstenaars, games of films in de opdrachten.

Gebruik (venv buiten OneDrive; niet tegelijk met Unreal):
  C:/Users/<naam>/.ew-tools/image-venv/Scripts/python.exe Tools/Concept/concept_beeld.py <onderwerp> [aantal=4]
Uitvoer: Saved/Concept/<onderwerp>/<onderwerp>_<seed>.png + opdrachten.json (model, opdracht, seed). Niet in git.
"""
import json
import sys
import time
from pathlib import Path

import torch
from diffusers import StableDiffusionXLPipeline

REPO = Path(__file__).resolve().parents[2]
MODEL = "stabilityai/stable-diffusion-xl-base-1.0"
# algemene uitsluitingen: tijdfouten uit het onderzoek (H 2.1) en wat AI vaak verkeerd doet
NEG_ALGEMEEN = ("modern, glass windows, wind tower, badgir, colorful tiles everywhere, blue dome, minaret, electric light, "
                "cars, asphalt, text, watermark, signature, logo, people, fantasy castle, cartoon, anime, blurry, lowres")
ONDERWERPEN = {
    # v2 (2026-12-02): v1 was te lang (CLIP leest maar 77 tokens) en gaf lemen klompen; kort, belangrijkste eerst
    # Mahrokh in tien versies (2026-12-03; V17 B): kleding uit HUIZEN_RANGEN_KLEDING.md [B1][B2]: witte hoofddoek met
    # voorhoofdsband, korte bovenmouwen over lange mouwen, wijde broek, platte donkere schoenen; beheerster: sleutelbos
    "mahrokh": dict(
        prompt=("full body photo of a 48 year old Persian woman innkeeper, 16th century, white headscarf with forehead "
                "band, long madder red robe with short sleeves over long sleeves, sash with keys, wide trousers, flat dark "
                "leather shoes, plain courtyard, realistic photograph"),
        neg="bare hair, gold crown, heavy jewelry, makeup, young girl, veil over face, armor", steps=40, cfg=7.0,
        persoon=True, maat=(832, 1216)),
    # bewoners in tien versies (2026-12-03, onderwerp 4): kleding uit HUIZEN_RANGEN_KLEDING.md [B1][B2] (tulband, lange
    # jas met sjerp, wijde broek, platte schoenen); kort, belangrijkste eerst (77 tokens)
    "yadgar": dict(prompt=("full body photo of a 62 year old Persian water master, 16th century, white turban, long dark "
                           "blue coat with sash, grey beard, wide trousers, leather shoes, holding a measuring stick, "
                           "realistic photograph"), neg="crown, armor, modern", steps=40, cfg=7.0, persoon=True, maat=(832, 1216)),
    "hovsep": dict(prompt=("full body photo of a 55 year old Armenian stable master, 16th century, dark felt cap, brown "
                           "wool coat with leather belt, rolled sleeves, wide trousers, boots, grey moustache, realistic "
                           "photograph"), neg="crown, armor, modern, turban", steps=40, cfg=7.0, persoon=True, maat=(832, 1216)),
    "kamran": dict(prompt=("full body photo of a 16 year old Persian stable boy, 16th century, small cap, short undyed "
                           "linen tunic with rope belt, wide trousers, bare feet, holding a broom, realistic photograph"),
                   neg="crown, armor, modern, beard", steps=40, cfg=7.0, persoon=True, maat=(832, 1216)),
    "golnar": dict(prompt=("full body photo of a 34 year old Persian weaver woman, 16th century, indigo headscarf with "
                           "forehead band, long ochre dress with short over-sleeves, striped apron, wide trousers, "
                           "realistic photograph"), neg="bare hair, crown, jewelry, makeup, veil over face, modern",
                   steps=40, cfg=7.0, persoon=True, maat=(832, 1216)),
    "salim": dict(prompt=("full body photo of a 36 year old Syrian caravan man, 16th century, white turban with tail, "
                          "striped long robe, travel cloak, sash with knife, leather sandals, dusty, realistic photograph"),
                  neg="crown, armor, modern", steps=40, cfg=7.0, persoon=True, maat=(832, 1216)),
    "ahmed": dict(prompt=("full body photo of a 44 year old Turkish silk merchant, 16th century, tall white turban, long "
                          "green silk kaftan with buttons, fur trim, sash, soft yellow leather boots, realistic photograph"),
                  neg="crown, armor, modern", steps=40, cfg=7.0, persoon=True, maat=(832, 1216)),
    "jalal": dict(prompt=("full body photo of a 51 year old Persian farmer, 16th century, simple wrapped turban, faded "
                          "blue knee length tunic, rope belt, wide trousers rolled up, sandals, holding a spade, "
                          "realistic photograph"), neg="crown, armor, modern", steps=40, cfg=7.0, persoon=True, maat=(832, 1216)),
    "karavanserai": dict(
        prompt=("aerial three-quarter view of a square fortified caravanserai, 16th century Persia, limestone and fired "
                "brick walls, one large pointed-arch gateway, inner courtyard with arched rooms, small corner towers, flat "
                "roofs, dry mountain valley, camels at the gate, realistic photograph"),
        neg="melted, blob, mud cave, cave dwelling, ruins", steps=40, cfg=7.0),
    # badhuis (roadmap 2.4b, wens gebruiker 2026-12-02): klein, voor het rijke deel; H 2.5 (kleedruimte, warme ruimte,
    # dakopeningen); geen bekend badhuis nadoen
    "badhuis": dict(
        prompt=("exterior of a small old Persian bathhouse, 16th century, low brick domes with small round skylights, "
                "thick lime-plastered walls, modest arched doorway, smoke from a furnace at the back, terraced mountain "
                "village, dry climate, realistic photograph"),
        neg="tiles everywhere, blue dome, minaret, mosque, palace, ruins, swimming pool", steps=40, cfg=7.0),
    "badhuis_binnen": dict(
        prompt=("interior of a small old Persian bathhouse warm room, 16th century, brick vaults and low dome, round "
                "skylights with light beams through steam, stone benches, plastered walls, simple and modest, realistic "
                "photograph"),
        neg="people, tiles everywhere, swimming pool, modern, gold", steps=40, cfg=7.0),
    # waterplaats (roadmap 2.5): bron, waterhut van de waterbeheerder, half verdiept reservoir (H 2.1, 2.5); geen windtorens
    "waterplaats": dict(
        prompt=("small village water reservoir, 16th century Persia, half sunken cistern with low brick dome, steps down "
                "to the water, small mud brick hut beside it, stone water channel, terraced dry mountain slope, "
                "realistic photograph"),
        neg="wind tower, badgir, swimming pool, fountain, palace, ruins, tiles", steps=40, cfg=7.0),
    # dorpshuis (roadmap 2.4, arme huizen onderaan): H 2.2/2.3, onder dieren en opslag, boven wonen, platte daken
    "dorpshuis": dict(
        prompt=("small terraced mountain village, 16th century Persia, simple two storey mud brick houses, flat earthen "
                "roofs with wooden beams, ground floor stable door, upper floor small windows, roof of one house is "
                "the yard of the next, dry slope, realistic photograph"),
        neg="wind tower, badgir, dome, mosque, palace, ruins, glass windows, tiles", steps=40, cfg=7.0),
    # rijk huis (roadmap 2.4, bovenaan): H 2.3 rijk type: bocht in de ingang, hof met houten galerij, goed steenwerk,
    # klein stuk tegelmozaïek, tuin met water en bomen
    "rijkhuis": dict(
        prompt=("courtyard of a wealthy merchant house, 16th century Persia, mountain town, dressed limestone and brick, "
                "wooden columned veranda on one side, small pool with fruit trees, one modest tile panel above a door, "
                "plastered walls, realistic photograph"),
        neg="palace, mosque, minaret, blue dome, tiles everywhere, modern, glass windows, ruins", steps=40, cfg=7.0),
    # roverskamp (roadmap 2.10): beneden tussen duinen en rotsen; nomadentent (H 2.4), verborgen, geen fantasy-kasteel
    "roverskamp": dict(
        prompt=("hidden camp of mountain bandits, 16th century Persia, three black goat-hair tents under a rock "
                "overhang, small campfire, tethered horses, saddles and sacks, dry rocky gully between sand dunes, "
                "dusk, realistic photograph"),
        neg="castle, fortress, modern tent, nylon, cars, people, soldiers, flags", steps=40, cfg=7.0),
    # rotsgraf in de kloof (roadmap 2.10): oud graf uitgehakt in de rotswand, hoog boven de bodem; geen bekend graf nadoen
    "rotsgraf": dict(
        prompt=("ancient rock-cut tomb high in a narrow canyon wall, simple carved rectangular doorway with a plain "
                "frame and small ledge, weathered limestone cliff, dry gorge floor below, worn footholds, realistic "
                "photograph"),
        neg="columns, temple facade, statues, inscriptions, modern, people, stairs railing", steps=40, cfg=7.0),
}


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "karavanserai"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    spec = ONDERWERPEN[name]
    neg_alg = NEG_ALGEMEEN.replace("people, ", "") if spec.get("persoon") else NEG_ALGEMEEN   # mensen mogen dan wel
    out = REPO / "Saved" / "Concept" / name
    out.mkdir(parents=True, exist_ok=True)
    pipe = StableDiffusionXLPipeline.from_pretrained(MODEL, torch_dtype=torch.float16, variant="fp16", use_safetensors=True)
    pipe.enable_model_cpu_offload()                  # 8 GB videogeheugen
    log = []
    for k in range(n):
        seed = 1535 + k
        t = time.time()
        img = pipe(prompt=spec["prompt"], negative_prompt=", ".join(x for x in (neg_alg, spec["neg"]) if x),
                   num_inference_steps=spec["steps"], guidance_scale=spec["cfg"], width=spec.get("maat", (1216, 832))[0], height=spec.get("maat", (1216, 832))[1],
                   generator=torch.Generator("cpu").manual_seed(seed)).images[0]
        path = out / f"{name}_{seed}.png"
        img.save(path)
        log.append({"model": MODEL, "opdracht": spec["prompt"], "niet": NEG_ALGEMEEN + spec["neg"], "seed": seed,
                    "stappen": spec["steps"], "cfg": spec["cfg"], "bestand": str(path.relative_to(REPO)),
                    "tijd_s": round(time.time() - t, 1)})
        print(f"{path.name}: {time.time() - t:.0f} s", flush=True)
    (out / "opdrachten.json").write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
