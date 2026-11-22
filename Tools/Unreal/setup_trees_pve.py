"""Bomen en hagen (1535) uit de Procedural Vegetation Editor (PVE).

Stappen (alles opnieuw te maken; Content/ staat niet in git):
  1. bladtexturen + schors:  python Tools/Vegetation/make_leaves.py, python Tools/Terrain/download_ground_textures.py --schors
  2. bladtakjes:             blender -b --factory-startup -P Tools/Blender/generators/twigs_1535.py
                             Tools/Scripts/Export-BlenderAssets.ps1 -Path Art/Blender/Era1500/Vegetation/Twijgen_1535.blend
  3. dit script (editor dicht):
       UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_trees_pve.py --quit"
     - importeert de bladtexturen (VT, zoals de PVE-voorbeelden), maakt MI_Blad_/MI_Twijg_/MI_Schors_<Soort>
       (kinderen van de PVE-voorbeeldmaterialen, master MA_Foliage_Trees) en importeert de takjes SM_Twijg_*;
     - kopieert per variant het voorbeeld-PV-asset (boom of struik), zet soortparameters (groei, takjes, schors)
       via een wijzigingsbestand in Saved/EWTrees, bakt de stamtexturen en exporteert met `ew.PVExport`
       (plugin Plugins/EWVegetationTools). Klaar = "[EW] PVExport wachtrij leeg"; met --quit sluit de editor dan.
Opties: --only SK_Eik_A,SK_Beuk_A   --skip-prepare (geen import van texturen/takjes)   --sweep (proefreeks SWEEP)
        --static (zelfde bomen als StaticMesh SM_<Soort>_<X>: verre bomen zonder wind)
"""
import runpy
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
VEG = "/Game/Exoworld/Era1500/Vegetation"            # hier zet import_assets.py de takjes (SM_Twijg_*)
BASE = f"{VEG}/Trees"
PV_DIR = f"{BASE}/PV"
TEX_DIR = f"{BASE}/Textures"
MAT_DIR = f"{BASE}/Materials"
WORK_REL = "Saved/EWTrees"                            # relatief aan de projectmap (ew.PVExport @pad)

PVE = "/ProceduralVegetationEditor/SampleAssets/StarterContent"
SAMPLES = {
    "boom": f"{PVE}/DeciduousTree_01/PVE_Sample_Deciduous_Tree_01",
    "struik": f"{PVE}/Deciduous_Shrub_01/PVE_Sample_Deciduous_Shrub_01",
}
PARENT_LEAF = f"{PVE}/DeciduousTree_01/Materials/MI_LeafTree_01_Foliage"
PARENT_TWIG = f"{PVE}/DeciduousTree_01/Materials/MI_LeafTree_01_Bark"
PARENT_BARK = f"{PVE}/DeciduousTree_01/Materials/MI_PVE_Tree_01_Bark"

# schors per soort (Art/Textures/Shared/Schors/<map>/<map>_diff_2k / _nor_dx_2k)
BARK = {
    "Eik": "jolcham_oak_bark_01",
    "Beuk": "japanese_hackberry_bark",
    "Berk": "berk_afgeleid",
    "Hazelaar": "sakura_bark",
    "Meidoorn": "trident_maple_bark",
    "Appel": "japanese_hackberry_bark",     # grijsbruin, licht schilferend (2026-11-20, boomgaard)
    # 2026-11-21 (roadmap "Biodiversiteit"): vlier = PVE-struik; wilg alleen voor blad/twijg-materialen van de knotwilg
    # (eigen generator knotwilg_1535.py, stam met MI_Schors)
    "Vlier": "japanese_hackberry_bark",     # grijsbruin met kurkachtige lenticellen
    "Wilg": "jolcham_oak_bark_01",          # diep gegroefd (niet gebakken: geen PVE-variant)
}
SOORTEN = list(BARK)

