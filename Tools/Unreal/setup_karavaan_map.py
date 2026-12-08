"""LET OP (2026-12-03): na --rebuild alles terugzetten met Tools/Unreal/setup_karavaan_alles.py (alle stappen in volgorde).
Blokmodel karavaanland, gebied 1 (2026-12-02, roadmap 2.2): eigen World Partition-kaart met landschap, licht,
startpunt en grijze blokken voor de plekken uit docs/design/karavaanland/PLAN_GEBIED1.md.

  python Tools/Terrain/build_karavaan_heightmap.py            (eerst, buiten Unreal)
  py "<repo>/Tools/Unreal/setup_karavaan_map.py" [--rebuild]   (in de editor)

Assen: X = oost, Y = zuid (Unreal), Z = hoogte. Het midden van het gebied (250, 250) is de oorsprong. Hoogtes komen uit
Tools/Terrain/karavaan_gebied1.py, net als de plattegrond. Blokken: alleen vorm en maat (geen echte bouw); alles krijgt
de tag EWKaravaanBlok, zodat 2.4 en later ze per plek kunnen vervangen. Logregels: [EW] karavaankaart: ...
Let op: --rebuild maakt ook het landschap opnieuw; draai daarna setup_karavaan_landscape_material.py en
setup_karavaan_scatter.py opnieuw (anders grijs raster en geen planten).
"""
import json
import math
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "Tools/Terrain"))
from karavaan_gebied1 import BAD_C, BAD_Z, DORP, DORP_MUREN, DORP_TRAPPEN, DORP_YAW, DORP_Z, HUT_C, KAMP, KAMP_Z, RIJK, ROTSGRAF, RIJK_YAW, RIJK_Z, RES_C, WATER_Z, ROUTES, SERAI_C, SERAI_Z, SIZE, height  # noqa: E402

TERRAIN = REPO / "Art/Terrain/Karavaan_Gebied1"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"
GRID = "/Game/Exoworld/Shared/Debug/Materials/M_Debug_Grid"
CUBE = "/Engine/BasicShapes/Cube.Cube"
TAG = "EWKaravaanBlok"
KAARTTAGS = ("EWLatitude=34", "EWDawnMist=0", "EWDust=0.03", "EWNightCool=2", "EWNightEV=0.8")   # koude heldere nachten (2026-12-03)
# lichttags (EWLocalExposureShadow, EWTwilightSaturation) zet setup_karavaan_licht.py; draai dat na een --rebuild
DUST_COLOR = (0.62, 0.50, 0.36)                     # warme stofkleur van de mist (standaard blauwig)
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(m):
    unreal.log_warning(f"[EW] karavaankaart: {m}")


def world(x, y, z_m=0.0):
    return unreal.Vector((x - SIZE / 2) * 100.0, -(y - SIZE / 2) * 100.0, z_m * 100.0)


