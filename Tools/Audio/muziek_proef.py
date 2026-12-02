"""Proefmuziek met ACE-Step 1.5 (MIT; muziek commercieel bruikbaar volgens de modelkaart), 2026-12-02.
Wens gebruiker: filmisch met een wereldorkest; bij actie rock met Midden-Oosterse klanken (docs/research/MUZIEK_AI.md).
Geen artiestennamen of bestaande nummers in de opdrachten: alleen klank, instrumenten en sfeer.

Gebruik (venv van ACE-Step, buiten OneDrive; niet tegelijk met Unreal):
  C:/Users/<naam>/.ew-tools/ACE-Step-1.5/.venv/Scripts/python.exe Tools/Audio/muziek_proef.py [--only naam]
Uitvoer: Saved/Muziek/proef/<naam>_<seed>.wav (niet in git) + opdrachten.json (opdracht, seed, model, duur).
"""
import json
import os
import sys
import time
from pathlib import Path

ACE = Path(os.environ.get("ACE_STEP_DIR", Path.home() / ".ew-tools" / "ACE-Step-1.5"))
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Saved" / "Muziek" / "proef"
sys.path.insert(0, str(ACE))
os.chdir(ACE)

PIECES = {
    "thema_hamani": dict(
        caption=("cinematic orchestral world music, slow build, wide string section, low brass, deep taiko-like drums, "
                 "wordless choir, solo duduk melody, santur arpeggios, frame drum, warm and hopeful, then heroic, "
                 "film score, instrumental"),
        bpm=72, duration=60, seed=1535),
    "actie_karavaanland": dict(
        caption=("intense action music, heavy distorted electric guitars and pounding drums in fast odd meter 7/8, "
                 "phrygian dominant scale, oud and duduk solo breaks, frame drums, sudden stops, aggressive and urgent, "
                 "instrumental, no vocals"),
        bpm=150, duration=60, seed=7),
    "nacht_hadem": dict(
        caption=("quiet night ambience music, small chamber ensemble, soft strings, recorder and lute, distant church "
                 "bell, calm and slightly mysterious, medieval European town at night, instrumental"),
        bpm=60, duration=60, seed=2026),
}


def main():
    from loguru import logger
    from acestep.handler import AceStepHandler
    from acestep.llm_inference import LLMHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music

    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=str(ACE), config_path="acestep-v15-turbo", device="auto",
                                     offload_to_cpu=True)          # 8 GB: modeldelen naar het werkgeheugen
    if not ok:
        raise SystemExit(f"DiT niet geladen: {msg}")
    lm = LLMHandler()
    msg, ok = lm.initialize(checkpoint_dir=str(ACE / "checkpoints"), lm_model_path="acestep-5Hz-lm-0.6B", backend="pt",
                            device="auto", offload_to_cpu=True, dtype=None)
    if not ok:
        raise SystemExit(f"LM niet geladen: {msg}")
    logger.info(f"geladen in {time.time() - t0:.0f} s")
    log = []
    for name, p in PIECES.items():
        if only and name not in only:
            continue
        t1 = time.time()
        params = GenerationParams(task_type="text2music", caption=p["caption"], lyrics="[Instrumental]",
                                  instrumental=True, bpm=p["bpm"], duration=p["duration"], inference_steps=8,
                                  guidance_scale=1.0, seed=p["seed"])
        res = generate_music(dit, lm, params=params, config=GenerationConfig(batch_size=1, audio_format="wav",
                                                                             use_random_seed=False, seeds=[p["seed"]]),
                             save_dir=str(OUT))
        paths = [a.get("path") for a in res.audios] if res.success else []
        final = []
        for k, src in enumerate(paths):
            if src and Path(src).exists():
                dst = OUT / f"{name}_{p['seed']}{'' if k == 0 else f'_{k}'}.wav"
                Path(src).replace(dst)
                final.append(str(dst.relative_to(REPO)))
        log.append({"naam": name, "model": "acestep-v15-turbo + 5Hz-lm-0.6B", "opdracht": p["caption"], "bpm": p["bpm"],
                    "duur_s": p["duration"], "seed": p["seed"], "bestanden": final, "gelukt": res.success,
                    "tijd_s": round(time.time() - t1, 1), "melding": "" if res.success else res.status_message})
        logger.info(f"{name}: {'goed' if res.success else 'MISLUKT'} in {time.time() - t1:.0f} s -> {final}")
    (OUT / "opdrachten.json").write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
