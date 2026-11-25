# MotionBricks en GR00T Whole-Body Control: wat kunnen we gebruiken? (2026-11-25)

De gebruiker downloadde `motionbricks-main` en `GR00T-WholeBodyControl-main` (C:\Users\jerem\Downloads, kopie op E:\) met
de vraag "kijk wat je kan gebruiken". Gelezen (README, model card, docs); nog niets uitgevoerd.

## GR00T Whole-Body Control — niet voor het spel
Code en checkpoints voor het besturen van humanoïde **robots** (RL-controllers, IsaacLab, Unitree G1). De map
`motionbricks/` daarin is de oudere G1-robotpreview van MotionBricks. Voor Exoworld niet bruikbaar.

## MotionBricks — wel bruikbaar
- **Wat het is:** een generatief model (NVIDIA, SIGGRAPH 2026) dat beweging maakt **tussen houdingen**: context = de vier
  laatste houdingen, doel = 1-4 houdingen; het bepaalt zelf de duur en het pad (0,6-1,9 s per stap, aan elkaar te
  rijgen). Getraind op **echte mocap** (Bones RigPlay 1), dus realistischer dan tekst-naar-beweging (Kimodo).
- **Kan:** lopen/rennen/stoppen/zijwaarts/hurken, over iets heen (vault), bukken, **gaan zitten** (Smart Primitives
  rond een voorwerp), en **loopstijlen**: Skipping, Vogue, **Injured Torso, Injured Leg** (moe/gewond), Zombie, Combat.
- **Skelet:** SOMA, 30 gewrichten, BVH — **hetzelfde skelet als Kimodo** (`Kimodo-SOMA-RP-v1.2`), dus onze keten
  `bvh_to_fbx.py` -> `setup_kimodo_retarget.py` (SOMA -> UEFN-mannequin) is te hergebruiken.
- **Licentie:** model = NVIDIA Open Model Agreement (**commercieel toegestaan**), code = Apache 2.0, docs CC-BY-4.0.
  **Niet** in het spel: de meegeleverde voorbeeldclips (Bones BVH) = NVIDIA Sample Data Evaluation License (alleen
  evalueren). Doelhoudingen moeten dus uit onze eigen animaties komen (GASP, gekochte mocap, eigen opnames).
- **Wat er ontbreekt in de zip:** de ONNX-modellen zijn Git LFS-verwijzingen (SOMA fp16 = 380 MB). Ophalen met
  `git clone` + `git lfs pull` (of `hf download nvidia/MotionBricks --include "soma/*"` + de exporter).
- **Draait op:** TensorRT (NVIDIA-GPU); getest op een RTX 4090; onze RTX 2070 SUPER (8 GB) zou voor offline maken
  moeten werken ❓ (eerste start bouwt een TensorRT-plan, een paar minuten).
- **Uitvoer:** een `AnimationBuffer` (zelfde soort als ingelezen BVH); een BVH-schrijver zit er niet in -> zelf maken.

## Hoe we het inzetten (voorstel)
1. **Offline als animatiemaker** (nu): `C:/ExoTools/motionbricks` (eigen uv-omgeving, zoals Kimodo), een script
   `Tools/Animation/motionbricks_make.py` dat beweging genereert tussen onze eigen doelhoudingen en als BVH opslaat;
   daarna de Kimodo-keten (FBX, retarget naar de mannequin, lus maken).
   Eerste doelen: **gaan zitten / opstaan op een bank** (overgang die we nu missen), **lopen met Injured Torso/Leg** als
   "moe/somber lopen" (stemming in het lopen), **varianten van stoppen en draaien**.
2. **Realtime in Unreal** (later, groot): ONNX via Unreal NNE of de Fab-plugin "MotionBricks Ti Bridge" (UE 5.8, losse
   Studio-app); voor NPC-overgangen en interacties zonder vooraf gemaakte clips. Eerst de kwaliteit offline beoordelen.

## Stand 2026-11-25 (avond)
- Geïnstalleerd: `C:/ExoTools/motionbricks` (git clone, `GIT_LFS_SKIP_SMUDGE=1`, daarna `git lfs pull --include
  "motionbricks/assets/onnx/soma/*fp16*"` = 363 MB, en voor evaluatie `assets/motions/soma/**,motionbricks/assets/human/**`),
  `uv sync` (TensorRT 10.8, Warp 1.17).
- `Tools/Animation/motionbricks_make.py`: context/doelhoudingen uit BVH-clips -> MotionBricks (fp16) -> BVH (header van
  de bronclip, Root nul, Euler-volgorde uit de kanalen, scipy). **Werkt op de RTX 2070 SUPER**: loopclip, twee doelen ->
  76 frames (26 + 50). Voorbeeldstrip (`preview_motion.py`) toont de beweging, maar die camera is voor bewegingen op de
  plek (Kimodo); de figuur loopt uit beeld. Volgende: door de Kimodo-keten naar de mannequin en in Unreal bekijken;
  daarna eigen doelhoudingen (geen Bones-clips in het spel).
- **Keten tot de mannequin werkt:** `bvh_to_fbx.py -- Saved/MotionBricks/mb_test_walk.bvh Saved/Kimodo` (76 beelden, 78
  botten) -> editor `py @Tools/Unreal/setup_kimodo_retarget.py --only mb_test_walk` -> `AS_KM_mb_test_walk`; meting
  (Saved/anim_houding_kimodo.txt): 2,5 s, heup 91-98 cm, 4,4 m afgelegd (~1,8 m/s), handen 84-103 cm, voeten min 11-24 cm.
- **Waar komen onze eigen doelhoudingen vandaan?** MotionBricks heeft SOMA-houdingen nodig die we mogen gebruiken. Beste
  bron: **Kimodo** (SOMA, commercieel toegestaan): Kimodo maakt de sleutelhoudingen uit tekst ("zit op een bank",
  "ligt op zijn zij in een bed", "staat moe met hangende schouders"), MotionBricks maakt daar realistische (mocap-)
  overgangen tussen. Zo omzeilen we dat Kimodo-bewegingen als geheel onrealistisch ogen. Alternatief: GASP- of gekochte
  UEFN-animaties terug naar SOMA retargeten (UEFN -> SOMA in Unreal, export FBX -> BVH).

## Bronnen
- README en docs in de download (`docs/soma_model.md`, `docs/runtime_api.md`, `docs/scene_preview.md`)
- https://nvlabs.github.io/motionbricks/ ; https://arxiv.org/abs/2604.24833
- https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-agreement/
