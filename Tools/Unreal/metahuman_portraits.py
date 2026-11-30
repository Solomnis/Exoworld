"""Portretten van MetaHuman Character-assets (ook zonder rig/build), om gezichten te vergelijken en te kiezen.

Stap 1 (in de editor, via -EWExec of `py "<pad>" ...`): zet de characters tijdelijk naast elkaar in L_Proving_Flat
(SpawnMetaHumanActor, transient: wordt niet in de kaart opgeslagen) en schrijft per character een regel
"naam hoofd_x hoofd_y hoofd_z kijkhoek" naar Saved/MetaHuman/<label>/camera.txt.
Stap 2 (buiten de editor): Tools/Scripts/metahuman_shots.py <label> maakt de opnames via de Unreal-MCP (viewport).
Stap 3: `py "<pad>" --cleanup` haalt de characters weer weg.

Opties:
  --presets          alle presets uit de MetaHuman Core Data (/MetaHumanCharacter/Optional/Presets)
  --chars a,b        eigen character-assets of gebouwde blueprints BP_MHC_* (op 16 GB RAM: één tegelijk, anders kan de editor crashen)
  --label naam       uitvoermap onder Saved/MetaHuman (standaard portret)
  --face graden      vaste kijkrichting (90 = niet draaien); standaard naar de zon
  --lod n            detailniveau van een gebouwde blueprint (standaard 0 = dichtbij)
  --cleanup          alles weghalen wat dit script neerzette
Les (2026-11-30): een SceneCapture2D in de editorwereld gaf alleen witte beelden (ook met fysieke belichting);
de viewport-opname via de MCP werkt wel.
Logregels: [EW] portret: ...
"""
import math
import os
import sys

import unreal

ARGS = list(sys.argv)
MAP = "/Game/Exoworld/Maps/Debug/L_Proving_Flat"
PRESET_DIR = "/MetaHumanCharacter/Optional/Presets"
ORIGIN = unreal.Vector(0.0, -4000.0, 0.0)
STEP = 250.0          # cm tussen de characters (langs X)
TAG = "EWPortret"


def arg(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS and ARGS.index(name) + 1 < len(ARGS) else default


def log(msg):
    unreal.log_warning(f"[EW] portret: {msg}")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def cleanup():
    n = released = 0
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in unreal.GameplayStatics.get_all_actors_with_tag(world, TAG):   # ook transient actors
        if eas.destroy_actor(a):
            n += 1
    for path in getattr(unreal, "_ew_portret_chars", []):
        c = unreal.load_asset(path)
        if c and sub.is_object_added_for_editing(c):
            sub.remove_object_to_edit(c)   # haalt ook de (transient) actor weg; die staat niet in get_all_level_actors
            released += 1
    unreal._ew_portret_chars = []
    log(f"opgeruimd: {released} characters losgelaten, {n} losse actors")


if "--cleanup" in ARGS:
    cleanup()
else:
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    reg.wait_for_completion()
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if unreal.EditorLevelLibrary.get_editor_world().get_path_name().split(".")[0] != MAP:
        les.load_level(MAP)
    cleanup()
    if "--presets" in ARGS:
        reg.scan_paths_synchronous([PRESET_DIR], True)
        paths = sorted(str(a.package_name) for a in reg.get_assets_by_path(PRESET_DIR, False)
                       if str(a.asset_class_path.asset_name) == "MetaHumanCharacter")
    else:
        paths = [p for p in (arg("--chars", "") or "").split(",") if p]
    label = arg("--label", "portret")
    out = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "MetaHuman", label)
    os.makedirs(out, exist_ok=True)
    # kijkrichting (graden t.o.v. +X); zonder draaiing kijkt een MetaHuman naar +Y (90)
    FACE = 90.0
    suns = unreal.GameplayStatics.get_all_actors_of_class(unreal.EditorLevelLibrary.get_editor_world(),
                                                          unreal.DirectionalLight)
    if arg("--face"):
        FACE = float(arg("--face"))
    elif suns:
        f = suns[0].get_actor_forward_vector()
        FACE = math.degrees(math.atan2(-f.y, -f.x)) + float(arg("--sun", "30"))   # --sun 8 = zachter, licht van voren
    lines = []
    unreal._ew_portret_chars = []
    for i, path in enumerate(paths):
        char = unreal.load_asset(path)
        built = isinstance(char, unreal.Blueprint)   # gebouwde MetaHuman (BP_MHC_...)
        if not char or (not built and not sub.try_add_object_to_edit(char)):
            log(f"{path}: kan niet bewerkt worden, overgeslagen")
            continue
        if built:
            # meteen gedraaid neerzetten: achteraf draaien laat het haar scheef staan (de editor werkt het niet bij)
            actor = eas.spawn_actor_from_object(char, unreal.Vector(ORIGIN.x + i * STEP, ORIGIN.y, ORIGIN.z),
                                                unreal.Rotator(roll=0.0, pitch=0.0, yaw=FACE - 90.0), True)
            # LODSync koos hier het laagste detail (LOD 2: haar als grove vlakken); voor portretten altijd --lod (0)
            for ls in (actor.get_components_by_class(unreal.LODSyncComponent) if actor else []):
                ls.set_editor_property("forced_lod", int(arg("--lod", "0")))
        else:
            unreal._ew_portret_chars.append(path)
            # zonder deze stap laat de editor-actor geen haar, wenkbrauwen of kleding zien
            sub.assemble_for_preview(char)   # RunCharacterEditorPipelineForPreview
            actor = sub.spawn_meta_human_actor(char, True)
        if not actor:
            log(f"{path}: geen actor")
            continue
        if not built:
            actor.set_actor_location(unreal.Vector(ORIGIN.x + i * STEP, ORIGIN.y, ORIGIN.z), False, False)
        # gezicht naar de zon (30 graden ernaast): geen harde schaduw over het halve gezicht
        if not built:
            actor.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=FACE - 90.0), False)
        actor.tags = [TAG]
        # hoofd = bot "head" van een skeletal mesh (de bounds tellen ook de onzichtbare driving actor mee)
        head = None
        for comp in actor.get_components_by_class(unreal.SkeletalMeshComponent):
            if comp.does_socket_exist("FACIAL_C_FacialRoot") or comp.does_socket_exist("head"):
                bone = "FACIAL_C_FacialRoot" if comp.does_socket_exist("FACIAL_C_FacialRoot") else "head"
                head = comp.get_socket_location(bone)
                break
        if head is None:
            loc = actor.get_actor_location()
            head = unreal.Vector(loc.x, loc.y, loc.z + 160.0)
            log(f"{char.get_name()}: geen head-bot, schatting gebruikt")
        lines.append(f"{char.get_name()} {head.x:.1f} {head.y:.1f} {head.z:.1f} {FACE:.1f}")
    with open(os.path.join(out, "camera.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    log(f"{len(lines)} characters neergezet; camera's in {out}/camera.txt")