G = "ProceduralVegetationGrower_0.GrowerParams"   # hoofd-groeier van de boomgraaf
CYC = "CreateConstant_0.AttributeTypes.DoubleValue"   # groeicycli (MainGrowerCycles), standaard 45
# Soortparameters (eerste afstelling 2026-11-02, op het oog bij te stellen):
#  eik  : breed, knoestig, zware vrijwel horizontale gesteltakken, lage stam
#  beuk : hoog, dichte koepel, sterke topgroei, gladde stam
#  berk : slank, smalle kroon, dunne hangende twijgen
# 2026-11-02 na de eerste opname: eik was 10,6 m en te ijl -> hoger, dikkere stam, twijgen dichter op elkaar
SPECIES_TREE = {
    "Eik": [f"{G}.Phyllotaxy.AxilAngle=55", f"{G}.BranchPhyllotaxy.AxilAngle=65",
            f"{G}.Phototropism.Apical=0.10", f"{G}.Phototropism.Axillary=0.25",
            f"{G}.BranchPhototropism.Axillary=0.45", f"{G}.Bifurcation.SplitAngle=75",
            f"{G}.BranchBifurcation.SplitAngle=70", f"{G}.GravityParams.GravitationalForce=4.0",
            f"{G}.TrunkGrowth.IncrementalRadius=0.006", f"{G}.TrunkGrowth.PlantTargetLength=26",
            "PVFoliageDistributorSettings.HormoneBasedSettings.DistributionSettings.InstanceSpacing=0.18",
            # proefreeks 2026-11-02 (O5): zijtakken onbeperkt en uitwaaierend, 65 cycli -> ~15 m hoog, ~14 m breed
            f"{G}.TrunkGrowth.BranchTargetLength=0", f"{G}.TrunkGrowth.BranchScale=1.25",
            f"{G}.Phyllotaxy.AxilAngle=65", f"{CYC}=65"],
    "Beuk": [f"{G}.Phyllotaxy.AxilAngle=40", f"{G}.BranchPhyllotaxy.AxilAngle=45",
             f"{G}.TrunkGrowth.IncrementalRadius=0.0038", f"{G}.Foliage.Density=6",
             # proefreeks 2026-11-02 (B5): dichte gesloten kroon, ~16 m hoog, ~13 m breed
             f"{G}.Phototropism.LightRequirement=0.15", f"{G}.TrunkGrowth.BranchScale=1.1",
             f"{G}.TrunkGrowth.BranchTargetLength=0", f"{CYC}=65", "PVFoliageDistributorSettings.HormoneBasedSettings.DistributionSettings.InstanceSpacing=0.08"],
    "Berk": [f"{G}.Phyllotaxy.AxilAngle=30", f"{G}.BranchPhyllotaxy.AxilAngle=35",
             f"{G}.TrunkGrowth.PlantTargetLength=24", f"{G}.Phototropism.Apical=0.35",
             "PVFoliageDistributorSettings.HormoneBasedSettings.DistributionSettings.InstanceSpacing=0.2",
             # proefreeks 2026-11-02 (R2): slank, ~13,5 m hoog, ~8,5 m breed (zwaartekracht 6 liet hem omvallen)
             f"{G}.GravityParams.GravitationalForce=3.4", f"{CYC}=55", f"{G}.Phototropism.LightRequirement=0.30",
             f"{G}.TrunkGrowth.BranchTargetLength=4", f"{G}.TrunkGrowth.IncrementalRadius=0.0028"],
    # struiken (graaf van de voorbeeldstruik; beide groeiers): meidoorn was te ijl voor een haag (2026-11-02)
    # Appel (2026-11-20, boomgaard bij de Verkentoren): hoogstam van ~6 m, korte stam (1,5-2 m), brede ronde kroon met
    # schuin opgaande gesteltakken (gesnoeid), dicht blad; afgeleid van de eik, met minder groeicycli.
    # 2026-11-20 na de eerste opname: ~8 m hoog, ijl, dunne stam (leek op een berk) -> lager (6 cycli minder groei,
    # kortere doellengte), minder topgroei, zwaardere zijtakken die uitwaaieren, dichter blad; in de scatter schaal 0,6-0,8.
    "Appel": [f"{G}.Phyllotaxy.AxilAngle=60", f"{G}.BranchPhyllotaxy.AxilAngle=60",
              f"{G}.Phototropism.Apical=0.05", f"{G}.Phototropism.Axillary=0.30",
              f"{G}.Bifurcation.SplitAngle=70", f"{G}.BranchBifurcation.SplitAngle=60",
              f"{G}.GravityParams.GravitationalForce=4.5", f"{G}.TrunkGrowth.IncrementalRadius=0.0065",
              f"{G}.TrunkGrowth.PlantTargetLength=6", f"{G}.TrunkGrowth.BranchTargetLength=0",
              f"{G}.TrunkGrowth.BranchScale=1.5", f"{G}.Phototropism.LightRequirement=0.08", f"{CYC}=40",
              "PVFoliageDistributorSettings.HormoneBasedSettings.DistributionSettings.InstanceSpacing=0.06"],
    "Meidoorn": ["PVFoliageDistributorSettings.HormoneBasedSettings.DistributionSettings.InstanceSpacing=0.06",
                 "PVGrowerSettings.GrowerParams.Phototropism.LightRequirement=0.2"],
    # Vlier (2026-11-21): losse, iets overhangende struik; geveerde bladeren (SM_Twijg_Vlier) wat ruimer dan de meidoorn
    "Vlier": ["PVFoliageDistributorSettings.HormoneBasedSettings.DistributionSettings.InstanceSpacing=0.09",
              "PVGrowerSettings.GrowerParams.Phototropism.LightRequirement=0.25"],
}

