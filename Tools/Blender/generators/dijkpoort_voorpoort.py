"""Genereert Art/Blender/Era1500/Architecture/Hattem_Dijkpoort_Voorpoort.blend: de voorpoort van de Dijkpoort met twee
verbindingsmuren en een hofje (roadmap Poorten v4 "Verder", B2).

Gebruik:  blender -b --factory-startup -P Tools/Blender/generators/dijkpoort_voorpoort.py
Eerst:    python Tools/Terrain/build_hattem_bridges.py   (bridges.json -> outworks -> Voorpoort_Dijkpoort -> grid)
Opdracht: docs/research/DIJKPOORT_VOORPOORT_OPDRACHT.md, bijgesteld door docs/research/DIJKPOORT_VOORPOORT_ONTWERP.md
(2026-11-15: twee ronde torens met een poortmuur in plaats van een poortgebouw met zadeldak).

Wat bekend is:
- ✅ [V1] de Dijkpoort had een voorpoort, met een verbindingsmuur aan de noordwestzijde (+Y; in 1923 vrijgelegd).
- ✅ [V4] Kouwenhoven 2019: "een buitenpoort met twee torens"; ⚠️ [V5][V6] "two round towers".
- ✅ [V5] in de bewaarde verbindingsmuur zitten schietgaten voor geschut en haakbus (aantal en vorm ❓).
Keuzes ❓: maten, hoogtes, de kegeldaken, het hofje, de deurkamer, de trap, de inrichting.
Game design: brug -> voorpoort -> hofje -> Dijkpoort = de eerste keer dat de speler de stad binnenkomt.

Lokaal (zelfde stelsel als hattem_dijkpoort.py): oorsprong = midden van de Dijkpoort op maaiveld (4,58 m NAP), +X = naar
buiten (noord, veldzijde), +Y = langs de muur (west), Z = omhoog. Draaipunt = oorsprong van de Dijkpoort: de collectie
SM_Poort_Dijkpoort_Voorpoort heeft instance_offset (0, 0, 0) en staat in Unreal op dezelfde plek als de Dijkpoort.

Onderdelen:
- Verbindingsmuren (+Y ✅, -Y ❓): baksteen 1,0 m dik, weergang achter een dichte borstwering met een paar
  schietvensters (kantelen spaarzaam: die zijn vaak 19e-eeuws), aan de hofkant muurbogen op pijlers (verbreden de
  weergang), tufstenen voet die het maaiveld volgt. In de NW-muur sleutelgatschietgaten naar buiten (west) met een nis
  aan de hofkant ✅/❓ (twee: de derde muurboog zit achter de NW-trap). De oostmuur is eenvoudiger (geen schietgaten).
- Twee hoektrappen ❓ (helling <= ~35 graden voor de capsule): NW-trap langs de poortmuur en de NW-muur naar de weergang
  (4,5); oosttrap langs de oostmuur naar de oostweergang (4,5) en verder langs de poortmuur naar de weergang van de
  poortmuur (6,7). Die weergang heeft aan de hofkant een borstwering.
  De stadsmuur staat bij de Dijkpoort NIET haaks op de poortas (walls.json: +Y-kant ~25 graden, -Y-kant ~14 graden
  geknikt). Elke verbindingsmuur begint daarom waar hij midden in het muurlichaam van de stadsmuur zit (CW_EMBED_D),
  berekend uit de muurstukken naast de Dijkpoort in walls.json; zo steekt er aan de stadskant niets uit.
- Poortmuur x GW_X0..GW_X1 over de hele breedte (sluit beide verbindingsmuren af) met een open weergang en borstwering;
  spitsboogdoorgang 3,2 m / aanzet 3,4 m (zelfde als de Dijkpoort); geen valhek. Achter een korte boog aan de veldzijde
  (tussen de torens) een deurkamer met een balkenzoldering, waarin de twee eiken deurvleugels open tegen de wanden staan
  (in een gewone tunnel met spitsboog zou de vrije rand van een open vleugel door het gewelf steken); in de -Y-vleugel
  een klinket (manpoortje).
- Twee ronde torens (Ø TOWER_R * 2) op het talud, laag kegeldak met leien en een vaan; per toren een sleutelgat-bussengat
  naar de brug en een schietsleuf naar het veld.
- Hofje: vloer = het terrein (keien uit het grondmasker); houten drinktrog met emmer tegen de oosttrap, een stenen bank
  tegen de veldgevel van de Dijkpoort; haak met lantaarn naast de doorgang aan de hofkant (SOCKET_Lantaarn).
Alle funderingen lopen tot het laagste maaiveld onder het onderdeel - FOUND (raster uit bridges.json), zodat er op het
talud (x 11..15,4) niets zweeft. Geen helling, bolwerk of brug: die doet de hoofdsessie apart.
Verwering en afwerking: weather_and_finish() uit hattem_gates_1535.py.
Materiaalslots: MI_Baksteen_Groot, MI_Tufsteen, MI_Zandsteen, MI_Leien, MI_Eiken, MI_IJzer, MI_GlasInLood, MI_Linnen.
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import church_kit_v1 as hc  # noqa: E402
import hattem_gates_1535 as hg  # noqa: E402
from church_kit_v1 import (Group, Openings, bm_box, bm_hull, bm_prism, bm_to_object, cut_object, wall_frame,  # noqa: E402
                           arch_profile, profile_prism, arc_bar)
from hattem_gates_1535 import weather_and_finish, vane, ngon  # noqa: E402
from scale_refs import reset_scene, material, box_uv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Art/Blender/Era1500/Architecture/Hattem_Dijkpoort_Voorpoort.blend"
BRIDGES_JSON = ROOT / "Art/Terrain/Hattem_1535/bridges.json"
WALLS_JSON = ROOT / "Art/Terrain/Hattem_1535/walls.json"
NAME = "SM_Poort_Dijkpoort_Voorpoort"
SEED = 1923                     # het jaar waarin de verbindingsmuur werd vrijgelegd

# --- maten (m, lokaal; z boven de oorsprong = maaiveld midden Dijkpoort) — alles ❓ tenzij anders vermeld ---------------
FOUND = 0.5                     # fundering tot zo ver onder het laagste maaiveld onder elk onderdeel
FOOT_H = 0.6                    # tufstenen voet: zo hoog boven het maaiveld (bovenkant volgt het terrein)

# hofje en verbindingsmuren
HOF_X1 = 11.0                   # hof x 3,9 .. 11,0 (kar met paard past tussen de dichte poorten)
HOF_HALF = 7.5                  # binnenkant verbindingsmuren op y = +-HOF_HALF
CW_T = 1.0                      # dikte verbindingsmuur
CW_WALK = 4.5                   # weergang
CW_PAR_TOP = 6.3                # bovenkant borstwering
CW_PAR_T = 0.5                  # dikte borstwering (buitenkant van de muur)
EMB_W, EMB_SILL, EMB_STEP = 0.6, 1.0, 3.2   # schietvensters in de borstwering: breedte, dorpel boven de weergang, afstand
CW_EMBED_D = 1.05               # kopse kant zo ver (dwars op de stadsmuur, vanaf de muurlijn naar buiten) in het
                                # muurlichaam van de stadsmuur (lichaam 0,45 .. 1,65 m)
CW_START_FALLBACK = {1: 3.26, -1: 0.20}   # begin-x als walls.json ontbreekt (berekend 2026-11-15)
CITY_TALUD_D = 1.95             # buitenkant tufsteentalud van de stadsmuur op maaiveld (hattem_walls.TALUD bij z = 0)
ARCH_PIER_W, ARCH_DEPTH = 0.8, 0.4      # muurbogen aan de hofkant: pijlerbreedte en hoe ver ze het hof in steken
ARCH_SPAN = 2.3                 # gewenste afstand tussen de pijlers
ARCH_RISE = 0.55                # pijl van de segmentbogen; kruin 0,45 onder de weergang
NW_PORTS = 3                    # sleutelgatschietgaten in de NW-muur ✅ (aantal ❓): hoogstens één per muurboog; bogen
                                # achter loop B van de NW-trap vallen af (nu 2)
PORT_Z = 1.2                    # onderkant van het ronde gat boven het maaiveld buiten
PORT_R, PORT_SLIT_W, PORT_H = 0.15, 0.1, 0.9    # rond gat, sleuf erboven, totale hoogte
NICHE_W, NICHE_H, NICHE_D = 0.9, 1.2, 0.5       # nis aan de hofkant achter elk schietgat
# trappen (CLAUDE.md: echte treden + onzichtbare helling door de neuzen; capsule max ~45 graden, helling hier <= ~35)
STAIR_W = 1.1                   # breedte van elke trap (1,1 m sinds 2026-11-28: ruimte voor een botsende leuning; was 0,9)
STAIR_X0 = 11.0 - STAIR_W       # trappen tegen de hofkant van de poortmuur lopen van x STAIR_X0 tot HOF_X1
TREAD = 0.285                   # aantrede
RISER_MAX = 0.198               # optrede hoogstens
STAIR_A_Y0 = 2.0                # NW-trap, loop A: langs de poortmuur (+Y-kant) omhoog naar het bordes in de NW-hoek,
NW_A_RISERS = 16                # dan loop B langs de NW-muur (-X) omhoog naar de weergang (4,5)
EAST_TOP = -1.95                # oosttrap: loop E1 langs de oostmuur (+X) naar het bordes in de oosthoek (= weergang 4,5),
                                # loop E2 langs de poortmuur (+Y) naar een bordes op 6,7 dat bij y = EAST_TOP eindigt
GW_RAIL_H, GW_RAIL_T = 1.0, 0.35  # borstwering aan de hofkant van de weergang van de poortmuur

# poortmuur en torens
GW_X0, GW_X1 = 11.0, 13.0       # poortmuur (hofkant .. veldkant), over y +-(HOF_HALF + CW_T)
GW_WALK = 6.7                   # weergang op de poortmuur: hoger dan de verbindingsmuren, want de spitsboog komt tot
                                # 6,17 m boven de doorgang (+ boogrand + zoldering van de deurkamer)
GW_HPAR = 1.2                   # borstwering op de poortmuur (veldzijde)
LIP_X1, LIP_HALF = 13.45, 2.0   # korte boog aan de veldzijde tussen de torens (scharnieren aan zijn binnenkant)
BACK_T = 0.4                    # boog aan de hofkant
PW, PSPRING = 3.2, 3.4          # doorgang: breedte en aanzet van de spitsboog (zelfde als de Dijkpoort)
CHAMBER_HALF = 1.75             # halve breedte van de deurkamer (vleugels liggen tegen de wanden)
CHAMBER_CEIL = 6.42             # onderkant zoldervloer boven de doorgang (boogtop 6,17)
LEAF_T = 0.10                   # dikte deurvleugel
WICKET = (0.7, 1.7)             # klinket in de -Y-vleugel (breedte, hoogte)
TOWER_X, TOWER_Y, TOWER_R = 13.2, 3.9, 2.2      # torens: middelpunt (x, +-y) en straal (Ø 4,4 m)
TOWER_TOP = 9.0                 # bovenkant metselwerk boven het hof
TOWER_CONE = 3.5                # hoogte van het kegeldak
TOWER_SEGS = 24
BENCH_Y = (-3.5, -2.0)          # stenen bank tegen de veldgevel van de Dijkpoort (x 4,1 .. 4,54), naast de doorgang

HINGE_X = LIP_X1 - 0.4          # scharnieren aan de binnenkant van de veldboog; vleugels draaien naar binnen open
CHAMBER_X0 = GW_X0 + BACK_T
GW_HALF = HOF_HALF + CW_T
PASS_XC = (GW_X0 + LIP_X1) / 2  # midden van de doorgang (voor de verwering)


# --- terrein ------------------------------------------------------------------------------------------------------------
def load_grid():
    data = json.loads(BRIDGES_JSON.read_text(encoding="utf-8"))
    ow = next(o for o in data["outworks"] if o.get("id") == "Voorpoort_Dijkpoort")
    return ow, ow["grid"]


OW, GRID = load_grid()


def ground(x, y):
    """Maaiveld (m t.o.v. de oorsprong) bilineair uit het raster; buiten het raster de rand."""
    g = GRID
    fx = min(max((x - g["x0"]) / g["step"], 0.0), g["nx"] - 1.0001)
    fy = min(max((y - g["y0"]) / g["step"], 0.0), g["ny"] - 1.0001)
    ix, iy = int(fx), int(fy)
    tx, ty = fx - ix, fy - iy
    d = g["dz"]
    return ((d[ix][iy] * (1 - tx) + d[ix + 1][iy] * tx) * (1 - ty) +
            (d[ix][iy + 1] * (1 - tx) + d[ix + 1][iy + 1] * tx) * ty)


def ground_range(x0, x1, y0, y1, step=0.25):
    nx, ny = max(1, int(abs(x1 - x0) / step)), max(1, int(abs(y1 - y0) / step))
    hs = [ground(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for i in range(nx + 1) for j in range(ny + 1)]
    return min(hs), max(hs)


# --- stadsmuur naast de Dijkpoort (walls.json) ------------------------------------------------------------------------
def city_wall_lines():
    """Per kant (+1 = +Y/NW, -1 = -Y/oost): muurlijn als (punt, normaal naar buiten) in het lokale stelsel, uit de
    muurstukken die in walls.json direct aan de Dijkpoort grenzen. None als walls.json ontbreekt."""
    if not WALLS_JSON.exists():
        return None
    w = json.loads(WALLS_JSON.read_text(encoding="utf-8"))
    gate = next(g for g in w["gates"] if g["name"] == "Dijkpoort")
    gx, gy = OW["rd"]
    a = math.radians(OW["yaw_rd"])
    ux, uy = math.cos(a), math.sin(a)
    before = max((p for p in w["pieces"] if p["s"][1] <= gate["s"]), key=lambda p: p["s"][1])
    after = min((p for p in w["pieces"] if p["s"][0] >= gate["s"]), key=lambda p: p["s"][0])
    out = {}
    for p in (before, after):
        dx, dy = p["rd"][0] - gx, p["rd"][1] - gy
        cx, cy = dx * ux + dy * uy, -dx * uy + dy * ux
        b = math.radians(p["yaw_rd"] - OW["yaw_rd"])
        nx, ny = -math.sin(b), math.cos(b)                # lokaal +Y van het muurstuk = buiten
        if nx < 0:
            nx, ny = -nx, -ny
        out[1 if cy > 0 else -1] = ((cx, cy), (nx, ny))
    return out


CITY = city_wall_lines()


def city_x(side, d, y):
    """x waar de lijn op afstand d buiten de muurlijn van de stadsmuur (kant side) de lijn y = const snijdt."""
    if not CITY:
        return CW_START_FALLBACK[side] + (d - CW_EMBED_D)
    (cx, cy), (nx, ny) = CITY[side]
    return cx + (d - (y - cy) * ny) / nx


# --- hulpjes ------------------------------------------------------------------------------------------------------------
def prism_xz(outline, y0, y1):
    """Veelhoek in het XZ-vlak (mag hol zijn: golvende onderkant van muurbogen), uitgerekt van y0 tot y1."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in outline]
    b = [bm.verts.new((x, y1, z)) for x, z in outline]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def tuff_foot(g, p0, p1, n, z_bot, seg=1.5):
    """Tufstenen voet langs een gevel van p0 naar p1 (2D), normaal n naar buiten; de bovenkant volgt het maaiveld
    (FOOT_H erboven) met een schuine afzaat zoals de poorten (v4)."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    k = max(1, int(math.ceil(L / seg)))
    for i in range(k):
        pts = []
        for s in (i / k, (i + 1) / k):
            x, y = p0[0] + (p1[0] - p0[0]) * s, p0[1] + (p1[1] - p0[1]) * s
            top = ground(x + n[0] * 0.2, y + n[1] * 0.2) + FOOT_H
            for d, z in ((-0.05, z_bot), (0.14, z_bot), (0.14, top), (-0.05, top + 0.25)):
                pts.append((x + n[0] * d, y + n[1] * d, z))
        g.add("MI_Tufsteen", bm_hull(pts))


def seg_arch_z(x, x_a, x_b, crown, rise):
    """Onderkant van een segmentboog tussen x_a en x_b (kruin crown, pijl rise)."""
    span = x_b - x_a
    rc = (span * span / 4 + rise * rise) / (2 * rise)
    dx = min(abs(x - (x_a + x_b) / 2), span / 2)
    return crown - rc + math.sqrt(max(rc * rc - dx * dx, 0.0))


def keyhole_profile(t, z_bot, r=PORT_R, sw=PORT_SLIT_W, h=PORT_H):
    """Sleutelgat in (t, z): rond gat onderaan (onderkant z_bot), sleuf erboven, totale hoogte h."""
    zc = z_bot + r
    da = math.asin(sw / 2 / r)
    prof = [(t + r * math.cos(a), zc + r * math.sin(a))
            for a in (math.pi / 2 + da + (2 * math.pi - 2 * da) * i / 16 for i in range(17))]
    return prof + [(t + sw / 2, z_bot + h), (t - sw / 2, z_bot + h)]


def keyhole(g, op, fr, t, z_bot, depth=0.75, back=True):
    """Sleutelgat-bussengat (eind 15e eeuw) met een zandstenen dorpel en latei; back = donker achterin (blind gat)."""
    prof = keyhole_profile(t, z_bot)
    op._cutter(profile_prism(fr, prof, 0.3, -depth), "MI_Zandsteen")
    if back:
        g.add("MI_GlasInLood", profile_prism(fr, prof, -depth + 0.02, -depth + 0.05))
    g.add("MI_Zandsteen", bm_hull([fr(tt, d, zz) for tt in (t - 0.3, t + 0.3) for d in (-0.03, 0.05)
                                   for zz in (z_bot - 0.14, z_bot - 0.02)]))
    g.add("MI_Zandsteen", bm_hull([fr(tt, d, zz) for tt in (t - 0.22, t + 0.22) for d in (-0.03, 0.04)
                                   for zz in (z_bot + PORT_H + 0.02, z_bot + PORT_H + 0.14)]))


def coped_parapet(g, fr, t0, t1, z0, z1, d0, d1):
    """Stuk borstwering (baksteen) in frame fr van t0 tot t1, met een zandstenen dekplaat die iets overstekt."""
    g.add("MI_Baksteen_Groot", bm_hull([fr(t, d, z) for t in (t0, t1) for d in (d0, d1) for z in (z0, z1)]))
    g.add("MI_Zandsteen", bm_hull([fr(t, d, z) for t in (t0 - 0.02, t1 + 0.02) for d in (d0 + 0.05, d1 - 0.05)
                                   for z in (z1, z1 + 0.09)]))


def parapet_with_embrasures(g, fr, length, z_walk, d0, d1, rng):
    """Dichte borstwering tot CW_PAR_TOP met om de ~EMB_STEP m een schietvenster (inkeping tot EMB_SILL boven de weergang)."""
    n = max(1, int(length / EMB_STEP))
    cuts = [-length / 2 + length * (k + 0.5) / n + rng.uniform(-0.25, 0.25) for k in range(n)]
    t = -length / 2
    for c in cuts:
        coped_parapet(g, fr, t, c - EMB_W / 2, z_walk, CW_PAR_TOP + rng.uniform(-0.05, 0.03), d0, d1)
        coped_parapet(g, fr, c - EMB_W / 2, c + EMB_W / 2, z_walk, z_walk + EMB_SILL, d0, d1)
        t = c + EMB_W / 2
    coped_parapet(g, fr, t, length / 2, z_walk, CW_PAR_TOP + rng.uniform(-0.05, 0.03), d0, d1)


# --- verbindingsmuren ----------------------------------------------------------------------------------------------------
def connecting_wall(g, op, walls, ucx, side, rng):
    """Verbindingsmuur aan kant side (+1 = NW ✅, -1 = oost ❓). Geeft de pijlers van de muurbogen terug."""
    s = side
    walk = CW_WALK
    y_in, y_out = s * HOF_HALF, s * (HOF_HALF + CW_T)
    ya, yb = sorted((y_in, y_out))
    x_start = city_x(s, CW_EMBED_D, s * (HOF_HALF + CW_T / 2))
    x_vis = city_x(s, CITY_TALUD_D, y_in)                     # hier komt de hofkant uit het talud van de stadsmuur
    x_vis_out = city_x(s, CITY_TALUD_D, y_out)
    print(f"[EW] verbindingsmuur {'+Y (NW)' if s > 0 else '-Y (oost)'}: begint op x = {x_start:.2f} "
          f"(in de stadsmuur), zichtbaar vanaf x = {x_vis:.2f} (hof) / {x_vis_out:.2f} (veld)")

    # lichaam: van de stadsmuur tot in de poortmuur (5 cm overlap, geen samenvallende vlakken). Booleans voor de
    # schietgaten van de NW-muur.
    lo, _ = ground_range(x_start, HOF_X1, ya - 0.5, yb + 0.5)
    z_f = lo - FOUND
    walls.append((bm_box(x_start, HOF_X1 + 0.05, ya, yb, z_f, walk), "MI_Baksteen_Groot"))
    ucx.append(bm_box(x_start, HOF_X1, ya, yb, z_f, walk))
    ypa, ypb = sorted((y_out, y_out - s * CW_PAR_T))
    ucx.append(bm_box(x_start, HOF_X1, ypa, ypb, walk, CW_PAR_TOP))

    # borstwering met schietvensters aan de buitenkant
    fr = wall_frame(((x_start + HOF_X1 + 0.05) / 2, y_out), (0, s))
    parapet_with_embrasures(g, fr, HOF_X1 + 0.05 - x_start, walk, 0.0, -CW_PAR_T, rng)
    # zandstenen waterlijst langs de hofkant van de weergang
    a0, a1 = sorted((y_in - s * (ARCH_DEPTH + 0.06), y_in - s * (ARCH_DEPTH - 0.25)))
    # niet boven de trap die langs deze muur omhoog loopt (2026-11-27, feedback "stuk steen loopt over de trap")
    st0 = STAIRS["x_e1"] if s < 0 else STAIRS["nw_b_end"]
    for xa, xb in ((x_vis - 0.6, st0 - 0.1), (STAIR_X0 + STAIR_W + 0.1, HOF_X1)):
        if xb - xa > 0.2:
            g.add("MI_Zandsteen", bm_box(xa, xb, a0, a1, walk - 0.08, walk))

    # tufstenen voet aan beide kanten
    tuff_foot(g, (x_vis_out - 0.4, y_out), (HOF_X1, y_out), (0, s), z_f)
    tuff_foot(g, (x_vis - 0.4, y_in), (HOF_X1, y_in), (0, -s), z_f)

    # muurbogen aan de hofkant: pijlers + een strook met segmentbogen tot de weergang (weergang 0,9 m breed)
    n_arch = max(1, round((HOF_X1 - x_vis) / ARCH_SPAN))
    hw = ARCH_PIER_W / 2
    c0, c1 = x_vis + hw - 0.1, HOF_X1 - hw
    piers = [c0 + (c1 - c0) * i / n_arch for i in range(n_arch + 1)]
    crown = walk - 0.45
    spring = crown - ARCH_RISE
    ys0, ys1 = sorted((y_in - s * ARCH_DEPTH, y_in + s * 0.01))
    xs = [piers[0] - hw - 0.4]
    for a, b in zip(piers, piers[1:]):
        xa, xb = a + hw, b - hw
        xs += [a - hw, xa] + [xa + (xb - xa) * i / 12 for i in range(1, 12)] + [xb]
    xs += [piers[-1] + hw, HOF_X1 + 0.05]

    def bottom(x):
        for a, b in zip(piers, piers[1:]):
            if a + hw < x < b - hw:
                return seg_arch_z(x, a + hw, b - hw, crown, ARCH_RISE)
        return spring
    outline = [(x, bottom(x)) for x in xs] + [(xs[-1], walk), (xs[0], walk)]
    g.add("MI_Baksteen_Groot", prism_xz(outline, ys0, ys1))
    for c in piers:
        lo_p, _ = ground_range(c - hw, c + hw, ys0, ys1)
        g.add("MI_Baksteen_Groot", bm_box(c - hw, c + hw, ys0, ys1, lo_p - FOUND, spring + 0.01))
        yt0, yt1 = sorted((y_in - s * (ARCH_DEPTH + 0.1), y_in))
        top = ground(c, y_in - s * ARCH_DEPTH) + FOOT_H * 0.8
        g.add("MI_Tufsteen", bm_hull([(x, y, z) for x in (c - hw - 0.06, c + hw + 0.06)
                                      for y, z in ((yt0, lo_p - FOUND), (yt1, lo_p - FOUND), (yt0, top), (yt1, top))]))
        ucx.append(bm_box(c - hw, c + hw, ys0, ys1, lo_p - FOUND, spring))
    ucx.append(bm_box(xs[0], HOF_X1, ys0, ys1, spring, walk))
    # spuwers boven de pijlers: regenwater van de weergang naar het veld
    for c in piers[1:-1]:
        g.add("MI_Zandsteen", bm_hull([(x, y_out + s * dd, z) for x in (c - 0.1, c + 0.1)
                                       for dd, z in ((-0.1, walk - 0.25), (-0.1, walk - 0.02), (0.4, walk - 0.18),
                                                     (0.4, walk - 0.08))]))

    # NW-muur: sleutelgatschietgaten naar buiten (west) ✅ [V5], met een nis aan de hofkant, één per muurboog vanaf de
    # poortmuur (de eerste boog laat de trap vrij)
    ports = []
    if s > 0:
        x_max = STAIRS["nw_b_end"] - NICHE_W / 2 - 0.05            # nissen niet achter loop B van de NW-trap
        bays = []
        for a, b in zip(piers, piers[1:]):
            lo_b, hi_b = a + hw + NICHE_W / 2 + 0.02, min(b - hw - NICHE_W / 2 - 0.02, x_max)
            if lo_b <= hi_b and (a + b) / 2 > x_vis_out + 0.6:
                bays.append(min(max((a + b) / 2, lo_b), hi_b))
        bays = sorted(bays, reverse=True)[:NW_PORTS]
        fo = wall_frame((0.0, y_out), (0, 1))                  # t = -x
        fi = wall_frame((0.0, y_in), (0, -1))                  # t = +x
        for x in bays:
            z_out = ground(x, y_out + 0.5) + PORT_Z
            keyhole(g, op, fo, -x, z_out, depth=CW_T + 0.2, back=False)
            z_n = max(z_out - 0.15, ground(x, y_in - 0.5) + 0.3)     # nis omsluit het hele gat (bovenkant boven de sleuf)
            op._cutter(bm_hull([fi(t, d, z) for t in (x - NICHE_W / 2, x + NICHE_W / 2) for d in (0.3, -NICHE_D)
                                for z in (z_n, z_n + NICHE_H)]), "MI_Baksteen_Groot")
            g.add("MI_Zandsteen", bm_hull([fi(t, d, z) for t in (x - NICHE_W / 2 - 0.05, x + NICHE_W / 2 + 0.05)
                                           for d in (0.06, -NICHE_D + 0.01) for z in (z_n - 0.08, z_n + 0.01)]))
            g.add("MI_Eiken", bm_hull([fi(t, d, z) for t in (x - NICHE_W / 2 - 0.12, x + NICHE_W / 2 + 0.12)
                                       for d in (0.02, -0.25) for z in (z_n + NICHE_H, z_n + NICHE_H + 0.14)]))   # latei
            ports.append((round(x, 2), round(z_out, 2)))
        print(f"[EW] NW-muur: schietgaten (x, onderkant z) {ports}")
    return piers, walk, spring


def stair_plan():
    """Maten van de twee hoektrappen (vóór de muren bepaald: de nissen van de NW-muur blijven vrij van loop B)."""
    y_in = HOF_HALF - ARCH_DEPTH
    z_a = ground(STAIR_X0 + STAIR_W / 2, STAIR_A_Y0)
    n_tot = math.ceil((CW_WALK - z_a) / RISER_MAX)
    r_nw = (CW_WALK - z_a) / n_tot
    n_b = n_tot - NW_A_RISERS
    y_land = STAIR_A_Y0 + (NW_A_RISERS - 1) * TREAD                # begin van het bordes in de NW-hoek
    assert y_land + 0.8 <= y_in, "NW-trap past niet langs de poortmuur (bordes < 0,8 m)"
    n_e2 = math.ceil((GW_WALK - CW_WALK) / RISER_MAX)
    r_e2 = (GW_WALK - CW_WALK) / n_e2
    y_e2 = -y_in + STAIR_W                                          # begin loop E2 (na het bordes in de oosthoek)
    y_top0 = y_e2 + (n_e2 - 1) * TREAD                              # bovenbordes op 6,7
    assert y_top0 < EAST_TOP - 0.8, "oosttrap past niet langs de poortmuur"
    x_e1 = STAIR_X0 - 6.0
    for _ in range(3):                                              # beginpunt hangt af van het maaiveld daar
        z_e1 = ground(x_e1, -y_in + STAIR_W / 2)
        n_e1 = math.ceil((CW_WALK - z_e1) / RISER_MAX)
        x_e1 = STAIR_X0 - (n_e1 - 1) * TREAD
    return dict(z_a=z_a, r_nw=r_nw, n_b=n_b, y_land=y_land, nw_b_end=STAIR_X0 - n_b * TREAD,
                n_e2=n_e2, r_e2=r_e2, y_e2=y_e2, y_top0=y_top0, n_e1=n_e1, x_e1=x_e1, z_e1=z_e1,
                r_e1=(CW_WALK - z_e1) / n_e1)


STAIRS = stair_plan()


def flight(g, ucx, p0, dirv, side, n_treads, z0, r, rail_w=None, rail_collide=True):
    """Rechte trap: zandstenen treden op een gemetselde wig. p0 = hoek bij het eerste stootbord (2D), dirv = looprichting
    omhoog, side = richting van de breedte (STAIR_W). Trede k ligt op z0 + (k+1) r, van k*TREAD tot (k+1)*TREAD.
    UCX: één convexe helling door de neuzen (+ vlak stuk op de bovenste trede)."""
    def P(d, w, z):
        return (p0[0] + dirv[0] * d + side[0] * w, p0[1] + dirv[1] * d + side[1] * w, z)
    run = n_treads * TREAD
    xa, ya, _ = P(0, 0, 0)
    xb, yb, _ = P(run, STAIR_W, 0)
    lo, _ = ground_range(min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb))
    zb = lo - FOUND
    z_top = z0 + n_treads * r
    g.add("MI_Baksteen_Groot", bm_hull([P(d, w, z) for w in (0.0, STAIR_W) for d, z in
                                        ((0.0, zb), (run, zb), (run, z_top - 0.14), (TREAD, z0 + r - 0.14), (0.0, z0 + r - 0.14))]))
    for k in range(n_treads):
        z1 = z0 + (k + 1) * r
        g.add("MI_Zandsteen", bm_hull([P(d, w, z) for d in (k * TREAD - 0.03, (k + 1) * TREAD) for w in (0.0, STAIR_W)
                                       for z in (z1 - 0.12, z1)]))
    if rail_w is not None:
        # eiken leuning aan de open kant (2026-11-27, feedback 2026-11-26 (6)(8) "de trap leidt nergens heen" / "is niet
        # af": steile stenen trap van 0,9 m zonder iets aan de open kant). Staanders tegen de zijkant, een leuningbalk
        # 0,95 m boven de neuzen.
        # buiten de trap, tegen de zijkant van de onderbouw: de trap is 0,9 m en de capsule 0,84 m (met de leuning op de
        # treden strandde de looptest)
        wi = rail_w + (-0.045 if rail_w < STAIR_W / 2 else 0.045)
        npost = max(2, math.ceil(run / 1.3) + 1)
        ds = [0.15 + (run - 0.3) * i / (npost - 1) for i in range(npost)]

        def zt(d):
            return z0 + (min(n_treads - 1, int(d / TREAD)) + 1) * r
        for d in ds:
            g.add("MI_Eiken", bm_hull([P(d + dd, wi + dw, z) for dd in (-0.04, 0.04) for dw in (-0.04, 0.04)
                                       for z in (zt(d) - 0.02, zt(d) + 0.98)]))
        g.add("MI_Eiken", bm_hull([P(d, wi + dw, zt(d) + 0.95 + dz) for d in (ds[0], ds[-1])
                                   for dw in (-0.045, 0.045) for dz in (-0.03, 0.04)]))
        # botsing op de leuning (sinds de trap 1,1 m breed is, 2026-11-28; bij 0,9 m bleef de capsule van 0,84 m tussen
        # leuning en de pijlers van de muurbogen steken): je valt niet meer van de open kant
        if rail_collide:                # E1 niet: daar steken de muurboogpijlers de trap in (capsule klem, looptest 1,7 m)
            ucx.append(bm_hull([P(d, wi + dw, zt(d) + dz) for d in (ds[0], ds[-1]) for dw in (-0.05, 0.05)
                                for dz in (0.25, 1.0)]))
    top = [(-TREAD, z0), ((n_treads - 1) * TREAD, z_top), (run, z_top)]      # helling = optrede / aantrede
    ucx.append(bm_hull([P(d, w, z) for w in (0.0, STAIR_W) for d, z in top] +
                       [P(d, w, zb) for w in (0.0, STAIR_W) for d in (-TREAD, run)]))
    return math.degrees(math.atan2(r, TREAD)), z_top


def landing(g, ucx, x0, x1, y0, y1, z):
    """Bordes: gemetseld blok met een zandstenen plaat."""
    lo, _ = ground_range(x0, x1, y0, y1)
    g.add("MI_Baksteen_Groot", bm_box(x0, x1, y0, y1, lo - FOUND, z - 0.12))
    g.add("MI_Zandsteen", bm_box(x0 - 0.02, x1, y0, y1, z - 0.12, z))
    ucx.append(bm_box(x0, x1, y0, y1, lo - FOUND, z))


def stairs(g, ucx):
    """Twee hoektrappen ❓ (2026-11-15, na feedback: eerst één rechte trap van ~47 graden, te steil voor de capsule).
    NW-trap: loop A langs de hofkant van de poortmuur (+Y), bordes in de NW-hoek, loop B langs de NW-muur (-X) naar de
    weergang (4,5). Oosttrap: loop E1 langs de oostmuur (+X) naar het bordes in de oosthoek (= oostweergang 4,5), loop
    E2 langs de poortmuur (+Y) naar een bordes op 6,7, vanwaar je de weergang van de poortmuur op stapt."""
    st = STAIRS
    y_in = HOF_HALF - ARCH_DEPTH
    a1, z_l = flight(g, ucx, (STAIR_X0, STAIR_A_Y0), (0, 1), (1, 0), NW_A_RISERS - 1, st["z_a"], st["r_nw"], rail_w=0.0)
    z_l += st["r_nw"]                                                # bordes = optrede NW_A_RISERS
    landing(g, ucx, STAIR_X0, HOF_X1, st["y_land"], y_in, z_l)
    a2, z_b = flight(g, ucx, (STAIR_X0, y_in), (-1, 0), (0, -1), st["n_b"], z_l, st["r_nw"], rail_w=STAIR_W)
    a3, z_e = flight(g, ucx, (st["x_e1"], -y_in + STAIR_W), (1, 0), (0, -1), st["n_e1"] - 1, st["z_e1"], st["r_e1"],
                     rail_w=0.0, rail_collide=False)
    landing(g, ucx, STAIR_X0, HOF_X1, -y_in, -y_in + STAIR_W, CW_WALK)
    a4, z_t = flight(g, ucx, (STAIR_X0, st["y_e2"]), (0, 1), (1, 0), st["n_e2"] - 1, CW_WALK, st["r_e2"], rail_w=0.0)
    landing(g, ucx, STAIR_X0, HOF_X1, st["y_top0"], EAST_TOP, GW_WALK)
    print(f"[EW] NW-trap: loop A {NW_A_RISERS - 1} treden + bordes op {z_l:.2f}, loop B {st['n_b']} treden tot {z_b:.2f} "
          f"(x {STAIR_X0:.2f} -> {st['nw_b_end']:.2f}); optrede {st['r_nw']:.3f} / aantrede {TREAD}: {a1:.1f} graden")
    print(f"[EW] oosttrap: E1 {st['n_e1'] - 1} treden x {st['x_e1']:.2f} -> {STAIR_X0:.2f} (optrede {st['r_e1']:.3f}, "
          f"{a3:.1f} graden) + bordes op {CW_WALK}, E2 {st['n_e2'] - 1} treden (optrede {st['r_e2']:.3f}, {a4:.1f} graden) "
          f"+ bordes op {GW_WALK}, y {st['y_top0']:.2f} .. {EAST_TOP}")
    return (a1, a2, a3, a4)


# --- poortmuur en torens --------------------------------------------------------------------------------------------------
def door_leaf(g, s, z_pass, rng):
    """Open eiken deurvleugel (statisch) plat tegen de wand van de deurkamer aan kant s. Vorm = halve spitsboog van de
    doorgang (zelfde als SM_Poort_Deur_Spits_*): aan het scharnier 3,4 m hoog, aan de vrije kant 6,17 m."""
    y_face = s * (PW / 2 + 0.02)                               # zichtkant (buitenkant van de deur, naar het midden)
    y_back = s * (PW / 2 + 0.02 + LEAF_T)
    lo, hi = ground_range(HINGE_X - PW / 2, HINGE_X, y_face, y_back)
    z_bot = (lo + hi) / 2 + 0.03                               # de vloer helt: aan de vrije kant iets in de grond, bij het scharnier een kier

    def top(u):                                                # u = afstand vanaf het scharnier (0 .. PW/2)
        return z_pass + PSPRING + math.sqrt(max(PW * PW - (PW - u) ** 2, 0.0)) - 0.03
    n = 7
    w = (PW / 2 - 0.02) / n
    ya, yb = sorted((y_face, y_back))
    for k in range(n):
        u0, u1 = 0.01 + k * w + 0.004, 0.01 + (k + 1) * w - 0.004
        dz = rng.uniform(-0.015, 0.01)
        g.add("MI_Eiken", bm_hull([(HINGE_X - u, y, z) for u in (u0, u1) for y in (ya, yb)
                                   for z in (z_bot + dz, top(u) + dz)]))
    yi0, yi1 = sorted((y_face, y_face - s * 0.012))
    bands = (z_bot + 0.45, z_pass + 2.3, z_pass + 3.2)
    if s < 0:
        # klinket (manpoortje) ❓: omlijsting van opgelegde latten, ijzeren ring; de banden lopen eromheen
        uc, (ww, wh) = PW / 4 + 0.05, WICKET
        ye0, ye1 = sorted((y_face, y_face - s * 0.03))
        for u0, u1, z0, z1 in ((uc - ww / 2 - 0.06, uc + ww / 2 + 0.06, z_bot + 0.05, z_bot + 0.13),
                               (uc - ww / 2 - 0.06, uc + ww / 2 + 0.06, z_bot + wh, z_bot + wh + 0.08),
                               (uc - ww / 2 - 0.06, uc - ww / 2, z_bot + 0.05, z_bot + wh + 0.08),
                               (uc + ww / 2, uc + ww / 2 + 0.06, z_bot + 0.05, z_bot + wh + 0.08)):
            g.add("MI_Eiken", bm_box(HINGE_X - u1, HINGE_X - u0, ye0, ye1, z0, z1))
        g.add("MI_IJzer", bm_hull([(HINGE_X - uc - ww / 2 + 0.12 + 0.06 * math.cos(a), y_face - s * (0.035 + 0.01 * (k % 2)),
                                    z_bot + 0.95 + 0.06 * math.sin(a)) for k, a in enumerate(i * math.pi / 5 for i in range(10))]))
        for zz in (z_bot + 0.35, z_bot + wh - 0.35):            # gehengen van het klinket
            g.add("MI_IJzer", bm_box(HINGE_X - uc - ww / 2 + 0.02, HINGE_X - uc + ww / 2 - 0.25, *sorted((y_face - s * 0.03, y_face - s * 0.04)),
                                     zz, zz + 0.05))
        bands = (z_pass + 2.3, z_pass + 3.2)
    for zz in bands:
        u1 = PW / 2 - 0.05 if zz < z_pass + PSPRING else PW / 2 - 0.3
        g.add("MI_IJzer", bm_box(HINGE_X - u1, HINGE_X - 0.02, yi0, yi1, zz, zz + 0.07))
    for zz in (z_bot + 0.45, z_pass + 3.2):                     # duimen (scharnierpennen) in de wand
        g.add("MI_IJzer", bm_box(HINGE_X - 0.06, HINGE_X + 0.04, *sorted((s * PW / 2, s * (PW / 2 + 0.04))), zz - 0.05, zz + 0.12))
    return z_bot


def tower(g, op, walls, ucx, sy):
    """Ronde toren op het talud: baksteen op een tufstenen voet, uitgekraagde rand, laag kegeldak met leien en een vaan;
    sleutelgat-bussengat naar de brug, schietsleuf naar het veld."""
    cx, cy, r = TOWER_X, sy * TOWER_Y, TOWER_R
    lo, _ = ground_range(cx - r, cx + r, cy - r, cy + r)
    z_f = lo - FOUND
    walls.append((bm_prism(ngon(cx, cy, r, TOWER_SEGS), z_f, TOWER_TOP), "MI_Baksteen_Groot"))
    ucx.append(bm_prism(ngon(cx, cy, r + 0.05, 12), z_f, TOWER_TOP + 0.4))
    # tufstenen voet in stukken rondom (bovenkant volgt het talud)
    for k in range(TOWER_SEGS):
        pts = []
        for a in (2 * math.pi * k / TOWER_SEGS, 2 * math.pi * (k + 1) / TOWER_SEGS):
            ca, sa = math.cos(a), math.sin(a)
            top = ground(cx + ca * (r + 0.2), cy + sa * (r + 0.2)) + FOOT_H
            for rr, z in ((r - 0.05, z_f), (r + 0.16, z_f), (r + 0.16, top), (r - 0.05, top + 0.25)):
                pts.append((cx + ca * rr, cy + sa * rr, z))
        g.add("MI_Tufsteen", bm_hull(pts))
    # bovenrand: drie verspringende lagen (uitkraging), zandstenen lijst, kegeldak met overstek, vaan
    for k, (dr, z0) in enumerate(((0.08, TOWER_TOP - 0.75), (0.16, TOWER_TOP - 0.5), (0.24, TOWER_TOP - 0.25))):
        g.add("MI_Baksteen_Groot", bm_prism(ngon(cx, cy, r + dr, TOWER_SEGS), z0, z0 + 0.25))
    g.add("MI_Zandsteen", bm_prism(ngon(cx, cy, r + 0.3, TOWER_SEGS), TOWER_TOP - 0.02, TOWER_TOP + 0.1))
    g.add("MI_Leien", bm_hull([(x, y, TOWER_TOP - 0.1) for x, y in ngon(cx, cy, r + 0.55, TOWER_SEGS)] +
                              [(x, y, TOWER_TOP + 0.05) for x, y in ngon(cx, cy, r + 0.55, TOWER_SEGS)] +
                              [(cx, cy, TOWER_TOP + TOWER_CONE)]), uv="roof")
    vane(g, cx, cy, TOWER_TOP + TOWER_CONE - 0.2, 1.4)
    ucx.append(bm_hull([(x, y, TOWER_TOP) for x, y in ngon(cx, cy, r + 0.55, 12)] + [(cx, cy, TOWER_TOP + TOWER_CONE)]))
    # bussengat naar de stadszijde van de brug (x 22,9, y -0,3) en een schietsleuf recht naar het veld, hoog
    ab = math.atan2(-0.3 - cy, 22.9 - cx)
    fr = wall_frame((cx + r * math.cos(ab), cy + r * math.sin(ab)), (math.cos(ab), math.sin(ab)))
    z_out = ground(cx + (r + 0.6) * math.cos(ab), cy + (r + 0.6) * math.sin(ab)) + PORT_Z
    keyhole(g, op, fr, 0.0, z_out)
    af = sy * 0.35
    q = (cx + r * math.cos(af), cy + r * math.sin(af))
    op.window(g, q, (math.cos(af), math.sin(af)), 0.2, 5.6, 6.8, kind="rond", depth=0.5, mullion=False)
    return z_out


def gate_wall(g, op, walls, ucx, rng):
    z_pass = ground(GW_X0, 0.0)                                # maaiveld aan de hofkant van de doorgang
    lo, _ = ground_range(GW_X0, LIP_X1, -GW_HALF, GW_HALF)
    z_f = lo - FOUND
    arch_top = z_pass + PSPRING + PW * 0.87
    print(f"[EW] poortmuur: doorgang op {z_pass:+.2f}, boogtop {arch_top:.2f}, weergang {GW_WALK}, fundering {z_f:+.2f}")
    walls.append((bm_box(GW_X0, GW_X1, -GW_HALF, GW_HALF, z_f, GW_WALK), "MI_Baksteen_Groot"))
    walls.append((bm_box(GW_X1 - 0.05, LIP_X1, -LIP_HALF, LIP_HALF, z_f, GW_WALK + GW_HPAR), "MI_Baksteen_Groot"))
    # borstwering op de poortmuur aan de veldzijde (opzij van de veldboog, die tot dezelfde hoogte doorloopt)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (LIP_HALF - 0.05), sy * GW_HALF))
        fr = wall_frame((GW_X1, (y0 + y1) / 2), (1, 0))
        coped_parapet(g, fr, -(y1 - y0) / 2, (y1 - y0) / 2, GW_WALK - 0.01, GW_WALK + GW_HPAR, 0.0, -0.5)
        ucx.append(bm_box(GW_X0, GW_X1, y0, y1, z_f, GW_WALK))
        ucx.append(bm_box(GW_X1 - 0.5, GW_X1, y0, y1, GW_WALK, GW_WALK + GW_HPAR))
    g.add("MI_Zandsteen", bm_box(GW_X1 - 0.05, LIP_X1 + 0.03, -LIP_HALF + 0.02, LIP_HALF - 0.02,
                                 GW_WALK + GW_HPAR, GW_WALK + GW_HPAR + 0.09))
    # borstwering aan de hofkant van de weergang (geen open rand), met een opening bij het bovenbordes van de oosttrap
    for y0, y1 in ((-GW_HALF, STAIRS["y_top0"]), (EAST_TOP, GW_HALF)):
        fr = wall_frame((GW_X0, (y0 + y1) / 2), (-1, 0))
        coped_parapet(g, fr, -(y1 - y0) / 2, (y1 - y0) / 2, GW_WALK - 0.01, GW_WALK + GW_RAIL_H, 0.0, -GW_RAIL_T)
        ucx.append(bm_box(GW_X0, GW_X0 + GW_RAIL_T, y0, y1, GW_WALK, GW_WALK + GW_RAIL_H))

    # doorgang (spitsboog) door beide bogen; ertussen de deurkamer, hoger en breder, met een balkenzoldering
    f = wall_frame((GW_X0 - 1.0, 0.0), (-1, 0))
    op._cutter(profile_prism(f, arch_profile(PW, z_f - 0.3, z_pass + PSPRING, "spits", 12), 0.0, -(LIP_X1 - GW_X0 + 2.0)),
               "MI_Baksteen_Groot")
    op._cutter(bm_box(CHAMBER_X0, HINGE_X, -CHAMBER_HALF, CHAMBER_HALF, z_f - 0.3, z_pass + CHAMBER_CEIL + 0.08),
               "MI_Baksteen_Groot")
    for xb in [CHAMBER_X0 + 0.2 + i * (HINGE_X - CHAMBER_X0 - 0.4) / 3 for i in range(4)]:      # moerbalken
        g.add("MI_Eiken", bm_box(xb - 0.12, xb + 0.12, -CHAMBER_HALF - 0.02, CHAMBER_HALF + 0.02,
                                 z_pass + CHAMBER_CEIL - 0.24, z_pass + CHAMBER_CEIL))
    g.add("MI_Eiken", bm_box(CHAMBER_X0 - 0.02, HINGE_X + 0.02, -CHAMBER_HALF - 0.02, CHAMBER_HALF + 0.02,
                             z_pass + CHAMBER_CEIL, z_pass + CHAMBER_CEIL + 0.06))                # zoldervloer
    ucx.append(bm_box(GW_X0, LIP_X1, -PW / 2, PW / 2, z_pass + CHAMBER_CEIL - 0.24, GW_WALK))
    for sy in (-1, 1):                                          # dagkanten en kamerwanden naast de doorgang
        y0, y1 = sorted((sy * PW / 2, sy * (CHAMBER_HALF + 0.01)))
        ucx.append(bm_box(GW_X0, CHAMBER_X0, y0, y1, z_f, GW_WALK))
        y0, y1 = sorted((sy * PW / 2, sy * LIP_HALF))
        ucx.append(bm_box(HINGE_X, LIP_X1, y0, y1, z_f, GW_WALK + GW_HPAR))
    ucx.append(bm_box(HINGE_X, LIP_X1, -PW / 2, PW / 2, arch_top, GW_WALK + GW_HPAR))

    # boogranden: zandsteen aan beide kanten, aan de veldzijde een tweede, bakstenen boog eromheen
    for xf, n in ((LIP_X1, (1, 0)), (GW_X0, (-1, 0))):
        fr = wall_frame((xf, 0.0), n)
        arc_bar(g, fr, arch_profile(PW + 0.26, 0.0, z_pass + PSPRING, "spits", 12)[2:], 0.06, -0.02, 0.25, "MI_Zandsteen")
        if xf == LIP_X1:
            arc_bar(g, fr, arch_profile(PW + 0.7, 0.0, z_pass + PSPRING + 0.1, "spits", 12)[2:], 0.04, -0.03, 0.15,
                    "MI_Baksteen_Groot")
    for x in (GW_X0 + 0.25, LIP_X1 - 0.25):                    # schampstenen tegen de dagkanten
        for sy in (-1, 1):
            cx, cy = x, sy * (PW / 2 - 0.12)
            gz = ground(cx, cy)
            g.add("MI_Zandsteen", bm_hull([(cx + a * 0.15, cy + b * 0.12 * (1 - zz / 0.75), gz + zz - (0.15 if zz == 0 else 0))
                                           for a in (-1, 1) for b in (-1, 1) for zz in (0.0, 0.75)] + [(cx, cy, gz + 0.85)]))
    # tufstenen voet langs de hofkant en de veldkant van de poortmuur (buiten de doorgang)
    for sy in (-1, 1):
        tuff_foot(g, (GW_X0, sy * (PW / 2 + 0.02)), (GW_X0, sy * GW_HALF), (-1, 0), z_f)
        tuff_foot(g, (GW_X1, sy * LIP_HALF), (GW_X1, sy * (GW_HALF + 0.14)), (1, 0), z_f)
        tuff_foot(g, (GW_X0 - 0.14, sy * GW_HALF), (GW_X1 + 0.14, sy * GW_HALF), (0, sy), z_f)
        tuff_foot(g, (LIP_X1, sy * (PW / 2 + 0.02)), (LIP_X1, sy * (LIP_HALF + 0.1)), (1, 0), z_f)

    # 2026-11-16 (Dijkpoort vervolg c1): de vleugels zijn niet meer statisch; een AEWGate (setup_hattem_gates.py,
    # EWGate_DijkpoortVoorpoort) met SM_Poort_Deur_Spits_L/R draait ze 's avonds dicht. Alleen de duimen blijven hier.
    for s_ in (-1, 1):
        for zz in (z_pass + 0.5, z_pass + 3.2):
            g.add("MI_IJzer", bm_box(HINGE_X - 0.06, HINGE_X + 0.04, *sorted((s_ * PW / 2, s_ * (PW / 2 + 0.04))),
                                     zz - 0.05, zz + 0.12))
    print(f"[EW] deurvleugels: AEWGate, scharnieren op x = {HINGE_X:.2f}, y = +-{PW / 2:.2f}")

    # haak met lantaarn naast de boog aan de hofkant (zelfde opbouw als bij het huisje van het bolwerk)
    # (2026-11-15: op de hofkant van de pijler onder het bovenbordes van de oosttrap, direct naast de boog)
    hz = z_pass + 3.35
    hy = (STAIRS["y_top0"] + EAST_TOP) / 2
    xw = STAIR_X0
    g.add("MI_IJzer", bm_box(xw - 0.45, xw + 0.02, hy - 0.02, hy + 0.02, hz, hz + 0.04))
    g.add("MI_IJzer", bm_hull([(xw + 0.01, hy + dy, hz + dz) for dy in (-0.05, 0.05) for dz in (-0.25, 0.1)] +
                              [(xw - 0.03, hy, hz - 0.15)]))
    lx, ly, lz = xw - 0.43, hy, hz - 0.25
    g.add("MI_IJzer", bm_box(lx - 0.005, lx + 0.005, ly - 0.005, ly + 0.005, lz + 0.16, hz))
    g.add("MI_IJzer", bm_hull([(lx + dx, ly + dy, lz + 0.16) for dx in (-0.09, 0.09) for dy in (-0.09, 0.09)] + [(lx, ly, lz + 0.24)]))
    g.add("MI_Linnen", bm_box(lx - 0.075, lx + 0.075, ly - 0.075, ly + 0.075, lz - 0.1, lz + 0.15))
    g.add("MI_IJzer", bm_box(lx - 0.09, lx + 0.09, ly - 0.09, ly + 0.09, lz - 0.13, lz - 0.1))
    return (lx, ly, lz)


# --- hof ------------------------------------------------------------------------------------------------------------------
def courtyard(g, ucx, arches, rng):
    """Houten drinktrog met emmer tegen de zijkant van de oosttrap, stenen bank tegen de veldgevel van de Dijkpoort ❓
    (geen stenen bak in een verdedigd hof; ONTWERP §3 punt 11). De muurbogen blijven vrij voor de nissen en de trappen."""
    x_trog = STAIRS["x_e1"] + 0.62 * (STAIR_X0 - STAIRS["x_e1"])
    x_bank = 4.1
    # trog: dikke eiken planken op twee schragen, water erin
    y_w = -(HOF_HALF - ARCH_DEPTH - STAIR_W) + 0.02             # tegen de zijkant van loop E1
    x0, x1 = x_trog - 0.9, x_trog + 0.9
    yb0, yb1 = y_w, y_w + 0.55
    _, hi = ground_range(x0, x1, yb0, yb1)
    z0 = hi + 0.32
    z1 = z0 + 0.38
    for xx in (x0 + 0.25, x1 - 0.25):                          # schragen
        for yy in (yb0 + 0.06, yb1 - 0.06):
            g.add("MI_Eiken", bm_box(xx - 0.05, xx + 0.05, yy - 0.05, yy + 0.05, hi - 0.1, z0))
        g.add("MI_Eiken", bm_box(xx - 0.06, xx + 0.06, yb0, yb1, z0 - 0.08, z0))
    t = 0.06
    g.add("MI_Eiken", bm_box(x0, x1, yb0, yb1, z0, z0 + t))
    for a0, a1, b0, b1 in ((x0, x1, yb0, yb0 + t), (x0, x1, yb1 - t, yb1), (x0, x0 + t, yb0, yb1), (x1 - t, x1, yb0, yb1)):
        g.add("MI_Eiken", bm_box(a0, a1, b0, b1, z0, z1 + rng.uniform(-0.01, 0.0)))
    for xx in (x0 + 0.04, x1 - 0.04):                          # ijzeren klemmen op de hoeken
        g.add("MI_IJzer", bm_box(xx - 0.035, xx + 0.035, yb0 - 0.005, yb1 + 0.005, z1 - 0.12, z1 - 0.06))
    g.add("MI_Pekel", bm_box(x0 + t - 0.005, x1 - t + 0.005, yb0 + t - 0.005, yb1 - t + 0.005, z1 - 0.1, z1 - 0.09))   # water (was MI_GlasInLood: feedback 9 "glas-in-lood in de waterbak")
    ucx.append(bm_box(x0, x1, yb0, yb1, hi - 0.1, z1))
    # emmer ernaast op de grond
    ex, ey = x1 + 0.4, yb0 + 0.35
    ez = ground(ex, ey)
    g.add("MI_Eiken", bm_hull([(x, y, ez - 0.02) for x, y in ngon(ex, ey, 0.13, 10)] +
                              [(x, y, ez + 0.3) for x, y in ngon(ex, ey, 0.16, 10)]))
    for zz in (ez + 0.05, ez + 0.24):
        g.add("MI_IJzer", bm_prism(ngon(ex, ey, 0.135 + (zz - ez) * 0.1 + 0.008, 10), zz, zz + 0.025))
    g.add("MI_IJzer", bm_hull([(ex + 0.16 * math.cos(a), ey + 0.01 * (k % 2), ez + 0.3 + 0.16 * math.sin(a))
                               for k, a in enumerate(i * math.pi / 8 for i in range(9))]))
    # bank: zandstenen zitplank op twee blokken
    b0, b1 = x_bank, x_bank + 0.44                              # diepte langs X, lengte langs Y
    ys0, ys1 = BENCH_Y
    lo, hi = ground_range(b0, b1, ys0, ys1)
    seat = hi + 0.46
    for yy in (ys0 + 0.25, ys1 - 0.25):
        g.add("MI_Zandsteen", bm_box(b0, b1 - 0.05, yy - 0.15, yy + 0.15, lo - 0.15, seat - 0.09))
    g.add("MI_Zandsteen", bm_box(b0, b1, ys0, ys1, seat - 0.1, seat))
    ucx.append(bm_box(b0, b1, ys0, ys1, lo - 0.15, seat))
    # zitplek (2026-11-27, feedback 2026-11-26 (11) "ik kan niet zitten op dit bankje"): AEWSeat via setup_hattem_gates.py
    BANK.update(x=round((b0 + b1) / 2, 3), y=round((ys0 + ys1) / 2, 3), z=round(hi, 3), h=round(seat - hi, 3),
                l=round(ys1 - ys0, 3), d=round(b1 - b0, 3))
    print(f"[EW] hof: trog bij x = {x_trog:.2f} (tegen de oosttrap), bank x {x_bank:.2f}, y {BENCH_Y} (Dijkpoort)")
    tol_table(g, ucx, rng)


# --- tolgaarder (2026-11-16, Dijkpoort vervolg c3): *wechgelt* ✅ [V3]; tafel, geldkist, weegschaal, register ❓ ---------
TOL_X, TOL_Y = (4.9, 6.5), (4.3, 5.0)          # tafelblad; de tolgaarder staat op TOL_SPOT en kijkt naar de weg (-Y)
TOL_SPOT = (5.7, 5.55)


def tol_table(g, ucx, rng):
    (x0, x1), (y0, y1) = TOL_X, TOL_Y
    lo, hi = ground_range(x0, x1, y0, y1)
    top = hi + 0.76
    for xx in (x0 + 0.08, x1 - 0.08):                             # schragen met een regel
        for yy in (y0 + 0.08, y1 - 0.08):
            g.add("MI_Eiken", bm_box(xx - 0.045, xx + 0.045, yy - 0.045, yy + 0.045, lo - 0.05, top - 0.05))
        g.add("MI_Eiken", bm_box(xx - 0.04, xx + 0.04, y0 + 0.08, y1 - 0.08, lo + 0.2, lo + 0.28))
    for k in range(3):                                            # blad van drie planken
        ya, yb = y0 + k * (y1 - y0) / 3 + 0.003, y0 + (k + 1) * (y1 - y0) / 3 - 0.003
        g.add("MI_Eiken", bm_box(x0 - 0.05, x1 + 0.05, ya, yb, top - 0.05 + rng.uniform(-0.004, 0.004), top))
    ucx.append(bm_box(x0 - 0.05, x1 + 0.05, y0, y1, lo - 0.05, top))
    # geldkist met ijzeren banden en slot
    cx0, cx1, cy0, cy1 = x0 + 0.15, x0 + 0.6, y0 + 0.3, y0 + 0.62
    g.add("MI_Eiken", bm_box(cx0, cx1, cy0, cy1, top, top + 0.24))
    g.add("MI_Eiken", bm_hull([(x, y, top + 0.24) for x in (cx0, cx1) for y in (cy0, cy1)] +
                              [(x, (cy0 + cy1) / 2, top + 0.31) for x in (cx0, cx1)]))
    for xx in (cx0 + 0.06, cx1 - 0.09):
        g.add("MI_IJzer", bm_box(xx, xx + 0.03, cy0 - 0.005, cy1 + 0.005, top - 0.002, top + 0.29))
    g.add("MI_IJzer", bm_box((cx0 + cx1) / 2 - 0.04, (cx0 + cx1) / 2 + 0.04, cy0 - 0.012, cy0, top + 0.12, top + 0.2))
    # weegschaal (balans) voor munten: voet, staander, juk, twee schaaltjes
    wx, wy = x0 + 1.0, y0 + 0.42
    g.add("MI_Eiken", bm_box(wx - 0.08, wx + 0.08, wy - 0.06, wy + 0.06, top, top + 0.03))
    g.add("MI_IJzer", bm_box(wx - 0.008, wx + 0.008, wy - 0.008, wy + 0.008, top + 0.03, top + 0.3))
    g.add("MI_IJzer", bm_box(wx - 0.16, wx + 0.16, wy - 0.006, wy + 0.006, top + 0.29, top + 0.305))
    for sx in (-1, 1):
        px = wx + sx * 0.15
        g.add("MI_IJzer", bm_box(px - 0.002, px + 0.002, wy - 0.002, wy + 0.002, top + 0.12, top + 0.29))
        g.add("MI_IJzer", bm_prism(ngon(px, wy, 0.055, 10), top + 0.11, top + 0.125))
    # register (boek) en een stapeltje munten
    g.add("MI_Linnen", bm_box(x1 - 0.42, x1 - 0.12, y0 + 0.12, y0 + 0.34, top, top + 0.035))
    g.add("MI_Eiken", bm_box(x1 - 0.43, x1 - 0.11, y0 + 0.11, y0 + 0.35, top + 0.035, top + 0.045))
    for k in range(4):
        g.add("MI_IJzer", bm_prism(ngon(x1 - 0.6 + k * 0.006, y0 + 0.2, 0.012, 8), top + k * 0.003, top + (k + 1) * 0.003))
    # kruk achter de tafel
    kx, ky = TOL_SPOT[0] + 0.55, TOL_SPOT[1] + 0.25
    kz = ground(kx, ky)
    g.add("MI_Eiken", bm_prism(ngon(kx, ky, 0.17, 10), kz + 0.42, kz + 0.47))
    for a in (0.5, 2.6, 4.7):
        g.add("MI_Eiken", bm_box(kx + 0.11 * math.cos(a) - 0.02, kx + 0.11 * math.cos(a) + 0.02,
                                 ky + 0.11 * math.sin(a) - 0.02, ky + 0.11 * math.sin(a) + 0.02, kz - 0.03, kz + 0.42))
    ucx.append(bm_box(kx - 0.17, kx + 0.17, ky - 0.17, ky + 0.17, kz - 0.03, kz + 0.47))
    print(f"[EW] tolgaarder: tafel x {x0}..{x1}, y {y0}..{y1}, blad op {top:+.2f}, staanplek {TOL_SPOT}")


# --- plakkaat (2026-11-16, Dijkpoort vervolg c4): eigen asset (AEWReadable) naast de stadsboog op de veldgevel van de
# Dijkpoort; draaipunt = midden van de voorkant van het papier, +X = de hof in. Tekst: Config/EWGesprekken.json ⚠️
PLAKKAAT_NAME = "SM_Prop_Plakkaat_Dijkpoort"
PLAKKAAT_AT = (3.97, 2.75)                     # x = voorkant van het papier (gevel x 3,9 = HX in hattem_dijkpoort.py)
PLAKKAAT_W, PLAKKAAT_H, PLAKKAAT_Z = 0.62, 0.8, 1.55   # breedte, hoogte, onderkant boven het maaiveld


def plakkaat(coll):
    g = Group()
    px, py = PLAKKAAT_AT
    z0 = ground(px + 0.3, py) + PLAKKAAT_Z
    w, h = PLAKKAAT_W, PLAKKAAT_H
    g.add("MI_Eiken", bm_box(px - 0.05, px - 0.01, py - w / 2 - 0.08, py + w / 2 + 0.08, z0 - 0.08, z0 + h + 0.12))
    g.add("MI_Eiken", bm_box(px - 0.05, px + 0.04, py - w / 2 - 0.1, py + w / 2 + 0.1, z0 + h + 0.12, z0 + h + 0.17))
    g.add("MI_Linnen", bm_box(px - 0.01, px, py - w / 2, py + w / 2, z0, z0 + h))              # papier
    for yy in (py - w / 2 + 0.03, py + w / 2 - 0.03):                                        # spijkers
        for zz in (z0 + 0.03, z0 + h - 0.03):
            g.add("MI_IJzer", bm_box(px, px + 0.008, yy - 0.008, yy + 0.008, zz - 0.008, zz + 0.008))
    seal = bmesh.new()                                                                       # lakzegel onderaan
    for k in range(10):
        a = 2 * math.pi * k / 10
        for dx in (0.0, 0.006):
            seal.verts.new((px + dx, py + 0.035 * math.cos(a), z0 + 0.12 + 0.035 * math.sin(a)))
    bmesh.ops.convex_hull(seal, input=seal.verts)
    g.add("MI_Baksteen_Groot", seal)
    g.to_objects(coll, PLAKKAAT_NAME)
    zc = z0 + h / 2
    for o in coll.objects:                                        # draaipunt = midden van het papier
        o.data.transform(Matrix.Translation((-px, -py, -zc)))
    ob = bm_to_object(bm_box(-0.06, 0.01, -w / 2 - 0.1, w / 2 + 0.1, -h / 2 - 0.08, h / 2 + 0.17),
                      f"UCX_{PLAKKAAT_NAME}_00", None, coll)
    ob.display_type = "WIRE"
    ob.hide_render = True
    print(f"[EW] plakkaat: midden van het papier op ({px:.2f}, {py:.2f}, {zc:+.2f}) in het stelsel van de Dijkpoort")
    return (px, py, zc)


# --- oprit naar de brug (2026-11-16, roadmap "Dijkpoort vervolg (a)") ----------------------------------------------------
# Eigen asset SM_Poort_Dijkpoort_Oprit, zelfde draaipunt. Hellinglijn uit bridges.json (outwork Oprit_Dijkpoort, gemaakt
# door build_hattem_bridges.py uit DIJK_RAMP in build_hattem_heightmap.py): ~8 % van het hof (x 11) tot het brugeinde.
# Bestraat dek (MI_Straatkeien) tussen bakstenen keermuren met een zandstenen deklaag 0,6 m boven de weg ❓ (ONTWERP §3
# punt 3); aan de waterkant een bakstenen brughoofd onder het brugdek. Het terrein ligt alleen onder de kern op de
# hellinglijn, de rest is het oude talud: de muren gaan tot onder het laagste maaiveld ernaast.
OPRIT_NAME = "SM_Poort_Dijkpoort_Oprit"
RAMP_HALF = 2.3                 # binnenkant keermuren (brugdek 3,2 m tussen de leuningen, schampstenen op 2,15)
RAMP_WALL_T = 0.55
RAMP_PARAPET = 0.6              # bovenkant keermuur boven de weg
RAMP_WALL_X0 = LIP_X1           # muren beginnen bij de veldboog (lopen de torens in)
RAMP_SEG = 1.5
BOLWERK_GAP = (15.9, 16.9)      # opening in de oostelijke keermuur naar de trap van het bolwerk (dijkpoort_bolwerk.py,
                                # ACCESS_X; ONTWERP bolwerk §3.8)


HEKJE = {}
BANK = {}
HEKJE_NAME = "SM_Poort_Hekje"


def hekje_leaf(coll, w):
    """Los blad van het bolwerkhekje, dicht: breedte langs Y (midden y = 0), dikte langs X, onderkant z = 0 (oorsprong
    midden onderaan, zoals de bouwset-deurbladen voor AEWDoor). Twee stijlen, twee regels, vijf spijlen, een schoor."""
    g = Group()
    x0, x1 = -0.025, 0.025
    y0, y1 = -w / 2, w / 2
    for ys in (y0, y1 - 0.08):
        g.add("MI_Eiken", bm_box(x0, x1, ys, ys + 0.08, 0.0, 1.0))
    for zz in (0.12, 0.82):
        g.add("MI_Eiken", bm_box(x0, x1, y0, y1, zz, zz + 0.08))
    for k in range(1, 6):
        yy = y0 + w * k / 6
        g.add("MI_Eiken", bm_box(x0 + 0.01, x1 - 0.01, yy - 0.02, yy + 0.02, 0.12, 0.9))
    g.add("MI_Eiken", bm_hull([(x, y, z) for x in (x0 + 0.01, x1 - 0.01)
                               for y, z in ((y0 + 0.08, 0.2), (y0 + 0.16, 0.2), (y1 - 0.16, 0.82), (y1 - 0.08, 0.82))]))
    for zz in (0.15, 0.8):                                                # gehengen (scharnierkant +y)
        g.add("MI_IJzer", bm_box(x0 - 0.005, x1 + 0.005, y1 - 0.25, y1, zz, zz + 0.04))
    g.to_objects(coll, HEKJE_NAME)
    ob = bm_to_object(bm_box(x0, x1, y0, y1, 0.0, 1.0), f"UCX_{HEKJE_NAME}_00", None, coll)
    ob.display_type = "WIRE"
    ob.hide_render = True


def bolwerk_gap(g, ucx, zr):
    """Toegang naar het bolwerk (2026-11-16): de oostelijke keermuur is bij BOLWERK_GAP open (zie de lus in oprit());
    twee kleine bakstenen pijlers met een zandstenen dekplaat, een zandstenen drempel op wegniveau en een half hoog
    eiken hekje dat open staat, aan de wegkant plat tegen de muur (scharnier aan de pijler bij de brugkant)."""
    yi, yo = -RAMP_HALF, -(RAMP_HALF + RAMP_WALL_T)
    ga, gb = BOLWERK_GAP
    for x0p, x1p in ((ga - 0.3, ga), (gb, gb + 0.3)):
        xm = (x0p + x1p) / 2
        lo, _ = ground_range(x0p, x1p, yo - 1.2, yo)
        top = zr(xm) + RAMP_PARAPET + 0.2
        pts = [(x, y, z) for x in (x0p, x1p) for y in (yi + 0.02, yo) for z in (min(lo, zr(x1p)) - FOUND, top)]
        g.add("MI_Baksteen_Groot", bm_hull(pts))
        ucx.append(bm_hull(pts))
        g.add("MI_Zandsteen", bm_hull([(x, y, top + dz) for x in (x0p - 0.04, x1p + 0.04)
                                        for y in (yi + 0.06, yo - 0.03) for dz in (0.0, 0.1)]))
    # drempel: van de rand van het dek tot het begin van de trap (y -2,9), bovenkant gelijk aan de weg
    zt = zr((ga + gb) / 2) + 0.03
    sill = [(x, y, z) for x in (ga, gb) for y in (yi + 0.05, -2.9) for z in (zt - 0.3, zt)]
    g.add("MI_Zandsteen", bm_hull(sill))
    ucx.append(bm_hull(sill))
    # hekje (2026-11-27, feedback 4 "ik kan dit deurtje niet dicht doen"): niet meer vast open in deze mesh, maar een los
    # blad SM_Poort_Hekje (hekje_leaf) dat setup_hattem_gates.py als AEWDoor neerzet: dicht in de opening, met E open
    # naar de wegkant, scharnier aan de pijler bij de brugkant (x = gb). Plek -> dijkpoort_hof.json "hekje".
    # onderkant 2 cm boven de drempel (drempel = weg + 0,03)
    HEKJE.update(x=round((ga + gb) / 2, 3), y=round(yi - 0.06, 3), z=round(zr((ga + gb) / 2) + 0.05, 3),
                 w=round(gb - ga - 0.06, 3),
                 hinge_x=round(gb, 3))
    print(f"[EW] oprit: opening naar het bolwerk in de oostelijke keermuur, x {ga} .. {gb}, drempel {zt:+.2f}")


def load_ramp():
    data = json.loads(BRIDGES_JSON.read_text(encoding="utf-8"))
    ow = next((o for o in data["outworks"] if o.get("id") == "Oprit_Dijkpoort"), None)
    br = next((b for b in data["bridges"] if b["id"] == "Brug_Dijkpoort"), None)
    return (ow["ramp"] if ow else None), br


def oprit(coll, rng):
    rp, br = load_ramp()
    if rp is None:
        print("[EW] oprit: geen Oprit_Dijkpoort in bridges.json (eerst build_hattem_bridges.py)")
        return 0
    g, ucx = Group(), []
    x0, z0, x1, z1 = rp["x0"], rp["z0"], rp["x1"], rp["z1"]
    xb, yb, th = rp["bridge_x"], rp["bridge_y"], math.radians(rp["bridge_yaw"])

    def zr(x):
        return z0 + (z1 - z0) * (x - x0) / (x1 - x0)

    def x_end(y):                                   # einde haaks op de brugas (de brug staat 6 graden anders)
        return xb - (y - yb) * math.tan(th)
    level = (br["z"] + br["level"]) - OW["z"] if br else -2.88      # grachtpeil t.o.v. de poort
    # dek: één helling (convex), bovenkant 3 cm boven de hellinglijn (het terrein eronder ligt er precies op)
    xs = x0 - 0.3
    H = RAMP_HALF + 0.05
    top = [(xs, -H, zr(xs) + 0.03), (x_end(-H), -H, zr(x_end(-H)) + 0.03),
           (x_end(H), H, zr(x_end(H)) + 0.03), (xs, H, zr(xs) + 0.03)]
    slab = top + [(x, y, z - 0.45) for x, y, z in top]
    g.add("MI_Straatkeien", bm_hull(slab))
    ucx.append(bm_hull(slab))
    # keermuren in stukken van ~1,5 m: bovenkant volgt de helling, onderkant onder het laagste maaiveld ernaast
    for s in (1, -1):
        yi, yo = s * RAMP_HALF, s * (RAMP_HALF + RAMP_WALL_T)
        xe = min(x_end(yi), x_end(yo))
        n = max(1, int(math.ceil((xe - RAMP_WALL_X0) / RAMP_SEG)))
        spans = []
        for i in range(n):
            a, b = RAMP_WALL_X0 + (xe - RAMP_WALL_X0) * i / n, RAMP_WALL_X0 + (xe - RAMP_WALL_X0) * (i + 1) / n
            if s < 0:                   # oostmuur: opening naar het bolwerk overslaan (muur, deklaag, voet en UCX)
                spans += [(a2, b2) for a2, b2 in ((a, min(b, BOLWERK_GAP[0])), (max(a, BOLWERK_GAP[1]), b))
                          if b2 - a2 > 0.01]
            else:
                spans.append((a, b))
        for a, b in spans:
            lo, _ = ground_range(a, b, yo, yo + s * 1.2)
            zb_ = min(lo, zr(b)) - FOUND
            pts = [(x, y, z) for x in (a, b) for y in (yi, yo) for z in (zb_, zr(x) + RAMP_PARAPET - 0.1)]
            g.add("MI_Baksteen_Groot", bm_hull(pts))
            ucx.append(bm_hull(pts))
            # zandstenen deklaag (rollaag), steekt 3 cm uit
            cap = [(x, y, zr(x) + RAMP_PARAPET + dz) for x in (a, b) for y in (yi - s * 0.03, yo + s * 0.03)
                   for dz in (-0.1, 0.0)]
            g.add("MI_Zandsteen", bm_hull(cap))
            # tufstenen voet aan de buitenkant tot 0,4 m boven het maaiveld
            ga_, gb_ = ground(a, yo), ground(b, yo)
            g.add("MI_Tufsteen", bm_hull([(a, yo, zb_), (b, yo, zb_), (a, yo + s * 0.12, zb_), (b, yo + s * 0.12, zb_),
                                          (a, yo, ga_ + 0.4), (b, yo, gb_ + 0.4),
                                          (a, yo + s * 0.12, ga_ + 0.25), (b, yo + s * 0.12, gb_ + 0.25)]))
        # eindpijler bij de brug, iets hoger en breder
        pe = [(x, y, z) for x in (xe - 0.6, xe) for y in (yi, yo + s * 0.1)
              for z in (min(ground(xe, yo), level) - FOUND, zr(xe) + RAMP_PARAPET + 0.2)]
        g.add("MI_Baksteen_Groot", bm_hull(pe))
        ucx.append(bm_hull(pe))
        g.add("MI_Zandsteen", bm_hull([(x, y, zr(xe) + RAMP_PARAPET + 0.2 + dz) for x in (xe - 0.65, xe + 0.05)
                                        for y in (yi - s * 0.05, yo + s * 0.15) for dz in (0.0, 0.12)]))
    bolwerk_gap(g, ucx, zr)
    # brughoofd: bakstenen kopmuur onder het brugeinde tot onder het water, tufstenen voet op de waterlijn
    xf = [(x_end(y), y) for y in (-H - RAMP_WALL_T, H + RAMP_WALL_T)]
    front = [(x + dx, y, z) for x, y in xf for dx in (-0.4, 0.0) for z in (level - 1.0, zr(x) - 0.42)]
    g.add("MI_Baksteen_Groot", bm_hull(front))
    g.add("MI_Tufsteen", bm_hull([(x + dx, y, z) for x, y in xf for dx in (-0.4, 0.06)
                                  for z in (level - 1.0, level + 0.35)]))
    ucx.append(bm_hull(front))
    g.to_objects(coll, OPRIT_NAME)
    xm = (RAMP_WALL_X0 + xb) / 2
    shift = Matrix.Translation((-xm, 0.0, 0.0))
    obs = [o for o in coll.objects if o.type == "MESH"]
    for o in obs:
        o.data.transform(shift)
    weather_and_finish(coll, dict(hx=(xb - RAMP_WALL_X0) / 2, hy=H + RAMP_WALL_T, top=2.0), SEED + 1)
    for o in obs:
        o.data.transform(shift.inverted())
    for i, bm in enumerate(ucx):
        ob = bm_to_object(bm, f"UCX_{OPRIT_NAME}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    print(f"[EW] oprit: x {xs:.2f} .. {xb:.2f}, {zr(xs):+.2f} .. {zr(xb):+.2f} m ({(z0 - z1) / (x1 - x0) * 100:.1f} %), "
          f"grachtpeil {level:+.2f}, {len(ucx)} collision-blokken")
    return len(ucx)


# --- afwerking ------------------------------------------------------------------------------------------------------------
def pre_cuts(coll):
    """Extra snedes in de lange muren (om de 1,5 m langs X en Y), zodat de vertexkleur van weather_and_finish langs de
    muur kan verlopen (die snijdt zelf alleen rond het midden van een poort)."""
    for ob in coll.objects:
        if ob.type != "MESH" or not any(k in ob.name for k in ("Muur", "Baksteen", "Tufsteen")):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for co, no in ([((x * 1.5, 0, 0), (1, 0, 0)) for x in range(0, 11)] +
                       [((0, y * 1.5, 0), (0, 1, 0)) for y in range(-6, 7)]):
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=co, plane_no=no)
        bm.to_mesh(ob.data)
        bm.free()


def build():
    reset_scene()
    for nm, rgb in (("MI_Baksteen_Groot", (0.45, 0.2, 0.15)), ("MI_Zandsteen", (0.7, 0.62, 0.45)),
                    ("MI_Leien", (0.18, 0.19, 0.22)), ("MI_GlasInLood", (0.05, 0.07, 0.06)), ("MI_Eiken", (0.3, 0.22, 0.15)),
                    ("MI_Tufsteen", (0.55, 0.52, 0.45)), ("MI_IJzer", (0.1, 0.1, 0.11)), ("MI_Linnen", (0.7, 0.62, 0.45)),
                    ("MI_Straatkeien", (0.4, 0.37, 0.33)), ("MI_Pekel", (0.09, 0.094, 0.106))):   # Pekel = water in de trog
        hc.MATS[nm] = material(nm, rgb)
    hg.RNG.seed(SEED)
    rng = random.Random(SEED)
    coll = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset = (0, 0, 0)
    g, op, walls, ucx = Group(), Openings(), [], []

    arches = {s: connecting_wall(g, op, walls, ucx, s, rng) for s in (1, -1)}
    angles = stairs(g, ucx)
    lantern = gate_wall(g, op, walls, ucx, rng)
    for sy in (1, -1):
        tower(g, op, walls, ucx, sy)
    courtyard(g, ucx, arches, rng)

    # booleans (doorgang, deurkamer, schietgaten, nissen, sleuven) op de massieve delen; de rest zijn losse stukken
    cut_me = bpy.data.meshes.new("cutters")
    op.cut.to_mesh(cut_me)
    op.cut.free()
    for m in op.cut_mats:
        cut_me.materials.append(hc.MATS[m])
    cutter = bpy.data.objects.new("cutters", cut_me)
    bpy.context.scene.collection.objects.link(cutter)
    for i, (bm, mat) in enumerate(walls):
        box_uv(bm)
        ob = bm_to_object(bm, f"{NAME}_Muur{i:02d}", mat, coll)
        cut_object(ob, cutter, "EXACT", self_intersect=True)
    bpy.data.objects.remove(cutter)
    g.to_objects(coll, NAME)

    # verwering: weather_and_finish rekent met een poort rond x = 0 (vuil in de doorgang), dus tijdelijk verschuiven
    pre_cuts(coll)
    shift = Matrix.Translation((-PASS_XC, 0.0, 0.0))
    obs = [o for o in coll.objects if o.type == "MESH"]
    for o in obs:
        o.data.transform(shift)
    weather_and_finish(coll, dict(hx=(LIP_X1 - GW_X0) / 2, hy=GW_HALF, top=TOWER_TOP), SEED)
    for o in obs:
        o.data.transform(shift.inverted())

    for i, bm in enumerate(ucx):
        ob = bm_to_object(bm, f"UCX_{NAME}_{i:02d}", None, coll)
        ob.display_type = "WIRE"
        ob.hide_render = True
    e = bpy.data.objects.new("SOCKET_Lantaarn", None)
    e.location = lantern
    e.empty_display_size = 0.3
    coll.objects.link(e)
    print(f"[EW] trappen: hellingen {[round(a, 1) for a in angles]} graden")
    print(f"[EW] SOCKET_Lantaarn op ({lantern[0]:.2f}, {lantern[1]:.2f}, {lantern[2]:.2f})")

    coll2 = bpy.data.collections.new(OPRIT_NAME)
    bpy.context.scene.collection.children.link(coll2)
    coll2.instance_offset = (0, 0, 0)
    oprit(coll2, rng)

    coll4 = bpy.data.collections.new(HEKJE_NAME)
    bpy.context.scene.collection.children.link(coll4)
    coll4.instance_offset = (0, 0, 0)
    hekje_leaf(coll4, HEKJE["w"])
    print(f"[EW] hekje: {HEKJE}")

    coll3 = bpy.data.collections.new(PLAKKAAT_NAME)
    bpy.context.scene.collection.children.link(coll3)
    coll3.instance_offset = (0, 0, 0)
    pk = plakkaat(coll3)
    # plekken in het hof voor de Unreal-scripts (setup_hattem_gates.py: plakkaat + voorpoortdeuren; setup_npcs.py: wacht
    # en tolgaarder); stelsel van de Dijkpoort, z t.o.v. de oorsprong (maaiveld midden Dijkpoort)
    hof = {"source": "Tools/Blender/generators/dijkpoort_voorpoort.py", "frame": "lokaal Dijkpoort (m), zie bridges.json",
           "plakkaat": [round(v, 3) for v in pk], "tol_spot": list(TOL_SPOT), "tol_look": [5.7, 3.0],
           "wacht_spot": [9.3, -2.5], "wacht_look": [14.0, 0.0],
           "gate": {"x": HINGE_X, "half": PW / 2, "z": round(ground(HINGE_X, 0.0), 3)},
           "hekje": dict(HEKJE), "bank": dict(BANK)}
    (ROOT / "Art/Terrain/Hattem_1535/dijkpoort_hof.json").write_text(json.dumps(hof, indent=1), encoding="utf-8")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in coll.objects
               if o.type == "MESH" and not o.name.startswith("UCX_"))
    print(f"[EW] {NAME} -> {OUT} ({tris} driehoeken, {len(ucx)} collision-blokken)")


if __name__ == "__main__":
    build()
