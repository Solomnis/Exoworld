"""HQ01 (order 002, BOUW stap 3b): veerstoep aan de IJssel/Ielse met blokvormen + Berend.

Plek: oostoever, net ten zuiden van de monding van de oude arm (keuze en foto's: studio/orders/002_HQ01.md, stap 3a).
Alles krijgt label "EWHQ01_" en map "HQ01" (setup_npcs.py ruimt alleen "EWNPC_" op), altijd geladen.
Herhaalbaar: oude EWHQ01_-actors gaan eerst weg. Gebruik (editor open): py Tools/Unreal/setup_hq01_veer.py
of headless: UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_hq01_veer.py;QUIT_EDITOR"
"""
import sys
import os
import unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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


def look(npc, want):
    """Uiterlijk zoals setup_npcs.py (speeltest T-2: zonder dit is de NPC een oranje oefenpop)."""
    app = npc.get_editor_property("appearance")
    names = [str(a.get_editor_property("name")) for a in app.get_editor_property("appearances")]
    app.set_editor_property("default_appearance", names.index(want) if want in names else (0 if names else -1))
    log(f"uiterlijk {npc.get_actor_label()}: {want if want in names else (names[:1] or ['geen'])} uit {names}")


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
# schuit = AEWFerryCrossing (C++: instappen, Berend roeit, golf + touw vasthouden); +X van de actor = de rivier op (west)
ferry = actors.spawn_actor_from_class(unreal.EWFerryCrossing, unreal.Vector(x0 + 280, y0 - 600, zw + 10),
                                      unreal.Rotator(0, 0, -90))
ferry.set_actor_label(LABEL + "Schuit")
ferry.set_folder_path("HQ01")
ferry.set_editor_property("is_spatially_loaded", False)
# veerhuisje op de oever (3 x 3 x 2,6 m) en de paal waar Hamani op zit
box("Veerhuis", CUBE, x0 - 600, y0 + 900, zb + 130, 3.0, 3.0, 2.6)
box("Zitpaal", CYL, x0 - 200, y0 + 450, zb + 30, 0.35, 0.35, 0.6)

# Berend: NPC met gespreksprofiel Berend_Veer, staat op de stoep bij de oever
bp = unreal.load_asset(NPC_BP)
# naast de looplijn oever -> stoep -> schuit (stond midden op de stoep: spelers liepen tegen hem aan, speeltest 2026-12-09)
BEREND = (x0 - 270, y0 + 450)
zb2, _ = ground(*BEREND)
npc = actors.spawn_actor_from_class(bp.generated_class(), unreal.Vector(BEREND[0], BEREND[1], (zb2 or dek) + 100),
                                    unreal.Rotator(0, 0, 90))
npc.set_actor_label(LABEL + "Berend")
npc.set_folder_path("HQ01")
npc.set_editor_property("is_spatially_loaded", False)
npc.set_editor_property("tags", [unreal.Name("Berend")])      # EWFerryCrossing laat hem meevaren
look(npc, "Taro")
npc.get_editor_property("appearance").set_editor_property("load_immediately", True)   # staat bij de start in beeld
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

# --- S2: feit-zone 12 m binnen de Dijkpoort (richting de markt) zet HQ01.PoortDoor (alleen na het gesprek met Berend)
RD0 = (201330.0, 498760.0)


def rd(x, y):
    return (x - RD0[0]) * 100.0, (RD0[1] - y) * 100.0


tx, ty = rd(201381.9, 498862.0)
tz, _ = ground(tx, ty)
trig = actors.spawn_actor_from_class(unreal.EWFactTrigger, unreal.Vector(tx, ty, (tz or 300) + 150))
trig.set_actor_label(LABEL + "PoortDoor")
trig.set_folder_path("HQ01")
trig.set_editor_property("fact", "HQ01.PoortDoor")
trig.set_editor_property("if_fact", "HQ01.BerendGesproken")
trig.get_component_by_class(unreal.BoxComponent).set_box_extent(unreal.Vector(450, 450, 300))
trig.set_editor_property("is_spatially_loaded", False)