# varianten: (naam, soort, voorbeeld, zaadje)
VARIANTS = [
    ("SK_Eik_A", "Eik", "boom", 1535), ("SK_Eik_B", "Eik", "boom", 2026), ("SK_Eik_C", "Eik", "boom", 1404, [f"{G}.Phototropism.LightRequirement=0.35"]),
    ("SK_Beuk_A", "Beuk", "boom", 1535), ("SK_Beuk_B", "Beuk", "boom", 2026, [f"{G}.Phototropism.LightRequirement=0.10",
                                            f"{G}.TrunkGrowth.BranchScale=1.2", f"{CYC}=70", f"{G}.Phyllotaxy.AxilAngle=45",
                                            f"{G}.Phototropism.Apical=0.2"]),
    ("SK_Berk_A", "Berk", "boom", 1535), ("SK_Berk_B", "Berk", "boom", 2026, [f"{CYC}=60", f"{G}.Phototropism.LightRequirement=0.25",
                                           f"{G}.TrunkGrowth.BranchTargetLength=5", "PVGravitySettings.GravitySettings.Gravity=0.5"]),
    ("SK_Hazelaar_A", "Hazelaar", "struik", 1535), ("SK_Hazelaar_B", "Hazelaar", "struik", 2026),
    ("SK_Appel_A", "Appel", "boom", 1535), ("SK_Appel_B", "Appel", "boom", 2026, [f"{CYC}=38", f"{G}.Bifurcation.SplitAngle=70"]),
    ("SK_Meidoorn_A", "Meidoorn", "struik", 1535), ("SK_Meidoorn_B", "Meidoorn", "struik", 2026),
    ("SK_Vlier_A", "Vlier", "struik", 1535), ("SK_Vlier_B", "Vlier", "struik", 2026),
]

# Proefreeksen (--sweep): (naam, soort, voorbeeld, zaadje, extra wijzigingen bovenop SPECIES_TREE)
# Groottebepalend zijn groeicycli (node CreateConstant_0 = MainGrowerCycles) x SegmentLength; de kroonbreedte vooral
# BranchTargetLength (0 = onbeperkt) en BranchScale (> 1 = zijtakken groeien harder dan de stam: uitwaaieren);
# dichtheid: LightRequirement (lager = meer knoppen lopen uit).
SWEEP = [
    # proefreeksen 2026-11-02: ronde 1-2 eik (O5/O6 gekozen), ronde 3 beuk (B5/B6) en berk (R2/R3); zie SESSION_LOG sessie 12.
    # Nieuwe proef: ("SK_Test_X1", "<Soort>", "boom"|"struik", <zaadje>, ["Node.Pad=Waarde", ...]),
]

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def import_texture(path, kind):
    task = unreal.AssetImportTask()
    task.filename = str(path)
    task.destination_path = TEX_DIR
    task.automated = True
    task.replace_existing = True
    task.save = False
    tools.import_asset_tasks([task])
    tex = eal.load_asset(f"{TEX_DIR}/{path.stem}")
    if kind == "masks":
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("srgb", False)
    tex.set_editor_property("compression_no_alpha", True)
    tex.set_editor_property("virtual_texture_streaming", True)   # zoals de PVE-voorbeelden (VT-samplers)
    eal.save_loaded_asset(tex)
    return tex


def make_mi(name, parent_path, textures):
    path = f"{MAT_DIR}/{name}"
    mi = eal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(
        name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, eal.load_asset(parent_path))
    for param, tex in textures.items():
        mel.set_material_instance_texture_parameter_value(mi, param, tex)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi)
    return mi


def prepare():
    blad = REPO / "Art/Textures/Shared/Blad"
    for soort in SOORTEN:
        ca = import_texture(blad / f"T_Blad_{soort}_CA.png", "color")
        nt = import_texture(blad / f"T_Blad_{soort}_NT.png", "masks")
        make_mi(f"MI_Blad_{soort}", PARENT_LEAF, {"Base Color": ca, "Normal": nt})
        make_mi(f"MI_Twijg_{soort}", PARENT_TWIG, {})
        make_mi(f"MI_Schors_{soort}", PARENT_BARK, {})
    unreal.log("[EW] bladtexturen en materialen klaar")
    saved = sys.argv
    sys.argv = [str(Path(__file__).with_name("import_assets.py")), "--filter", "SM_Twijg_"]
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        sys.argv = saved


