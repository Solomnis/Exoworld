"""NPC's: BP_EW_NPC (kind van BP_ThirdPersonCharacter, AI-gestuurd, met UEWDailyRoutineComponent) en plaatsing op een kaart.

BP_EW_NPC erft alles van de speler (GASP-animatie, klimmen, uiterlijk-component), maar wordt door een AIController
bestuurd; AEWCharacter zet dan de interactie en de camera-rig uit. Het dagritme komt per geplaatste NPC uit NPCS.
De navmesh wordt alleen rond NPC's gebouwd (navigation invokers, DefaultEngine.ini); dit script zet een grote
NavMeshBoundsVolume op de kaart (altijd geladen).

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_npcs.py --map proving --quit"
  --map proving | hattem   welke kaart (standaard proving = L_Proving_Flat, testopstelling)
Logregels: [EW] npc-setup: ...
"""
import sys

import unreal

ARGS = list(sys.argv)
NPC_DIR = "/Game/Exoworld/Shared/Characters/NPC"
NPC_BP = f"{NPC_DIR}/BP_EW_NPC"
PARENT_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
MAPS = {"proving": "/Game/Exoworld/Maps/Debug/L_Proving_Flat", "hattem": "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"}
LABEL = "EWNPC_"
# Activiteit -> animatie (lus) op de plek; uit de animatiepakketten (compatibel skelet, zie setup_motion_matching.py).
# Werken/Slapen/Thuis: nog geen passende animatie -> gewoon staan.
ACTIVITY_ANIMS = {
    "Kerk": "/Game/CombatMagicAnims/Animations/AS_ChantingPrayer",
    "Drinken": "/Game/FreeAnimationsPack2/Animations/AS_DrinkingWineFromGlass",
}
# Niet gebruiken: AS_AS_BenchConversation3 en (waarschijnlijk) AS_Eats zijn zittend -> NPC "zit" in de lucht (2026-11-06).
# Zitten bij eten/praten komt met Smart Objects (bank/stoel) of eigen staande animaties.
eal = unreal.EditorAssetLibrary
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary

# Per kaart: (naam, uiterlijk (naam in de Appearance-lijst of -1), [(uur, x, y, z, activiteit), ...]) in cm.
NPCS = {
    "proving": [
        ("Testboer", "Taro", [(6.0, 1500, 1500, 100, "Werken"), (12.0, -1500, 1500, 100, "Eten"),
                              (13.0, 1500, -1500, 100, "Werken"), (19.0, -1500, -1500, 100, "Slapen")]),
        ("Testvrouw", "Ada", [(7.0, -1500, -1500, 100, "Markt"), (11.0, 1500, 1500, 100, "Kerk"),
                              (15.0, -1500, 1500, 100, "Thuis")]),
    ],
}


