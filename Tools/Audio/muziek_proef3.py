"""Proefmuziek ronde 3 met ACE-Step 1.5 (MIT), 2026-12-02, na V11.
V11 (gebruiker): de favorieten zijn `ace_sft_a_thema_hamani_72` en `ace_turbo_a_thema_hamani_1535`; bij de rest "vergeten
de muzikanten de context" als er te veel instrumenten zijn. Daarom: 3-4 instrumenten per stuk, één duidelijke hoofdstem,
een vaste eenvoudige opbouw, en de favorieten als vertrekpunt. Geen artiest-, band- of filmnamen in de opdrachten.

Wat ACE-Step hiervoor heeft (gelezen in de code, zie LUISTERLIJST_PROEF3.md):
- `task_type="repaint"` met `src_audio` en `repainting_end` voorbij het einde = **verlengen** (outpainting; de bron wordt
  rechts met stilte aangevuld, `acestep/core/generation/handler/padding_utils.py`). Het begin blijft gelijk.
- `reference_audio` bij text2music = **klank/stijl van een bestaand stuk** (3 stukken van 10 s uit de referentie,
  `io_audio.py: process_reference_audio`).
- Lagere `lm_temperature` (0.7) = het taalmodel bedenkt minder nieuwe dingen halverwege.

Standen (--dit), allebei in bfloat16 (float16 geeft NaN op deze kaart, zie muziek_proef2.py):
  sft   : acestep-v15-sft, 60 stappen, guidance 7, shift 3; verlengt/gebruikt de sft-favoriet (seed 72)
  turbo : acestep-v15-turbo, 8 stappen, shift 3;            verlengt/gebruikt de turbo-favoriet (seed 1535)
Zo zijn er per stuk twee varianten (een per favoriet).

Gebruik (NIET tegelijk met Unreal):
  C:/Users/<naam>/.ew-tools/ACE-Step-1.5/.venv/Scripts/python.exe Tools/Audio/muziek_proef3.py --dit sft|turbo [--only a,b,c]
Uitvoer: Saved/Muziek/proef3/ace3_<stand>_<naam>_<seed>.wav (niet in git) + ace3_opdrachten.json.
"""
import json
import os
import sys
import time
from pathlib import Path

ACE = Path(os.environ.get("ACE_STEP_DIR", Path.home() / ".ew-tools" / "ACE-Step-1.5"))
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Saved" / "Muziek" / "proef3"
FAV = {"sft": REPO / "Saved/Muziek/proef2/ace_sft_a_thema_hamani_72.wav",
       "turbo": REPO / "Saved/Muziek/proef2/ace_turbo_a_thema_hamani_1535.wav"}
sys.path.insert(0, str(ACE))
os.chdir(ACE)

MODES = {"sft": ("acestep-v15-sft", 60, 7.0, 3.0), "turbo": ("acestep-v15-turbo", 8, 1.0, 3.0)}
NEGATIVE = ("synthesizer, synth pads, chiptune, 8-bit, video game console sound, electronic music, EDM, drum machine, "
            "808, vocals, singing, lo-fi, MIDI sound, thin digital sound, busy arrangement, many instruments")
SPARSE = "sparse arrangement with only these instruments, one clear lead melody, the same theme repeated, live acoustic recording, organic, instrumental"

PIECES = {
    # (a) extend the favourite to ~110 s: regenerate from 50 s (so the seam is new material) up to 110 s
    "a_thema_verlengd": dict(
        task="repaint", start=50.0, end=110.0, seed=1535,
        caption=("cinematic world music, the same calm theme continues: solo duduk melody returns over a low cello "
                 "drone and plucked santur, strings join softly, then a quiet ending on the drone. " + SPARSE),
        lyrics="[Verse - solo duduk plays the main theme again]\n\n[Verse - soft strings support the duduk]\n\n[Outro - drone and santur, fades out]"),
    # (b) action in the same sound world, with the favourite as reference
    "b_actie": dict(
        task="text2music", duration=60, bpm=132, keyscale="D minor", timesignature="4", seed=7,
        caption=("tense driving action music in the same sound world: frame drums and darbuka in a fast steady pattern, "
                 "low cellos playing a short repeating ostinato, one distorted electric guitar doubling the ostinato, "
                 "solo duduk with a short urgent version of the theme. " + SPARSE),
        lyrics="[Intro - frame drums alone]\n\n[Verse - cello ostinato and guitar join]\n\n[Chorus - duduk plays the theme over the ostinato]\n\n[Outro - drums stop, one last hit]"),
    # (c) quiet night in the same sound world, with the favourite as reference
    "c_nacht": dict(
        task="text2music", duration=60, bpm=56, keyscale="D minor", timesignature="3", seed=2026,
        caption=("quiet night music in the same sound world, very calm and intimate: soft solo duduk melody, gentle "
                 "plucked santur, low cello drone, lots of space and silence between phrases. " + SPARSE),
        lyrics="[Intro - cello drone alone]\n\n[Verse - solo duduk, slow and soft]\n\n[Verse - santur answers the duduk]\n\n[Outro - drone fades out]"),
}