# --- S3: touwslager achter de touwkraam (stal 7) op de markt
import market_layout as ml  # noqa: E402
_, cx, cy, ang, _ = ml.STALLS[7]
vx, vy = rd(*ml.rel(cx, cy, ang, 0.0, 0.9))
kx, ky = rd(*ml.rel(cx, cy, ang, 0.0, -2.2))
lx, ly = rd(*ml.rel(cx, cy, ang, 0.4, 0.0))
vz, _ = ground(vx, vy)
import math  # noqa: E402
yaw = math.degrees(math.atan2(ky - vy, kx - vx))
ts = actors.spawn_actor_from_class(bp.generated_class(), unreal.Vector(vx, vy, (vz or 300) + 100), unreal.Rotator(0, 0, yaw))
ts.set_actor_label(LABEL + "Touwslager")
ts.set_folder_path("HQ01")
ts.set_editor_property("is_spatially_loaded", False)
look(ts, "Taro")
t2 = ts.get_component_by_class(unreal.EWTalkComponent)
if t2:
    t2.set_editor_property("talk_profile", "Touwslager_Markt")
f2 = ts.get_component_by_class(unreal.EWFeelingsComponent)
if f2:
    f2.set_editor_property("speaker_name", unreal.Text("Touwslager"))
# rol touw: niet meer als grijze cilinder hier; de kraam zelf is nu een touwkraam (SM_Markt_Kraam_Touw met strengen aan
# de haken, SM_Prop_TouwRol op de tafel; market_layout TOUWSLAGER, setup_hattem_market.py), REGISSEUR v0.9 punt 5
# --- S6: slaapplek = voor de deur van het veerhuis (rivierkant); zet Verhaal.HQ = 1 na het vasthouden van het touw
sx, sy = x0 - 600, y0 + 650
sz, _ = ground(sx, sy)
slaap = actors.spawn_actor_from_class(unreal.EWFactTrigger, unreal.Vector(sx, sy, (sz or zb) + 150))
slaap.set_actor_label(LABEL + "Slaapplek")
slaap.set_folder_path("HQ01")
slaap.set_editor_property("fact", "Verhaal.HQ")
slaap.set_editor_property("if_fact", "HQ01.TouwVastgehouden")
slaap.get_component_by_class(unreal.BoxComponent).set_box_extent(unreal.Vector(150, 150, 200))
slaap.set_editor_property("is_spatially_loaded", False)
# --- pad stoep -> Dijkpoortbrug (speeltest T-3): het pad zelf staat in het bodemmasker (VEERPAD_HQ01 in
# Tools/Terrain/build_hattem_landmask.py, zelfde punten); hier paaltjes om de ~35 m zodat je het van ver ziet
VEERPAD_HQ01 = [(201382, 498930), (201450, 498990), (201485, 499080), (201520, 499140), (201590, 499155),
                (201650, 499125), (201680, 499155), (201710, 499220), (201740, 499260), (201750, 499325)]
n_paal, rest = 0, 0.0
for (ax, ay), (bx, by) in zip(VEERPAD_HQ01[:-1], VEERPAD_HQ01[1:]):
    seg = math.dist((ax, ay), (bx, by))
    d = 35.0 - rest
    while d < seg:
        qx, qy = ax + (bx - ax) * d / seg, ay + (by - ay) * d / seg
        nx, ny = -(by - ay) / seg, (bx - ax) / seg            # 2 m naast het pad (links, richting stoep)
        ux, uy = rd(qx + nx * 2.0, qy + ny * 2.0)
        uz, _ = ground(ux, uy)
        box(f"Padpaal_{n_paal}", CYL, ux, uy, (uz or 300) + 55, 0.15, 0.15, 1.1)
        n_paal += 1
        d += 35.0
    rest = seg - (d - 35.0)
log(f"{n_paal} paaltjes langs het veerpad")
log(f"feit-zone PoortDoor op ({tx:.0f}, {ty:.0f}); touwslager op ({vx:.0f}, {vy:.0f}) kijkt {yaw:.0f} gr")
log(f"klaar: stoep op z={dek:.0f}, Berend op ({BEREND[0]:.0f}, {BEREND[1]:.0f}), talk={'ja' if talk else 'NEE'}")
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)   # ook de externe actor-pakketten (World Partition)
