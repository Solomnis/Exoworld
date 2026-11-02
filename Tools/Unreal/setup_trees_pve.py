"""Bomen en hagen (1535) uit de Procedural Vegetation Editor.

Per variant: het voorbeeld-PV-asset van Epic kopieren naar Content/Exoworld/Era1500/Vegetation/Trees/PV,
groeiparameters aanpassen (zaadje, cycli, ...) en exporteren met ons commando `ew.PVExport`
(plugin Plugins/EWVegetationTools). De export loopt asynchroon in de editor; klaar = logregel
"[EW] PVExport klaar". Met --quit sluit de editor zich als alles klaar is.

Draaien (editor dicht):
    UnrealEditor.exe <uproject> -ExecutePythonScript="<repo>/Tools/Unreal/setup_trees_pve.py --quit"
Alleen bepaalde varianten:  --only SM_Boom_Test,SM_Eik_A
"""
import sys

import unreal

PV_DIR = "/Game/Exoworld/Era1500/Vegetation/Trees/PV"
OUT_DIR = "/Game/Exoworld/Era1500/Vegetation/Trees"

SAMPLES = {
    "tree01": "/ProceduralVegetationEditor/SampleAssets/StarterContent/DeciduousTree_01/PVE_Sample_Deciduous_Tree_01",
    "shrub01": "/ProceduralVegetationEditor/SampleAssets/StarterContent/Deciduous_Shrub_01/PVE_Sample_Deciduous_Shrub_01",
}

# name = naam van de geexporteerde mesh; overrides = "Node.Pad=Waarde" (geen spaties), zie ew.PVInfo
VARIANTS = [
    dict(name="SK_Boom_Test", src="tree01", overrides=[]),
]


def run():
    args = sys.argv[1:]
    only = None
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))

    lib = unreal.EditorAssetLibrary
    # bij het opstarten (-EWExec) is de asset-registry nog aan het scannen
    unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
    if not lib.does_directory_exist(PV_DIR):
        lib.make_directory(PV_DIR)

    count = 0
    for v in VARIANTS:
        if only and v["name"] not in only:
            continue
        dst = f"{PV_DIR}/PV_{v['name'].split('_', 1)[1]}"
        # bestaat de kopie al, dan die hergebruiken (de wijzigingen hieronder zijn absolute waarden);
        # verwijderen lukt bij het opstarten niet betrouwbaar
        if unreal.load_asset(dst) is None and not lib.duplicate_asset(SAMPLES[v["src"]], dst):
            unreal.log_error(f"[EW] kopie mislukt: {SAMPLES[v['src']]} -> {dst}")
            continue
        cmd = " ".join(["ew.PVExport", dst, OUT_DIR, v["name"], v.get("type", "")] + v["overrides"])
        unreal.log(f"[EW] {cmd}")
        unreal.SystemLibrary.execute_console_command(None, cmd)
        count += 1

    unreal.log(f"[EW] setup_trees_pve: {count} variant(en) in de wachtrij")
    if "--quit" in args:
        unreal.SystemLibrary.execute_console_command(None, "ew.PVQuitWhenDone")


run()