def spawn(cls, loc, yaw=0.0, label=None, folder=None, pitch=0.0):
    a = eas.spawn_actor_from_class(cls, loc, unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    if label:
        a.set_actor_label(label)
    if folder:
        a.set_folder_path(folder)
    return a


def lowest(x0, y0, x1, y1):
    return min(height(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for i in range(5) for j in range(5))


def block(label, cx, cy, sx, sy, sz, yaw_deg=0.0, folder="Blokmodel", sink=0.5):
    """Grijs blok van sx x sy x sz m (gebied-coördinaten, yaw in graden kompas-vrij: 0 = langs x/oost)."""
    r = math.hypot(sx, sy) / 2
    base = lowest(cx - r, cy - r, cx + r, cy + r) - sink
    top = max(height(cx, cy), base) + sz
    a = spawn(unreal.StaticMeshActor, world(cx, cy, (base + top) / 2), -yaw_deg, label, folder)
    a.static_mesh_component.set_static_mesh(eal.load_asset(CUBE))
    a.set_actor_scale3d(unreal.Vector(sx, sy, top - base))   # Cube is 1 m
    a.set_editor_property("tags", [unreal.Name(TAG)])
    return a


def serai(cx, cy, size=40.0, wall=1.2, hgt=6.0, gate=5.0):
    """Karavanserai als vier muren met een poortgat aan de zuidwestkant (de route komt daarvandaan) en hoektorens."""
    h = size / 2
    made = [block("Serai_Muur_N", cx, cy + h - wall / 2, size, wall, hgt),
            block("Serai_Muur_O", cx + h - wall / 2, cy, wall, size, hgt)]
    side = (size - gate) / 2                          # zuidmuur in twee stukken rond de poort
    made += [block("Serai_Muur_Z1", cx - h + side / 2, cy - h + wall / 2, side, wall, hgt),
             block("Serai_Muur_Z2", cx + h - side / 2, cy - h + wall / 2, side, wall, hgt),
             block("Serai_Muur_W", cx - h + wall / 2, cy, wall, size, hgt)]
    for i, (dx, dy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        made.append(block(f"Serai_Toren{i}", cx + dx * (h - 1.5), cy + dy * (h - 1.5), 4, 4, hgt + 2))
    for i in range(6):                                # kamers langs de noord- en oostmuur
        made.append(block(f"Serai_Kamer_N{i}", cx - h + 4 + i * 6.2, cy + h - 4, 5.5, 5, 3.5))
    made.append(block("Serai_Waterbak", cx, cy, 3, 3, 0.8))
    return made


ARCH = "/Game/Exoworld/Era1500/Architecture"


def goten(n=12):
    """Stenen goot vanaf de overloop van het reservoir langs de waterroute omlaag (stukken van 2 m, volgen het land).
    2026-12-02 verfijnd: elk stuk loopt precies van punt a naar punt b op het land (lengte via X-schaal, 4% overlap),
    zodat er op knikken in de helling geen gaten meer vallen."""
    import math
    pts = [p for name, pp, _ in ROUTES if "water" in name for p in pp]
    (x0, y0), (x1, y1) = (RES_C[0] + 4.9, RES_C[1]), pts[1]
    out, d = [], math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    yaw = -math.degrees(math.atan2(uy, ux))                  # gebied-y loopt tegengesteld aan Unreal-y
    z = [WATER_Z if i == 0 else height(x0 + ux * 2.0 * i, y0 + uy * 2.0 * i) for i in range(n + 1)]
    for i in range(n):
        ax, ay = x0 + ux * 2.0 * i, y0 + uy * 2.0 * i
        dz = z[i + 1] - z[i]
        a = kit(f"Water_Goot{i}", "SM_Goot_2m", ax, ay, yaw, folder="Water", z=z[i] + 0.08)
        a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=math.degrees(math.atan2(dz, 2.0)), yaw=yaw), False)
        a.set_actor_scale3d(unreal.Vector(math.hypot(2.0, dz) / 2.0 * 1.04, 1.0, 1.0))
        out.append(a)
    return out


def dorp_kit():
    """Dorp v2 (DORPSVORM.md): huizen, trapsteegjes en keermuren uit karavaan_gebied1."""
    made = [kit(f"Dorp_Huis{k}", f"SM_Dorpshuis_{t}", x, y, yaw, folder="Dorp", z=z)
            for k, ((x, y, t), z, yaw) in enumerate(zip(DORP, DORP_Z, DORP_YAW))]
    made += [kit(f"Dorp_Trap{k}", "SM_Trap_Steeg", x, y, yaw, folder="Dorp", z=z)
             for k, (x, y, z, yaw) in enumerate(DORP_TRAPPEN)]
    made += [kit(f"Dorp_Muur{k}", "SM_Keermuur_4m", x, y, yaw, folder="Dorp", z=z)
             for k, (x, y, z, yaw) in enumerate(DORP_MUREN)]
    return made


def uitkijk_kit():
    return [kit(f"Rovers_Uitkijk{i}", "SM_Uitkijk_Stenen", x, y, yaw, folder="Rovers",
                z=lowest(x - 1.5, y - 1.5, x + 1.5, y + 1.5))
            for i, (x, y, yaw) in enumerate(((108.0, 100.0, -40.0), (52.0, 102.0, 30.0)))]


PAARD = "/Game/Exoworld/Era1500/Animals/Paard/SK_Paard"


def kamp_paarden():
    """Paarden van de rovers aan de paardenpaal in het kamp (2026-12-03, roadmap 2.8; model van de gebruiker, V15).
    Hoofd van het model = lokaal +Y in Unreal; ze staan aan één kant van de lijn met het hoofd naar de paal."""
    mesh = eal.load_asset(PAARD) if eal.does_asset_exist(PAARD) else None
    paal = [k for k in KAMP if k[0] == "SM_Paardenpaal"]
    if not mesh or not paal:
        return []
    _, px, py, pyaw = paal[0]
    base = world(px, py, KAMP_Z)
    # de paal zelf hoort bij de paarden (2026-12-03: --paarden met voorvoegsel "Rovers_Paard" haalde ook
    # "Rovers_Paardenpaal" weg); labels nu "Rovers_Ros..."
    made = [kit("Rovers_RosPaal", "SM_Paardenpaal", px, py, pyaw, folder="Rovers", z=KAMP_Z)]
    r = math.radians(pyaw)
    # vijf rovers, vijf paarden (2026-12-03): drie aan de ene kant van de lijn, twee aan de andere; elk een eigen vacht
    spots = ((-1.9, 2.5, 6.0, "Bruin"), (0.1, 2.7, -3.0, "Zwart"), (2.0, 2.5, -9.0, "Vos"),
             (-1.1, -2.5, 185.0, "Schimmel"), (1.2, -2.6, 174.0, None))
    # bouw (2026-12-03, eerste versie): schaal breedte (X), lengte (Y), hoogte (Z) per paard; Arabisch/steppe slank en
    # iets hoger, werkpaard breder en lager ❓ later echte vormsleutels in Blender
    bouw = ((0.92, 1.0, 1.03), (1.12, 1.03, 0.97), (0.95, 0.98, 1.0), (0.9, 1.02, 1.04), (1.0, 1.0, 1.0))
    pdir = PAARD.rsplit("/", 1)[0]
    for i, (lx, ly, dyaw, vacht) in enumerate(spots):
        off = unreal.Vector((lx * math.cos(r) - ly * math.sin(r)) * 100.0, (lx * math.sin(r) + ly * math.cos(r)) * 100.0, 0.0)
        a = spawn(unreal.SkeletalMeshActor, base + off, pyaw + 180.0 + dyaw, f"Rovers_Ros{i}", "Rovers")
        a.skeletal_mesh_component.set_skinned_asset_and_update(mesh)
        a.set_actor_scale3d(unreal.Vector(*bouw[i]))
        # animatie (2026-12-03): om en om staan en grazen, elk op een ander moment in de lus
        anim = eal.load_asset(f"{pdir}/AS_Paard_{'Grazen' if i % 2 else 'Staan'}") if eal.does_asset_exist(
            f"{pdir}/AS_Paard_Staan") else None
        if anim:
            # opgeslagen afspeelgegevens (override_animation_data in de editor werd niet bewaard, 2026-12-03)
            smc = a.skeletal_mesh_component
            smc.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            ad = smc.get_editor_property("animation_data")
            ad.set_editor_property("anim_to_play", anim)
            ad.set_editor_property("saved_looping", True)
            ad.set_editor_property("saved_playing", True)
            ad.set_editor_property("saved_position", 1.3 * i)
            ad.set_editor_property("saved_play_rate", 0.9 + 0.05 * i)
            smc.set_editor_property("animation_data", ad)
        # touw van de paal naar de kin (v06, 2026-12-03): kabel die meebeweegt met het hoofd (CableComponent)
        try:
            tx = max(-1.9, min(1.9, lx))
            top = base + unreal.Vector(tx * math.cos(r) * 100.0, tx * math.sin(r) * 100.0, 115.0)
            ca = spawn(unreal.CableActor, top, 0.0, f"Rovers_RosTouw{i}", "Rovers")
            cc = ca.get_component_by_class(unreal.CableComponent)
            ref = unreal.ComponentReference()
            ref.set_editor_property("other_actor", a)
            cc.set_editor_property("attach_end", True)
            cc.set_editor_property("attach_end_to", ref)
            cc.set_editor_property("attach_end_to_socket_name", "DEF-jaw_001")
            cc.set_editor_property("end_location", unreal.Vector(0, 0, 0))
            # lengte: afstand paal -> kin (hoofd ~1,3 m voor het midden, ~1,75 m hoog), iets doorhangend
            yw = math.radians(pyaw + 180.0 + dyaw)
            kin = base + off + unreal.Vector(-math.sin(yw) * 130.0, math.cos(yw) * 130.0, 175.0)
            cc.set_editor_property("cable_length", (kin - top).length() * 1.04)
            cc.set_editor_property("num_segments", 10)
            cc.set_editor_property("cable_width", 1.6)
            cc.set_material(0, eal.load_asset("/Game/Exoworld/Era1500/Materials/MI_K_Leer"))
            made.append(ca)
        except Exception as e:  # noqa: BLE001
            log(f"touw {i}: {e}")
        if vacht and eal.does_asset_exist(f"{pdir}/MI_Paard_{vacht}"):
            a.skeletal_mesh_component.set_material(0, eal.load_asset(f"{pdir}/MI_Paard_{vacht}"))
            a.skeletal_mesh_component.set_material(1, eal.load_asset(f"{pdir}/MI_Paard_Haar_{vacht}"))
        a.set_editor_property("tags", [unreal.Name(TAG)])
        made.append(a)
    return made


EZEL = "/Game/Exoworld/Era1500/Animals/Ezel/SK_Ezel"


def ezels():
    """Ezels (2026-12-03, ezel_spel.py): een bij de waterhut van Yadgar (water dragen), een van een reiziger bij de
    poort van De Drie Lantaarns. Staan of grazen; hoofd = lokaal +Y."""
    if not eal.does_asset_exist(EZEL):
        return []
    mesh = eal.load_asset(EZEL)
    edir = EZEL.rsplit("/", 1)[0]
    plekken = ((HUT_C[0] + 3.2, HUT_C[1] - 2.5, 200.0, "Grazen"), (SERAI_C[0] + 6.5, SERAI_C[1] - 24.5, 95.0, "Staan"))
    made = []
    for i, (x, y, yaw, anim) in enumerate(plekken):
        a = spawn(unreal.SkeletalMeshActor, world(x, y, height(x, y)), yaw, f"Ezel{i}", "Dieren")
        smc = a.skeletal_mesh_component
        smc.set_skinned_asset_and_update(mesh)
        an = eal.load_asset(f"{edir}/AS_Ezel_{anim}") if eal.does_asset_exist(f"{edir}/AS_Ezel_{anim}") else None
        if an:
            smc.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
            ad = smc.get_editor_property("animation_data")
            ad.set_editor_property("anim_to_play", an)
            ad.set_editor_property("saved_looping", True)
            ad.set_editor_property("saved_playing", True)
            ad.set_editor_property("saved_position", 2.1 * i)
            smc.set_editor_property("animation_data", ad)
        a.set_editor_property("tags", [unreal.Name(TAG)])
        made.append(a)
    return made


def vervang(prefix, maker, naam):
    """Alleen actors met dit labelbegin opnieuw maken (rest van de kaart en de NPC's blijven staan)."""
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = unreal.WorldPartitionBlueprintLibrary
    wpl.load_actors([d.guid for d in wpl.get_actor_descs()])
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(prefix)]
    pk = [a.get_package() for a in old]
    eas.destroy_actors(old)
    made = maker()
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made] + pk, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{naam}: {len(old)} oude weg, {len(made)} nieuw, opgeslagen {ok}")