def bark_line(soort):
    """TrunkTextureSetupParams: stamtexturen bakken uit onze schors (3 generaties zoals het voorbeeld)."""
    folder = REPO / "Art/Textures/Shared/Schors" / BARK[soort]
    ext = "png" if soort == "Berk" else "jpg"
    diff = (folder / f"{BARK[soort]}_diff_2k.{ext}").as_posix()
    nor = (folder / f"{BARK[soort]}_nor_dx_2k.{ext}").as_posix()
    gens = []
    for dil, xs in ((0.01, 1.1), (0.02, 1.3), (0.03, 0.49)):
        gens.append(f'(Dilation={dil},XScale={xs},Channels=((TextureFilePath=(FilePath="{diff}")),'
                    f'(Channel=Normal,TextureFilePath=(FilePath="{nor}"))))')
    mat = f"/Script/Engine.MaterialInstanceConstant'{MAT_DIR}/MI_Schors_{soort}.MI_Schors_{soort}'"
    return (f'PVTrunkTextureSetupSettings.TrunkTextureSetupParams=(Mode=TextureCreate,AssetNamePrefix="T_Stam_{soort}",'
            f'BakeTextureFolder=(Path="{TEX_DIR}"),bVirtualTexture=True,Material="{mat}",Resolution=Resolution2048,'
            f'Generations=({",".join(gens)}))')


def write_overrides(name, soort, kind, seed, extra=()):
    twigs = ",".join(f'(Mesh="{VEG}/SM_Twijg_{soort}_{i:02d}.SM_Twijg_{soort}_{i:02d}")' for i in (1, 2, 3))
    lines = [f"PVFoliagePaletteSettings.FoliageInfos=({twigs})", bark_line(soort)]
    if kind == "boom":
        lines += [f"{G}.RandomSeed={seed}", f"ProceduralVegetationGrower_3.GrowerParams.RandomSeed={seed}",
                  f"ProceduralVegetationGrower_4.GrowerParams.RandomSeed={seed}",
                  f"PVFoliageDistributorSettings.RandomSeed={seed}"]
        lines += SPECIES_TREE.get(soort, [])
    else:
        lines += [f"PVGrowerSettings.GrowerParams.RandomSeed={seed}", f"PVFoliageDistributorSettings.RandomSeed={seed}"]
        lines += SPECIES_TREE.get(soort, [])
    lines += list(extra)
    folder = REPO / WORK_REL
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return f"{WORK_REL}/{name}.txt"


def run():
    args = sys.argv[1:]
    only = set(args[args.index("--only") + 1].split(",")) if "--only" in args else None
    unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
    for d in (PV_DIR, TEX_DIR, MAT_DIR):
        if not eal.does_directory_exist(d):
            eal.make_directory(d)
    if "--skip-prepare" not in args:
        prepare()

    count = 0
    todo = SWEEP if "--sweep" in args else [v if len(v) == 5 else v + ([],) for v in VARIANTS]
    for name, soort, kind, seed, extra in todo:
        if only and name not in only:
            continue
        dst = f"{PV_DIR}/PV_{name.split('_', 1)[1]}"
        # bestaat de kopie al, dan die hergebruiken (alle wijzigingen zijn absolute waarden)
        if unreal.load_asset(dst) is None and not eal.duplicate_asset(SAMPLES[kind], dst):
            unreal.log_error(f"[EW] kopie mislukt: {SAMPLES[kind]} -> {dst}")
            continue
        rel = write_overrides(name, soort, kind, seed, extra)
        cmd = f"ew.PVExport {dst} {BASE} {name} bake @{rel}"
        if "--static" in args:
            # statische variant (SM_<naam>) voor bomen verder weg: geen botten/wind, goedkoper (zie SESSION_LOG sessie 12)
            cmd = f"ew.PVExport {dst} {BASE} SM_{name.split('_', 1)[1]} static bake @{rel}"
        unreal.log(f"[EW] {cmd}")
        unreal.SystemLibrary.execute_console_command(None, cmd)
        count += 1

    unreal.log(f"[EW] setup_trees_pve: {count} variant(en) in de wachtrij")
    if "--quit" in args:
        unreal.SystemLibrary.execute_console_command(None, "ew.PVQuitWhenDone")


run()
