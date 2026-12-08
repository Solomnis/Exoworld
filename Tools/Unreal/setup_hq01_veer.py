"""HQ01 (order 002, BOUW stap 3b): veerstoep aan de IJssel/Ielse met blokvormen + Berend.

Plek: oostoever, net ten zuiden van de monding van de oude arm (keuze en foto's: studio/orders/002_HQ01.md, stap 3a).
Alles krijgt label "EWHQ01_" en map "HQ01" (setup_npcs.py ruimt alleen "EWNPC_" op), altijd geladen.
Herhaalbaar: oude EWHQ01_-actors gaan eerst weg. Gebruik (editor open): py Tools/Unreal/setup_hq01_veer.py
of headless: UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hq01_veer.py;QUIT_EDITOR"
"""
import unreal

MAP = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
NPC_BP = "/Game/Exoworld/Shared/Characters/NPC/BP_EW_NPC"
LABEL = "EWHQ01_"
OEVER = (42700.0, -57600.0)     # UE cm; stoep wijst naar het westen (-Y) de rivier in
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith(MAP):
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def log(msg):
    unreal.log_warning(f"[EW] hq01 veer: {msg}")


def ground(x, y, ignore_water=False):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 30000), unreal.Vector(x, y, -30000),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    t = hit.to_tuple() if hit else None
    return (t[4].z, t[9].get_actor_label() if t[9] else "") if t and t[0] else (None, "")


def box(name, mesh, x, y, z, sx, sy, sz, yaw=0.0):
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw))
    a.static_mesh_component.set_static_mesh(unreal.load_asset(mesh))
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    a.set_actor_label(LABEL + name)
    a.set_folder_path("HQ01")
    a.set_editor_property("is_spatially_loaded", False)
    return a


for a in actors.get_all_level_actors():
    if a.get_actor_label().startswith(LABEL):
        actors.destroy_actor(a)

x0, y0 = OEVER
zb, wat = ground(x0, y0)
zw, wnaam = ground(x0, y0 - 1500)          # 15 m de rivier in: water (of bodem)
log(f"oever z={zb} ({wat}), 15 m west z={zw} ({wnaam})")
if zb is None:
    raise RuntimeError("geen grond op de oever gevonden")
# waterspiegel: de trace gaat door het water heen (bodem), dus de hoogte van het IJssel-wateractor nemen
water = [a for a in actors.get_all_level_actors() if a.get_actor_label().startswith("EWWater_IJssel")]
zw = water[0].get_actor_location().z if water else zb - 80.0
log(f"waterspiegel z={zw:.0f}")
dek = max(zb, zw + 80.0) + 20.0                 # bovenkant stoep

# stoep: 10 m planken van de oever het water in, 2,4 m breed, 20 cm dik, palen eronder
for i in range(5):
    y = y0 + 300 - i * 250
    box(f"Stoep_{i}", CUBE, x0, y, dek - 10, 2.4, 2.5, 0.2)
    for dx in (-110, 110):
        box(f"StoepPaal_{i}_{dx}", CYL, x0 + dx, y, dek - 160, 0.25, 0.25, 3.0)
# meerpaal + oud touw (dunne cilinder) aan het eind
box("Meerpaal", CYL, x0 + 140, y0 - 700, dek + 40, 0.3, 0.3, 1.6)
# schuit: platte bak 7 x 2,4 m naast de stoep, op het water
sch = box("Schuit", CUBE, x0 + 280, y0 - 600, zw + 10, 2.4, 7.0, 0.5)
box("SchuitBoord_L", CUBE, x0 + 160, y0 - 600, zw + 45, 0.1, 7.0, 0.5)
box("SchuitBoord_R", CUBE, x0 + 400, y0 - 600, zw + 45, 0.1, 7.0, 0.5)
# veerhuisje op de oever (3 x 3 x 2,6 m) en de paal waar Hamani op zit
box("Veerhuis", CUBE, x0 - 600, y0 + 900, zb + 130, 3.0, 3.0, 2.6)
box("Zitpaal", CYL, x0 - 200, y0 + 450, zb + 30, 0.35, 0.35, 0.6)

# Berend: NPC met gespreksprofiel Berend_Veer, staat op de stoep bij de oever
bp = unreal.load_asset(NPC_BP)
zb2, _ = ground(x0, y0 + 150)
npc = actors.spawn_actor_from_class(bp.generated_class(), unreal.Vector(x0, y0 + 150, (zb2 or dek) + 100),
                                    unreal.Rotator(0, 0, 90))
npc.set_actor_label(LABEL + "Berend")
npc.set_folder_path("HQ01")
npc.set_editor_property("is_spatially_loaded", False)
talk = npc.get_component_by_class(unreal.EWTalkComponent)
if talk:
    talk.set_editor_property("talk_profile", "Berend_Veer")
feel = npc.get_component_by_class(unreal.EWFeelingsComponent)
if feel:
    feel.set_editor_property("speaker_name", unreal.Text("Berend"))
# start van een nieuw spel (AExoWorldGameMode kiest PlayerStartTag "NieuwSpel"), naast de zitpaal, kijkt naar Berend
zs, _ = ground(x0 - 200, y0 + 650)
ps = actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x0 - 200, y0 + 650, (zs or zb) + 100),
                                   unreal.Rotator(0, 0, -68))   # richting Berend
ps.set_actor_label(LABEL + "StartNieuwSpel")
ps.set_folder_path("HQ01")
ps.set_editor_property("player_start_tag", "NieuwSpel")
try:
    ps.set_editor_property("is_spatially_loaded", False)
except Exception:  # noqa: BLE001
    pass
log(f"klaar: stoep op z={dek:.0f}, Berend op ({x0:.0f}, {y0 + 150:.0f}), talk={'ja' if talk else 'NEE'}")
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)   # ook de externe actor-pakketten (World Partition)