def alleen_dorp():
    """--dorp: alleen de dorpshuizen opnieuw (rest van de kaart en de NPC's blijven staan)."""
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = unreal.WorldPartitionBlueprintLibrary
    wpl.load_actors([d.guid for d in wpl.get_actor_descs()])
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("Dorp_Huis", "Dorp_Trap", "Dorp_Muur"))]
    pk = [a.get_package() for a in old]
    eas.destroy_actors(old)
    made = dorp_kit()
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made] + pk, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"dorp: {len(old)} oude weg, {len(made)} nieuw, opgeslagen {ok}")


def alleen_goten():
    """--goten: alleen de goot opnieuw (rest van de kaart en de NPC's blijven staan)."""
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = unreal.WorldPartitionBlueprintLibrary
    wpl.load_actors([d.guid for d in wpl.get_actor_descs()])
    old = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Water_Goot")]
    pk = [a.get_package() for a in old]
    eas.destroy_actors(old)
    made = goten()
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in made] + pk, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"goten: {len(old)} oude weg, {len(made)} nieuw, opgeslagen {ok}")


def kit(label, mesh, x, y, yaw_deg, scale_y=1.0, folder="Serai", z=None, scale_x=1.0):
    """Bouwsetstuk (karavanserai.py) op het terras: yaw in Unreal-graden, Y-schaal voor ingekorte muurdelen."""
    m = eal.load_asset(f"{ARCH}/{mesh}")
    a = spawn(unreal.StaticMeshActor, world(x, y, SERAI_Z if z is None else z), yaw_deg, label, folder)
    a.static_mesh_component.set_static_mesh(m)
    if scale_y != 1.0 or scale_x != 1.0:
        a.set_actor_scale3d(unreal.Vector(scale_x, scale_y, 1.0))
    a.set_editor_property("tags", [unreal.Name(TAG), unreal.Name("EWSerai")])
    return a


