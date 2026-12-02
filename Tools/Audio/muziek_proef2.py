"""Proefmuziek ronde 2 met ACE-Step 1.5 (MIT), 2026-12-02, na V10 ("klinkt 8-bit en synthesizerachtig").
Brieven: docs/design/muziek/BRIEF_A/B/C_*.md. Geen artiest-, band- of filmnamen in de opdrachten.

Verschil met muziek_proef.py (turbo, 8 stappen, shift 1.0 (te laag; de documentatie raadt 3.0 aan), 0,6B-taalmodel):
- Twee standen (--dit):
  * `sft` (standaard): DiT `acestep-v15-sft` (volgens de makers meer detail en betere opdrachtvolging; ondersteunt CFG),
    60 stappen, guidance 7.0, shift 3.0, ODE. Download: `acestep-download --model acestep-v15-sft --skip-main`
    (4,8 GB, MIT).
  * `turbo`: `acestep-v15-turbo`, 8 stappen, shift 3.0 (snel).
- **bfloat16 afgedwongen.** ACE-Step kiest op de RTX 2070 Super (pre-Ampere) float16. Getest 2026-12-02: in float16 geeft
  het sft-model altijd NaN (ook guidance 3 / shift 1), en turbo geeft NaN zodra er sectielabels in het lyrics-veld staan.
  bfloat16 heeft het bereik van float32 en werkt op deze kaart (langzamer per stap dan float16, maar ~1 min per stuk van
  60 s met 60 stappen). float32 op de CPU werkt ook maar duurt ~20 min per stuk en past krap in 16 GB RAM.
- Taalmodel `acestep-5Hz-lm-1.7B` (zat al in het hoofdpakket), backend pt; valt terug op 0.6B bij een fout.
- Negatieve opdracht voor het taalmodel (synth, chiptune, 8-bit, electronic ...) met lm_cfg_scale 2.5.
- De opdracht (caption) wordt niet door het taalmodel herschreven (use_cot_caption=False), zodat "live acoustic
  recording" en de instrumenten blijven staan. Opbouw per deel via sectielabels in het lyrics-veld ([Intro - ...]).

Gebruik (venv van ACE-Step, buiten OneDrive; NIET tegelijk met Unreal, 8 GB VRAM):
  C:/Users/<naam>/.ew-tools/ACE-Step-1.5/.venv/Scripts/python.exe Tools/Audio/muziek_proef2.py [--dit sft|turbo] [--only a,b,c] [--lm 0.6B] [--seeds 1]
Uitvoer: Saved/Muziek/proef2/ace_<stand>_<naam>_<seed>.wav (niet in git) + ace_opdrachten.json.
"""
import json
import os
import sys
import time
from pathlib import Path

ACE = Path(os.environ.get("ACE_STEP_DIR", Path.home() / ".ew-tools" / "ACE-Step-1.5"))
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Saved" / "Muziek" / "proef2"
sys.path.insert(0, str(ACE))
os.chdir(ACE)

MODES = {  # dit model, device, steps, guidance, shift
    "sft": ("acestep-v15-sft", "cuda", 60, 7.0, 3.0),
    "turbo": ("acestep-v15-turbo", "cuda", 8, 1.0, 3.0),
}
NEGATIVE = ("synthesizer, synth pads, chiptune, 8-bit, video game console sound, electronic music, EDM, drum machine, "
            "808, auto-tune, vocals, singing, lo-fi, MIDI sound, thin digital sound")

PIECES = {
    "a_thema_hamani": dict(
        caption=("cinematic world orchestra film score, live acoustic recording of real musicians in a warm natural "
                 "concert hall, solo duduk melody with breathy vibrato, plucked santur and oud, frame drum played by hand, "
                 "cello and double bass drone, string section, French horns, timpani, slow build from lonely to a wide "
                 "hopeful climax, dorian mode, organic, expressive, instrumental"),
        lyrics=("[Intro - low cello drone, plucked santur, soft frame drum]\n\n"
                "[Verse - solo duduk melody, lonely and free]\n\n"
                "[Build - strings take the melody, French horns, timpani]\n\n"
                "[Climax - full orchestra, melody in octaves, big drums]\n\n"
                "[Outro - solo duduk returns over the drone, fades]"),
        bpm=72, keyscale="D minor", timesignature="4", seeds=[1535, 72]),
    "b_actie_karavaanland": dict(
        caption=("aggressive Middle Eastern rock, live band recorded in a room, two heavy distorted electric guitars with "
                 "palm-muted riffs, bass guitar, live acoustic drum kit, darbuka and frame drums, fast oud runs, duduk "
                 "interlude, brass stabs, odd meter 7/8, phrygian dominant scale, sudden stops, raw and driving, "
                 "organic, instrumental"),
        lyrics=("[Intro - darbuka and frame drum in 7/8, muted oud, low drone]\n\n"
                "[Riff - heavy distorted guitars and live drums enter]\n\n"
                "[Instrumental - brass stabs, fast oud runs between the riffs]\n\n"
                "[Break - sudden stop, solo duduk and frame drum]\n\n"
                "[Riff - full band, timpani, last wave]\n\n"
                "[Outro - three hard hits, ringing guitar]"),
        bpm=160, keyscale="E minor", timesignature="", seeds=[7, 160]),
    "c_nacht_hadem": dict(
        caption=("quiet renaissance chamber music at night, solo lute with gentle broken chords, alto recorder melody, "
                 "viola da gamba, intimate live acoustic recording in a small wooden room, distant church bell, calm and "
                 "slightly mysterious, slow and free, dorian mode, organic, instrumental"),
        lyrics=("[Intro - distant church bell, low viola da gamba note]\n\n"
                "[Verse - solo lute, slow broken chords]\n\n"
                "[Verse - alto recorder takes the melody, lute accompanies, second gamba]\n\n"
                "[Outro - lute alone, open fifth, distant bell]"),
        bpm=54, keyscale="D minor", timesignature="3", seeds=[2026, 54]),
}