def main():
    from loguru import logger
    from acestep import gpu_config
    import acestep.core.generation.handler.init_service_orchestrator as orch
    gpu_config.cuda_supports_bfloat16 = orch.gpu_config.cuda_supports_bfloat16 = lambda *a, **k: True  # bfloat16
    from acestep.handler import AceStepHandler
    from acestep.llm_inference import LLMHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music

    arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    only = arg("--only").split(",") if arg("--only") else None
    mode = arg("--dit", "sft")
    DIT, STEPS, GUIDANCE, SHIFT = MODES[mode]
    fav = FAV[mode]
    if not fav.exists():
        raise SystemExit(f"favoriet ontbreekt: {fav}")
    OUT.mkdir(parents=True, exist_ok=True)
    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=str(ACE), config_path=DIT, device="cuda", offload_to_cpu=True)
    if not ok:
        raise SystemExit(f"DiT niet geladen: {msg}")
    lm = LLMHandler()
    lm_name = "acestep-5Hz-lm-1.7B"
    msg, ok = lm.initialize(checkpoint_dir=str(ACE / "checkpoints"), lm_model_path=lm_name, backend="pt",
                            device="cuda", offload_to_cpu=True, dtype=None)
    if not ok:
        raise SystemExit(f"LM niet geladen: {msg}")
    logf = OUT / "ace3_opdrachten.json"
    log = json.loads(logf.read_text(encoding="utf-8")) if logf.exists() else []
    for name, p in PIECES.items():
        if only and not any(name.startswith(o) for o in only):
            continue
        t1, seed = time.time(), p["seed"]
        common = dict(caption=p["caption"], lyrics=p["lyrics"], instrumental=True, inference_steps=STEPS,
                      guidance_scale=GUIDANCE, shift=SHIFT, infer_method="ode", seed=seed)
        if p["task"] == "repaint":
            params = GenerationParams(task_type="repaint", src_audio=str(fav), repainting_start=p["start"],
                                      repainting_end=p["end"], chunk_mask_mode="explicit", **common)
        else:
            params = GenerationParams(task_type="text2music", reference_audio=str(fav), bpm=p["bpm"],
                                      keyscale=p["keyscale"], timesignature=p["timesignature"], duration=p["duration"],
                                      thinking=True, use_cot_caption=False, use_cot_metas=False, use_cot_language=False,
                                      lm_negative_prompt=NEGATIVE, lm_cfg_scale=2.5, lm_temperature=0.7, **common)
        res = generate_music(dit, lm, params=params,
                             config=GenerationConfig(batch_size=1, audio_format="wav", use_random_seed=False, seeds=[seed]),
                             save_dir=str(OUT))
        final = []
        for k, a in enumerate(res.audios if res.success else []):
            src = a.get("path")
            if src and Path(src).exists():
                dst = OUT / f"ace3_{mode}_{name}_{seed}{'' if k == 0 else f'_{k}'}.wav"
                Path(src).replace(dst)
                final.append(str(dst.relative_to(REPO)))
        log = [e for e in log if not (e["naam"] == name and e["dit"] == DIT)]
        log.append({"naam": name, "taak": p["task"], "dit": DIT, "dtype": str(dit.dtype), "lm": lm_name,
                    "stappen": STEPS, "guidance": GUIDANCE, "shift": SHIFT, "bron_of_referentie": str(fav.relative_to(REPO)),
                    "opdracht": p["caption"], "secties": p["lyrics"], "negatief_lm": NEGATIVE,
                    **{k: p[k] for k in ("start", "end", "bpm", "keyscale", "timesignature", "duration") if k in p},
                    "seed": seed, "bestanden": final, "gelukt": res.success, "tijd_s": round(time.time() - t1, 1),
                    "melding": "" if res.success else res.status_message})
        logf.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
        logger.info(f"{name} ({mode}): {'goed' if res.success else 'MISLUKT'} in {time.time() - t1:.0f} s -> {final}")


if __name__ == "__main__":
    main()