def serai_muren():
    """Muurdelen van de serai (muren v03: drie varianten met eigen pleisterplekken, afgewisseld en om en om gespiegeld)."""
    cx, cy = SERAI_C
    o = 20.0 - 0.6
    made = []
    drie = eal.does_asset_exist(f"{ARCH}/SM_Serai_Muur10_B")
    var = lambda k: "SM_Serai_Muur10" + (("", "_B", "_C")[k % 3] if drie else "")
    for i, t in enumerate((-15.0, -5.0, 5.0, 15.0)):
        sy = -1.0 if i % 2 else 1.0
        made.append(kit(f"Serai_Muur_W{i}", var(i), cx - o, cy + t, 0.0, scale_y=sy))
        made.append(kit(f"Serai_Muur_O{i}", var(i + 1), cx + o, cy + t, 180.0, scale_y=-sy))
        made.append(kit(f"Serai_Muur_N{i}", var(i + 2), cx + t, cy + o, 90.0, scale_y=sy))
    for i, t in enumerate((-15.0, 15.0)):                    # zuid: de poort (8 m) in het midden
        made.append(kit(f"Serai_Muur_Z{i}", var(i), cx + t, cy - o, 270.0, scale_y=-1.0 if i else 1.0))
    for i, t in enumerate((-7.0, 7.0)):
        made.append(kit(f"Serai_Muur_Zk{i}", var(i + 1), cx + t, cy - o, 270.0, scale_y=0.6))
    return made


TOREN_IN = 0.9   # muren v17: hart van de hoektoren 0,9 m binnen de hoek (was 2,2: de romp scheerde langs het muurvlak
                 # en liet een dunne verticale lijn achter, cam 5; echte hoektorens staan grotendeels buiten de muur)


def serai_torens():
    cx, cy = SERAI_C
    h = 20.0
    # muren v18f: elke toren gedraaid naar zijn hoek (de holle leemvulling naar de muren zit in de mesh, kanoniek voor
    # de Unreal-hoek (+x, +y)): (1,1) 0, (-1,1) 90, (-1,-1) 180, (1,-1) 270 graden. Let op: world() spiegelt plan-y
    # (plan +y = Unreal -y), dus de Unreal-hoek van plan (sx, sy) is (sx, -sy)
    yaw = {(1, 1): 0.0, (-1, 1): 90.0, (-1, -1): 180.0, (1, -1): 270.0}
    return [kit(f"Serai_Toren{i}", "SM_Serai_Toren", cx + sx * (h - TOREN_IN), cy + sy * (h - TOREN_IN), yaw[sx, -sy])
            for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))]


def serai_kit():
    """De Drie Lantaarns uit de bouwset (2026-12-02, roadmap 2.4). Poort in het midden van de zuidmuur (de route).
    Muren: buitenkant -X lokaal; yaw 0 = west, 180 = oost, 90 = noord, 270 = zuid (Unreal Y = zuid). Kamers: open kant
    -X lokaal naar de hof. Geeft [] als de bouwset nog niet in Unreal staat (dan blokken)."""
    if not eal.does_asset_exist(f"{ARCH}/SM_Serai_Muur10"):
        return []
    cx, cy = SERAI_C
    h, o = 20.0, 20.0 - 0.6                                  # halve maat; hart van de muur
    made = []
    made += serai_muren()
    made.append(kit("Serai_Poort", "SM_Serai_Poort", cx, cy - h + 1.3, 270.0))
    made += serai_torens()
    d = h - 1.2 - 2.5                                        # hart van een kamer (5 m diep) achter de muur
    for k in range(7):
        t = -13.2 + 4.4 * k
        made.append(kit(f"Serai_Kamer_N{k}", "SM_Serai_Kamer", cx + t, cy + d, 270.0))
    for k in range(6):
        t = -11.0 + 4.4 * k
        made.append(kit(f"Serai_Kamer_O{k}", "SM_Serai_Kamer", cx + d, cy + t, 0.0))
        made.append(kit(f"Serai_Kamer_W{k}", "SM_Serai_Kamer", cx - d, cy + t, 180.0))
    made.append(kit("Serai_Waterbak", "SM_Serai_Waterbak", cx, cy, 0.0))
    made += serai_trap()
    made += serai_weefgetouw()
    made += serai_bedden()
    made += serai_voerbakken()
    made += serai_inrichting()
    made += serai_bomen()
    made += serai_gordijnen()
    made += serai_buiten()
    return made


def serai_trap():
    """Trap langs de binnenkant van de zuidmuur, west van de poort, naar het muurpad (2026-12-03)."""
    if not eal.does_asset_exist(f"{ARCH}/SM_Serai_Trap"):
        return []
    cx, cy = SERAI_C
    return [kit("Serai_Trap", "SM_Serai_Trap", cx - 15.3, cy - 18.2, 0.0)]