def main():
    from loguru import logger
    from acestep.handler import AceStepHandler
    from acestep.llm_inference import LLMHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music

    arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    only = arg("--only").split(",") if arg("--only") else None
    lm_name = "acestep-5Hz-lm-" + arg("--lm", "1.7B")
    mode = arg("--dit", "sft")
    DIT, DEV, STEPS, GUIDANCE, SHIFT = MODES[mode]
    nseeds = int(arg("--seeds", "1"))
    lm_offload = True  # DiT (4.8 GB) + LM 1.7B do not both fit in 8 GB: models take turns on the GPU
    # Force bfloat16 instead of float16 on this pre-Ampere GPU (float16 overflows to NaN, see above)
    from acestep import gpu_config
    import acestep.core.generation.handler.init_service_orchestrator as orch
    gpu_config.cuda_supports_bfloat16 = orch.gpu_config.cuda_supports_bfloat16 = lambda *a, **k: True
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=str(ACE), config_path=DIT, device=DEV, offload_to_cpu=True)
    if not ok:
        raise SystemExit(f"DiT niet geladen: {msg}")
    lm = LLMHandler()
    msg, ok = lm.initialize(checkpoint_dir=str(ACE / "checkpoints"), lm_model_path=lm_name, backend="pt",
                            device="cuda", offload_to_cpu=lm_offload, dtype=None)
    if not ok:
        logger.warning(f"{lm_name} niet geladen ({msg}); terugval op 0.6B")
        lm_name = "acestep-5Hz-lm-0.6B"
        msg, ok = lm.initialize(checkpoint_dir=str(ACE / "checkpoints"), lm_model_path=lm_name, backend="pt",
                                device="cuda", offload_to_cpu=lm_offload, dtype=None)
        if not ok:
            raise SystemExit(f"LM niet geladen: {msg}")
    logger.info(f"geladen in {time.time() - t0:.0f} s ({DIT} + {lm_name})")
    logf = OUT / "ace_opdrachten.json"
    log = json.loads(logf.read_text(encoding="utf-8")) if logf.exists() else []
    for name, p in PIECES.items():
        if only and not any(name.startswith(o) for o in only):
            continue
        for seed in p["seeds"][:nseeds]:
            t1 = time.time()
            lyrics = p["lyrics"]
            params = GenerationParams(
                task_type="text2music", caption=p["caption"], lyrics=lyrics, instrumental=True,
                bpm=p["bpm"], keyscale=p["keyscale"], timesignature=p["timesignature"], duration=60,
                inference_steps=STEPS, guidance_scale=GUIDANCE, shift=SHIFT, infer_method="ode", seed=seed,
                thinking=True, use_cot_caption=False, use_cot_metas=False, use_cot_language=False,
                lm_negative_prompt=NEGATIVE, lm_cfg_scale=2.5, lm_temperature=0.85)
            res = generate_music(dit, lm, params=params,
                                 config=GenerationConfig(batch_size=1, audio_format="wav", use_random_seed=False,
                                                         seeds=[seed]),
                                 save_dir=str(OUT))
            final = []
            for k, a in enumerate(res.audios if res.success else []):
                src = a.get("path")
                if src and Path(src).exists():
                    dst = OUT / f"ace_{mode}_{name}_{seed}{'' if k == 0 else f'_{k}'}.wav"
                    Path(src).replace(dst)
                    final.append(str(dst.relative_to(REPO)))
            log = [e for e in log if not (e["naam"] == name and e["seed"] == seed and e.get("dit") == DIT)]
            log.append({"naam": name, "dit": DIT, "dtype": str(dit.dtype), "lm": lm_name, "stappen": STEPS, "guidance": GUIDANCE, "shift": SHIFT,
                        "opdracht": p["caption"], "secties": lyrics, "negatief_lm": NEGATIVE, "bpm": p["bpm"],
                        "toonsoort": p["keyscale"], "maat": p["timesignature"], "duur_s": 60, "seed": seed,
                        "bestanden": final, "gelukt": res.success, "tijd_s": round(time.time() - t1, 1),
                        "melding": "" if res.success else res.status_message})
            logf.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
            logger.info(f"{name} seed {seed}: {'goed' if res.success else 'MISLUKT'} in {time.time() - t1:.0f} s -> {final}")


if __name__ == "__main__":
    main()