def hattem_npcs():
    """Dagritmes voor Hattem uit blockout.json (RD -> Unreal, z uit de hoogtekaart). Plekken: smidse, herberg, Markt
    (gemiddelde van de kramen), kerk (midden van de rechthoek), een boerderij en huizen rond de Markt als 'thuis'."""
    import json
    import math
    import struct
    from pathlib import Path
    terrain = Path(__file__).resolve().parents[2] / "Art/Terrain/Hattem_1535"
    meta = json.loads((terrain / "heightmap.json").read_text(encoding="utf-8"))
    raw = (terrain / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()
    b = json.loads((terrain / "blockout.json").read_text(encoding="utf-8"))

    def ground(x, y):
        col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
        row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
        v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
        return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0

    def at(x, y):
        return ((x - 201330.0) * 100.0, (498760.0 - y) * 100.0, ground(x, y) * 100.0 + 100.0)

    kramen = [p["pos"] for p in b["props"] if "Marktkraam" in p.get("model", "")]
    markt = (sum(p[0] for p in kramen) / len(kramen), sum(p[1] for p in kramen) / len(kramen) - 6.0)   # voor de kramen
    role = {h["role"]: h["center"] for h in b["houses"] if h.get("role")}
    rect = b["church"]["rect"]
    # rect = [midden x, midden y, lengte, breedte, hoek van de as]; stop: 4 m buiten de zuidgevel (zuidportaal)
    side = math.radians(rect[4] + 90.0)
    off = rect[3] / 2 + 4.0
    kerk = (rect[0] + off * math.cos(side), rect[1] + off * math.sin(side))
    if ground(*kerk) < -50:   # buiten de kaart? andere kant
        kerk = (rect[0] - off * math.cos(side), rect[1] - off * math.sin(side))
    homes = sorted((h for h in b["houses"] if not h.get("role")), key=lambda h: math.dist(h["center"], markt))
    farm = b["farms"][0]["pos"]

    def stops(*items):
        return [(hour, *at(*pos), act) for hour, pos, act in items]

    street = at(*markt)   # verschijnen op straat (de Markt), niet in een huis (dan duwt de botsing ze op het dak)
    plan = [
        ("Smid", "Taro", stops((5.5, homes[3]["center"], "Thuis"), (7.0, role["smidse"], "Werken"), (12.0, role["herberg"], "Eten"),
                               (13.0, role["smidse"], "Werken"), (18.5, role["herberg"], "Drinken"), (21.0, homes[3]["center"], "Slapen"))),
        ("Marktvrouw", "Ada", stops((6.0, homes[8]["center"], "Thuis"), (8.0, markt, "Markt"), (12.0, homes[8]["center"], "Eten"),
                                    (14.0, markt, "Markt"), (17.0, kerk, "Kerk"), (18.0, homes[8]["center"], "Slapen"))),
        ("Boer", "Taro", stops((5.0, farm, "Werken"), (9.0, markt, "Markt"), (11.0, farm, "Werken"), (19.0, role["herberg"], "Drinken"),
                               (21.0, farm, "Slapen"))),
        ("Koster", "Ada", stops((6.0, kerk, "Kerk"), (10.0, markt, "Markt"), (11.0, kerk, "Kerk"), (19.0, homes[14]["center"], "Slapen"))),
    ]
    return [(n, l, st, at(*farm) if n == "Boer" else street) for n, l, st in plan]


def log(msg):
    unreal.log_warning(f"[EW] npc-setup: {msg}")


def arg(name, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        return ARGS[i + 1] if i + 1 < len(ARGS) else default
    return default


def ensure_npc_bp():
    if eal.does_asset_exist(NPC_BP):
        bp = eal.load_asset(NPC_BP)
    else:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", eal.load_asset(PARENT_BP).generated_class())
        bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_EW_NPC", NPC_DIR, unreal.Blueprint, f)
        log("BP_EW_NPC aangemaakt")
    names = [str(sdl.get_variable_name(sdl.get_data(h))) for h in sds.k2_gather_subobject_data_for_blueprint(bp)]
    if "Routine" not in names:
        root = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.EWDailyRoutineComponent,
                                                                      blueprint_context=bp))
        sds.rename_subobject(h, unreal.Text("Routine"))
        log("Routine-component toegevoegd")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
    cdo.set_editor_property("auto_possess_player", unreal.AutoReceiveInput.DISABLED)
    cdo.set_editor_property("ai_controller_class", unreal.AIController)
    bp.modify()
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    return bp


def main():
    key = arg("--map", "proving")
    bp = ensure_npc_bp()
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    levels.load_level(MAPS[key])

    old = [a for a in actors_ss.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    for a in old:
        actors_ss.destroy_actor(a)

    vol = actors_ss.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(0, 0, 0))
    vol.set_actor_label(f"{LABEL}NavBounds")
    vol.set_actor_scale3d(unreal.Vector(1500, 1500, 50))          # basisbrush 200 cm -> 3 x 3 km, 100 m hoog
    if key == "hattem":
        vol.set_actor_location(unreal.Vector(0, 0, 500), False, False)
    vol.set_folder_path("NPC")
    try:
        vol.set_editor_property("is_spatially_loaded", False)     # World Partition: altijd geladen
    except Exception as e:  # noqa: BLE001
        log(f"is_spatially_loaded niet te zetten: {e}")

    names = None
    n = 0
    plan = hattem_npcs() if key == "hattem" else NPCS.get(key, [])
    for entry in plan:
        name, look, stops = entry[:3]
        x, y, z = entry[3] if len(entry) > 3 else (stops[0][1], stops[0][2], stops[0][3])
        x += n * 150.0   # niet allemaal op dezelfde plek
        npc = actors_ss.spawn_actor_from_class(bp.generated_class(), unreal.Vector(x, y, z + 100))
        npc.set_actor_label(f"{LABEL}{name}")
        npc.set_folder_path("NPC")
        app = npc.get_editor_property("appearance")
        if names is None:
            names = [str(a.get_editor_property("name")) for a in app.get_editor_property("appearances")]
        app.set_editor_property("default_appearance", names.index(look) if look in names else -1)
        routine = npc.get_component_by_class(unreal.EWDailyRoutineComponent)
        rs = []
        for hour, sx, sy, sz, act in stops:
            s = unreal.EWRoutineStop()
            s.set_editor_property("start_hour", hour)
            s.set_editor_property("location", unreal.Vector(sx, sy, sz))
            s.set_editor_property("activity", act)
            if act in ACTIVITY_ANIMS:
                # direct laden: does_asset_exist geeft bij het opstarten (asset registry nog bezig) soms False
                anim = unreal.load_asset(ACTIVITY_ANIMS[act])
                if anim:
                    s.set_editor_property("animation", anim)
                else:
                    log(f"animatie voor {act} niet gevonden: {ACTIVITY_ANIMS[act]}")
            rs.append(s)
        routine.set_editor_property("stops", rs)
        n += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{key}: {n} NPC's geplaatst, navmesh-volume gezet, {len(old)} oude verwijderd (uiterlijken: {names})")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"fout: {e}")
    raise
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