PROPS = "/Game/Exoworld/Era1500/Props"
# serai v03 (2026-12-03): inrichting van de hof en de kamers (lokaal t.o.v. SERAI_C, m; plat = op het kamerplatform 0,6 m)
SERAI_SPULLEN = [
    # bagage van reizigers onder/in de westkamers (W2-W4)
    (f"{ARCH}/SM_Zakken", -15.2, -2.0, 90.0, True), (f"{PROPS}/SM_Prop_Kist", -16.5, -1.2, 85.0, True),
    (f"{PROPS}/SM_Prop_Zak", -14.4, -3.0, 20.0, True), (f"{PROPS}/SM_Prop_ZakOpen", -14.6, 2.6, -30.0, True),
    (f"{PROPS}/SM_Markt_Kleed", -16.0, 2.2, 90.0, True), (f"{PROPS}/SM_Prop_Kruik", -17.6, 3.1, 0.0, True),
    # kleden en een kist in de noordkamers N2 en N4
    (f"{PROPS}/SM_Markt_Kleed", -4.4, 16.2, 0.0, True), (f"{PROPS}/SM_Prop_Kist", -3.1, 17.4, 180.0, True),
    (f"{PROPS}/SM_Markt_Kleed", 4.4, 16.2, 0.0, True), (f"{PROPS}/SM_Prop_Kruik", 5.6, 17.6, 0.0, True),
    # Mahrokhs hoek: manden en aardewerk tegen de noordoostkamers
    (f"{PROPS}/SM_Markt_Manden_Stapel", 10.4, 11.2, 200.0, False), (f"{PROPS}/SM_Markt_Aardewerk_Stapel", 11.4, 9.6, 160.0, False),
    (f"{PROPS}/SM_Prop_Kruik", 9.4, 10.9, 0.0, False),
    # bij de poort (binnen): brandhout, hakblok, waterkuip
    (f"{PROPS}/SM_Erf_Houtstapel", 6.8, -16.6, 0.0, False), (f"{PROPS}/SM_Prop_Hakblok", 5.0, -15.4, 30.0, False),
    (f"{PROPS}/SM_Prop_KuipWater", -5.2, -15.8, 0.0, False),
    # Golnar: touw en zakken met haar teken naast het weefgetouw
    (f"{PROPS}/SM_Markt_Touw", 8.6, -8.4, 40.0, False), (f"{PROPS}/SM_Prop_Zak", 8.2, -4.8, -15.0, False),
    # voer bij de voerbakken van Hovsep
    (f"{ARCH}/SM_Zakken", -11.4, 11.0, 0.0, False),
    # v04: grotere dingen die je van ver ziet: balen langs de noordgalerij, een handkar
    (f"{ARCH}/SM_Zakken", -7.5, 12.2, 10.0, False, 1.5), (f"{ARCH}/SM_Zakken", -5.6, 12.4, -20.0, False, 1.4),
    (f"{ARCH}/SM_Zakken", 1.2, 12.3, 5.0, False, 1.5), (f"{ARCH}/SM_Zakken", 6.8, 12.1, 30.0, False, 1.3),
    (f"{PROPS}/SM_Markt_Handkar", -9.0, -9.5, 65.0, False, 1.0),
]
BOOM = "/Game/Exoworld/Era1500/Vegetation/Trees"
SERAI_BOMEN = [(-4.2, 3.2, 0.95), (4.6, -2.6, 0.85)]          # lokaal t.o.v. SERAI_C, schaal (schaduw over de waterbak)


def serai_bomen():
    """Twee schaduwbomen in de hof (v04, 2026-12-03), zoals de hofbomen (EWScatterCell met wind en stam-botsing)."""
    cx, cy = SERAI_C
    o = world(cx, cy, SERAI_Z)
    cell = spawn(unreal.EWScatterCell, o, 0.0, "Serai_Bomen", "Serai")
    cell.set_actor_location(o, False, False)
    cell.set_editor_property("wind_provider", eal.load_asset("/Game/Exoworld/Shared/Vegetation/DA_EW_Wind_Bomen"))
    batches = []
    for k, (dx, dy, sc) in enumerate(SERAI_BOMEN):
        b = unreal.EWScatterBatch()
        b.set_editor_property("mesh", eal.load_asset(f"{BOOM}/SK_Appel_{'AB'[k % 2]}"))
        b.set_editor_property("wind", True)
        b.set_editor_property("collision", True)
        b.set_editor_property("trunk_radius", 22.0 * sc)
        b.set_editor_property("trunk_height", 250.0 * sc)
        b.set_editor_property("transforms", [unreal.Transform(unreal.Vector(dx * 100.0, -dy * 100.0, 0.0),
                                                              unreal.Rotator(0, 0, 70 * k + 20), unreal.Vector(sc, sc, sc))])
        batches.append(b)
    cell.set_editor_property("batches", batches)
    cell.set_editor_property("tags", [unreal.Name(TAG)])
    return [cell]


def serai_inrichting():
    cx, cy = SERAI_C
    made = []
    for i, item in enumerate(SERAI_SPULLEN):
        path, dx, dy, yaw, plat = item[:5]
        if not eal.does_asset_exist(path):
            continue
        a = spawn(unreal.StaticMeshActor, world(cx + dx, cy + dy, SERAI_Z + (0.6 if plat else 0.0)), yaw,
                  f"Serai_Spul{i}", "Serai")
        a.static_mesh_component.set_static_mesh(eal.load_asset(path))
        if len(item) > 5:
            a.set_actor_scale3d(unreal.Vector(item[5], item[5], item[5]))
        a.set_editor_property("tags", [unreal.Name(TAG)])
        made.append(a)
    return made


# serai v06: doeken in de kamerbogen (kamer, kleur, gespiegeld = naar de andere kant getrokken)
SERAI_GORDIJNEN = [("N", 0, "Rood", False), ("N", 2, "Licht", True), ("N", 3, "Rood", True), ("N", 4, "Licht", False),
                   ("N", 6, "Rood", False), ("O", 0, "Licht", True), ("O", 3, "Rood", False), ("O", 5, "Licht", True),
                   ("W", 2, "Rood", True), ("W", 4, "Licht", False), ("W", 5, "Rood", True)]


def serai_gordijnen():
    """Zelfde plaats en draaiing als de kamers in serai_kit (gordijn is in kamer-coördinaten gemaakt)."""
    cx, cy = SERAI_C
    d = 20.0 - 1.2 - 2.5
    made = []
    for side, k, kleur, spiegel in SERAI_GORDIJNEN:
        mesh = f"SM_K_Gordijn_{kleur}"
        if not eal.does_asset_exist(f"{ARCH}/{mesh}"):
            continue
        if side == "N":
            x, y, yaw = cx - 13.2 + 4.4 * k, cy + d, 270.0
        elif side == "O":
            x, y, yaw = cx + d, cy - 11.0 + 4.4 * k, 0.0
        else:
            x, y, yaw = cx - d, cy - 11.0 + 4.4 * k, 180.0
        g = kit(f"Serai_Gordijn_{side}{k}", mesh, x, y, yaw, scale_y=-1.0 if spiegel else 1.0)
        g.static_mesh_component.set_collision_profile_name("NoCollision")   # speeltest 2026-12-03: kamers in kunnen
        made.append(g)
    return made


# serai v07: buiten de poort (lokaal t.o.v. SERAI_C; z = grond): handelaar onder een zonnescherm, drinkbak, bagage
SERAI_BUITEN = [
    (f"{ARCH}/SM_K_Luifel", -7.0, -25.0, 0.0), (f"{PROPS}/SM_Markt_Kleed", -7.0, -25.0, 0.0),
    (f"{ARCH}/SM_Zakken", -8.0, -24.3, 15.0), (f"{PROPS}/SM_Markt_Manden_Stapel", -6.0, -24.2, -20.0),
    (f"{PROPS}/SM_Prop_Kruik", -5.8, -25.8, 0.0), (f"{PROPS}/SM_Markt_Aardewerk_Stapel", -8.2, -25.9, 40.0),
    (f"{ARCH}/SM_K_Voerbak", 4.2, -23.4, 0.0), (f"{PROPS}/SM_Prop_KuipWater", 2.9, -23.0, 0.0),
    (f"{ARCH}/SM_Zakken", 8.6, -26.2, 120.0), (f"{PROPS}/SM_Prop_Zak", 9.3, -25.0, 40.0),
]


def kraam_verschuiving():
    """Speeltest 2026-12-03 ("kraampje staat niet goed op de grond"): de helling voor de poort is te steil voor de
    luifel. Zoek binnen 5 m de plek waar de vier palen het minst in hoogte verschillen (stap 0,5 m)."""
    cx, cy = SERAI_C
    bx, by = cx - 7.0, cy - 25.0
    best = (9e9, 0.0, 0.0)
    for i in range(-10, 11):
        for j in range(-10, 11):
            ox, oy = i * 0.5, j * 0.5
            if math.hypot(-7.0 + ox - (-5.5), -25.0 + oy - (-22.0)) < 3.0:   # niet over de lantaarnpaal (poort -5,5)
                continue
            hs = [height(bx + ox + ax, by + oy + ay) for ax in (-1.7, 1.7) for ay in (-1.4, 1.4)]
            best = min(best, (max(hs) - min(hs) + 0.02 * math.hypot(ox, oy), ox, oy))
    return best[1], best[2]


def serai_buiten():
    cx, cy = SERAI_C
    made = []
    ox, oy = kraam_verschuiving()
    log(f"buiten: kraampje {ox:+.1f} / {oy:+.1f} m verschoven naar vlakkere grond")
    for i, (path, dx, dy, yaw) in enumerate(SERAI_BUITEN):
        if not eal.does_asset_exist(path):
            continue
        x, y = cx + dx, cy + dy
        if i <= 5:                                       # luifel, kleed en koopwaar samen verplaatsen
            x, y = x + ox, y + oy
        z = height(x, y)
        if path.endswith(("SM_K_Luifel", "SM_Markt_Kleed")):   # op de laagste paal (rest steekt iets in de grond)
            z = min(height(x + ax, y + ay) for ax in (-1.7, 1.7) for ay in (-1.4, 1.4))
        a = spawn(unreal.StaticMeshActor, world(x, y, z), yaw, f"Serai_Buiten{i}", "Serai")
        a.static_mesh_component.set_static_mesh(eal.load_asset(path))
        a.set_editor_property("tags", [unreal.Name(TAG)])
        made.append(a)
    return made


def serai_weefgetouw():
    """Grondweefgetouw van Golnar in de hof voor haar kamer (oost 1), geweven kant naar haar toe (2026-12-03)."""
    if not eal.does_asset_exist(f"{ARCH}/SM_K_Weefgetouw"):
        return []
    cx, cy = SERAI_C
    return [kit("Serai_Weefgetouw", "SM_K_Weefgetouw", cx + 10.2, cy - 6.6, 180.0)]


# bewoners en hun kamer (setup_npcs.py serai_npcs: slapen voor de eigen kamer), 2026-12-03
SERAI_BEDDEN = [("N", 3), ("W", 0), ("W", 1), ("O", 2), ("N", 5), ("N", 1)]   # Mahrokh, Hovsep, Kamran, Golnar, Salim, Ahmed


def serai_bedden():
    """Slaapmat tegen de achterwand van de kamer van elke bewoner (platform 0,6 m hoog)."""
    if not eal.does_asset_exist(f"{ARCH}/SM_K_Slaapmat"):
        return []
    cx, cy = SERAI_C
    back = 20.0 - 1.2 - 1.0                                  # 1 m voor de achterwand
    made = []
    for side, k in SERAI_BEDDEN:
        if side == "N":
            x, y, yaw = cx - 13.2 + 4.4 * k, cy + back, 0.0
        else:
            x, y, yaw = cx + (back if side == "O" else -back), cy - 11.0 + 4.4 * k, 90.0
        made.append(kit(f"Serai_Bed_{side}{k}", "SM_K_Slaapmat", x, y, yaw, z=SERAI_Z + 0.6))
    return made


def serai_voerbakken():
    """Voerbakken langs de westkant van de hof waar Hovsep en Kamran voeren (setup_npcs.py: p(-10.5, 6.0/8.5), 2026-12-03)."""
    if not eal.does_asset_exist(f"{ARCH}/SM_K_Voerbak"):
        return []
    cx, cy = SERAI_C
    return [kit(f"Serai_Voerbak{k}", "SM_K_Voerbak", cx - 12.0, cy + y, 90.0) for k, y in enumerate((6.0, 8.6))]


def main(argv):
    meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
    n = meta["width_px"]
    raw_path = TERRAIN / f"heightmap_{n}x{n}.r16"
    if not raw_path.exists():
        raise RuntimeError(f"{raw_path} ontbreekt: eerst build_karavaan_heightmap.py")
    if (n - 1) % 127 or raw_path.stat().st_size != n * n * 2:
        # 2026-12-02: een kaart die na new_level zonder landschap werd opgeslagen, liet Unreal bij het laden crashen
        # (CanResolveDataLayers); dus eerst de hoogtekaart controleren, pas dan een kaart maken
        raise RuntimeError(f"hoogtekaart {n}x{n} past niet (127*n + 1, {n * n * 2} bytes): niets gemaakt")
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if "--goten" in argv:
        return alleen_goten()
    if "--dorp" in argv:
        return alleen_dorp()
    if "--geenroutes" in argv:                                # routestenen weg zonder volledige opbouw
        return vervang("Route_", lambda: [], "routestenen")
    if "--rotsgraf" in argv:
        return vervang("Kloof_Rotsgraf", lambda: [kit("Kloof_Rotsgraf", "SM_Rotsgraf", ROTSGRAF[0], ROTSGRAF[1], ROTSGRAF[3],
                                                       folder="Kloof", z=ROTSGRAF[2])], "rotsgraf")
    if "--ezels" in argv:
        return vervang("Ezel", ezels, "ezels")
    if "--paarden" in argv:
        vervang("Rovers_Paard", lambda: [], "oude paarden")            # labels van voor 2026-12-03 (v06)
        return vervang("Rovers_Ros", kamp_paarden, "paarden")
    if "--torens" in argv:                                  # muren v17: alleen de hoektorens opnieuw
        return vervang("Serai_Toren", serai_torens, "torens")
    if "--muren" in argv:                                   # muren v03: alleen de muurdelen opnieuw
        return vervang("Serai_Muur_", serai_muren, "muren")
    if "--buiten" in argv:
        return vervang("Serai_Buiten", serai_buiten, "buiten")
    if "--gordijnen" in argv:
        return vervang("Serai_Gordijn", serai_gordijnen, "gordijnen")
    if "--inrichting" in argv:
        vervang("Serai_Bomen", serai_bomen, "bomen")
        return vervang("Serai_Spul", serai_inrichting, "inrichting")
    if "--voerbakken" in argv:
        return vervang("Serai_Voerbak", serai_voerbakken, "voerbakken")
    if "--bedden" in argv:
        return vervang("Serai_Bed_", serai_bedden, "bedden")
    if "--weefgetouw" in argv:
        return vervang("Serai_Weefgetouw", serai_weefgetouw, "weefgetouw")
    if "--seraitrap" in argv:
        return vervang("Serai_Trap", serai_trap, "seraitrap")
    if "--uitkijk" in argv:
        return vervang("Rovers_Uitkijk", uitkijk_kit, "uitkijk")
    if eal.does_asset_exist(MAP_PATH):
        if "--rebuild" not in argv:
            log(f"{MAP_PATH} bestaat al; --rebuild om opnieuw te bouwen")
            return
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        levels.load_level(MAP_PATH)
        # 2026-12-02: eerst ALLE actors laden. destroy_actors raakt alleen geladen actors; niet-geladen blokken bleven
        # staan en stapelden zich op (grijze blokken die door de bouwset heen staken, z-fighting bij de waterbak).
        wpl = unreal.WorldPartitionBlueprintLibrary
        descs = wpl.get_actor_descs()
        wpl.load_actors([d.guid for d in descs])
        log(f"opnieuw bouwen: {len(descs)} actors in de kaart, alle geladen")
        # 2026-12-02: niet alles weggooien. Zonder WorldDataLayers (en de andere World Partition-actors) crasht het opslaan
        # (CanResolveDataLayers, 08:13 en 09:19). Alleen landschap, licht, blokken en startpunt van dit script.
        keep = ("WorldSettings", "WorldDataLayers", "WorldPartition")
        eas.destroy_actors([a for a in eas.get_all_level_actors()
                            if not any(k in a.get_class().get_name() for k in keep)])
    else:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        if not levels.new_level(MAP_PATH, is_partitioned_world=True):
            raise RuntimeError(f"kon {MAP_PATH} niet aanmaken")

    m = meta["margin_m"]
    top_left = world(-m, SIZE + m)
    land = unreal.EWEditorBlueprintLibrary.create_landscape_from_raw(
        str(raw_path), n, n, unreal.Vector(top_left.x, top_left.y, 0.0), unreal.Vector(100.0, 100.0, meta["zscale_cm"]),
        eal.load_asset(GRID), "Landscape_Karavaan_Gebied1", 4)
    if not land:
        raise RuntimeError("landschap niet gemaakt")

    # licht: middag, hoge zon uit het zuiden (droog en heet); verder zoals Hattem
    sun = spawn(unreal.DirectionalLight, unreal.Vector(0, 0, 20000), -90.0, "Sun", "Lighting", pitch=-55.0)
    # kaarttags voor EWTimeWeatherSubsystem: Zagros ~34 graden N, geen rivierochtendnevel, stof in de middag ❓
    sun.set_editor_property("tags", [unreal.Name(t) for t in KAARTTAGS])
    sc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property("atmosphere_sun_light", True)
    sc.set_editor_property("intensity", 100000.0)
    spawn(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0), label="SkyAtmosphere", folder="Lighting")
    fog = spawn(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0), label="HeightFog", folder="Lighting")
    fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fc.set_editor_property("fog_density", 0.01)
    fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(*DUST_COLOR, 1.0))
    sky = spawn(unreal.SkyLight, unreal.Vector(0, 0, 3000), label="SkyLight", folder="Lighting")
    skc = sky.get_component_by_class(unreal.SkyLightComponent)
    skc.set_mobility(unreal.ComponentMobility.MOVABLE)
    skc.set_editor_property("real_time_capture", True)
    ppv = spawn(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), label="PostProcess_Global", folder="Lighting")
    ppv.set_editor_property("unbound", True)
    pps = ppv.get_editor_property("settings")
    for prop, value in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                        ("auto_exposure_apply_physical_camera_exposure", True), ("camera_iso", 100.0),
                        ("camera_shutter_speed", 500.0), ("depth_of_field_fstop", 11.0), ("auto_exposure_bias", 0.0)):
        pps.set_editor_property("override_" + prop, True)
        pps.set_editor_property(prop, value)
    ppv.set_editor_property("settings", pps)

    # blokken (PLAN_GEBIED1.md): van laag naar hoog
    made = []
    if eal.does_asset_exist(f"{ARCH}/SM_Tent_Zwart"):        # roverskamp (roverskamp.py, 2026-12-02)
        for i, (mesh, x, y, yaw) in enumerate(KAMP):
            if mesh == "SM_Paardenpaal":                         # paal komt met de paarden (kamp_paarden)
                continue
            made.append(kit(f"Rovers_{mesh[3:]}{i}", mesh, x, y, yaw, folder="Rovers", z=KAMP_Z))
    else:
        for i, (x, y, yaw) in enumerate(((62, 70, 20), (75, 66, -10), (90, 78, 40), (70, 90, 0), (95, 95, 70))):
            made.append(block(f"Rovers_Tent{i}", x, y, 4, 6, 2.2, yaw, "Blokmodel/Rovers"))
    if eal.does_asset_exist(f"{ARCH}/SM_Uitkijk_Stenen"):    # uitkijkposten: lage stenen kring (roverskamp.py)
        made += uitkijk_kit()
        made += kamp_paarden()
        made += ezels()
    else:
        made += [block("Rovers_Uitkijk0", 108, 100, 2, 2, 5, 0, "Blokmodel/Rovers"),
                 block("Rovers_Uitkijk1", 52, 102, 2, 2, 5, 0, "Blokmodel/Rovers")]
    if eal.does_asset_exist(f"{ARCH}/SM_Rotsgraf"):          # rotsgraf (kloof.py, 2026-12-03)
        gx, gy, gz, gyaw = ROTSGRAF
        made.append(kit("Kloof_Rotsgraf", "SM_Rotsgraf", gx, gy, gyaw, folder="Kloof", z=gz))
    else:
        made.append(block("Kloof_Rotsgraf", 208, 198, 3, 1.5, 3.5, 45, "Blokmodel/Kloof", sink=-6.0))   # 6 m boven de bodem
    made += serai_kit() or serai(275, 245)                   # bouwset als die er is, anders blokken
    if eal.does_asset_exist(f"{ARCH}/SM_Badhuis"):           # roadmap 2.4b; ingang aan de westkant (lokaal -X)
        made.append(kit("Badhuis", "SM_Badhuis", BAD_C[0], BAD_C[1], 0.0, folder="Rijk", z=BAD_Z))
    if eal.does_asset_exist(f"{ARCH}/SM_Dorpshuis_A"):       # dorpshuizen (dorpshuis.py, 2026-12-02)
        made += dorp_kit()
    else:
        k = 0
        for row, (y0, size, hgt) in enumerate(((300, (6, 7), 3.5), (318, (7, 8), 4.0), (336, (8, 9), 4.5))):
            for col in range(4):
                made.append(block(f"Dorp_Huis{k}", 300 + col * 13 + row * 4, y0, size[0], size[1], hgt, 45, "Blokmodel/Dorp"))
                k += 1
    if eal.does_asset_exist(f"{ARCH}/SM_Reservoir"):         # roadmap 2.5; ingang reservoir west, deur hut west
        made.append(kit("Water_Reservoir", "SM_Reservoir", RES_C[0], RES_C[1], 0.0, folder="Water", z=WATER_Z))
        made.append(kit("Water_Hut", "SM_Waterhut", HUT_C[0], HUT_C[1], 0.0, folder="Water", z=WATER_Z))
        made += goten()
    else:
        made += [block("Water_Hut", 384, 404, 6, 6, 3, 45, "Blokmodel/Water"),
                 block("Water_Reservoir", 372, 392, 10, 10, 1.5, 45, "Blokmodel/Water")]
    if eal.does_asset_exist(f"{ARCH}/SM_Rijkhuis"):          # rijke huizen (rijkhuis.py, 2026-12-02)
        for i, ((x, y), z, yaw) in enumerate(zip(RIJK, RIJK_Z, RIJK_YAW)):
            # 2026-12-03: huis 1 gespiegeld (poort rechts), zodat de drie niet gelijk zijn
            made.append(kit(f"Rijk_Huis{i}", "SM_Rijkhuis", x, y, yaw, folder="Rijk", z=z, scale_x=-1.0 if i == 1 else 1.0))
    else:
        for i, (x, y) in enumerate(((425, 445), (452, 462), (470, 440))):
            made.append(block(f"Rijk_Huis{i}", x, y, 16, 16, 5.5, 45, "Blokmodel/Rijk"))
            made.append(block(f"Rijk_Tuinmuur{i}", x + 12, y + 2, 8, 0.6, 2.2, 45, "Blokmodel/Rijk"))

    # routes zichtbaar maken: platte stenen elke 12 m langs elke route (alleen blokmodel). 2026-12-03: niet meer, de paden
    # staan nu in het grondmateriaal (padmasker); --blokroutes zet ze terug om te testen
    for name, pts, _ in (ROUTES if "--blokroutes" in argv else []):
        k = 0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            for i in range(int(L // 12) + 1):
                f = i * 12 / L if L else 0
                x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
                made.append(block(f"Route_{name.split()[0]}_{k}", x, y, 1.6, 1.6, 0.12, 0, "Blokmodel/Routes", sink=0.05))
                k += 1

    # startpunt: aan de zuidwestrand op de route, kijkend naar het noordoosten (de klim omhoog)
    sx, sy = 6.0, 64.0
    spawn(unreal.PlayerStart, world(sx, sy, height(sx, sy) + 1.2), -45.0, "PlayerStart")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{MAP_PATH} klaar: landschap {n}x{n} m, {len(made)} blokken, speler op {height(sx, sy):.1f} m")


try:
    main(sys.argv[1:])
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
