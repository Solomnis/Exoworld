"""Hoogtes van het BESTAANDE landschap in L_Karavaan_Gebied1 vervangen door de huidige hoogtekaart (kopie van
update_hattem_heights.py, 2026-12-07, lichtstudie v05: bergvoet buiten het speelvierkant). Daaronder de oorspronkelijke uitleg.

--buiten: alleen de actors buiten het speelvierkant (500 x 500 m) opsommen, met hun hoogte t.o.v. de nieuwe grond.

Hoogtes van het BESTAANDE landschap in L_Hattem_1535 vervangen door de huidige hoogtekaart.

Waarom: setup_hattem_map.py --rebuild gooit alle actors weg (huizen, begroeiing, water). Dit script laat alles staan
en schrijft alleen nieuwe hoogtes (bijv. na het graven/dichten van gracht, beek of moderne geulen in
Tools/Terrain/build_hattem_heightmap.py) in het landschap dat setup_hattem_map.py ooit maakte.

Hoe:
  1. leest Art/Terrain/Hattem_1535/heightmap.json + heightmap_<w>x<h>.r16 (of --raw <bestand>, zelfde maat);
  2. laadt de kaart en ALLE landschapsdelen (World Partition: ALandscape + ~20 streaming-proxies);
  3. controleert dat het landschap nog past bij de hoogtekaart: maat en Z-schaal (zscale_cm), anders stopt het
     (hoogtes zouden verschuiven); de hoek (0,0) op RD rd_top_left (zoals setup_hattem_map.py) geeft alleen een waarschuwing;
  4. UEWEditorBlueprintLibrary.ReplaceLandscapeHeightsFromRaw (C++, Source/ExoworldEditor): schrijft in de
     basis-edit-layer (index 0), voegt de edit layers samen (eindhoogtekaart, normalen, collision), maakt de proxies
     dirty en bouwt grass maps / fysieke materialen / Nanite (Build > Build Landscape), tenzij --no-build;
  5. slaat op (externe actorbestanden van de proxies + kaart).
Materiaal en landschapsgras blijven werken: het materiaal en de layer-info's worden niet aangeraakt.
Daarna opnieuw (zie Tools/Terrain/README.md): scatter, water en eventueel het landmasker/blokmodel.

Draaien (editor dicht):
    UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/update_hattem_heights.py --quit"
of in een open editor:  py "<repo>/Tools/Unreal/update_hattem_heights.py"
Opties: --raw <pad>   ander r16-bestand (zelfde maat als heightmap.json)
        --no-build    grass maps/Nanite/fysieke materialen niet meteen bouwen
        --dry-run     alleen laden en controleren, niets schrijven
        --quit        editor sluiten als het klaar is
"""
import json
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Karavaan_Gebied1"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"
ORIGIN_RD = (201330.0, 498760.0)          # zelfde als setup_hattem_map.py
LABEL = "Landscape_Karavaan_Gebied1"


def log(msg):
    unreal.log_warning(f"[EW] hoogtes: {msg}")


def err(msg):
    unreal.log_error(f"[EW] hoogtes: {msg}")


def arg_value(args, name):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
    return None


def run(args):
    meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
    w, h = meta["width_px"], meta["height_px"]
    raw_path = Path(arg_value(args, "--raw") or TERRAIN / f"heightmap_{w}x{h}.r16")
    if not raw_path.is_absolute():
        raw_path = REPO / raw_path
    if not raw_path.exists() or raw_path.stat().st_size != w * h * 2:
        err(f"{raw_path} ontbreekt of is niet {w}x{h} x 16 bit")
        return False

    # Kaart laden (als die nog niet open is)
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != MAP_PATH:
        if not levels.load_level(MAP_PATH):
            err(f"kon {MAP_PATH} niet laden")
            return False

    # World Partition: alle landschapsdelen laden (anders houden niet-geladen proxies de oude hoogtes)
    wpl = unreal.WorldPartitionBlueprintLibrary
    guids = [d.guid for d in wpl.get_actor_descs() if "Landscape" in str(getattr(d, "native_class", ""))]
    if guids:
        wpl.load_actors(guids)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    proxies = [a for a in actors.get_all_level_actors() if isinstance(a, unreal.LandscapeProxy)]
    lands = [a for a in proxies if isinstance(a, unreal.Landscape)]
    log(f"{len(guids)} landschapsdelen geladen, {len(proxies)} proxies in de wereld")
    named = [a for a in lands if a.get_actor_label() == LABEL]
    if len(named) == 1:
        land = named[0]
    elif len(lands) == 1:
        land = lands[0]
    else:
        err(f"verwacht 1 landschap ({LABEL}), gevonden: {[a.get_actor_label() for a in lands]}")
        return False

    if "--buiten" in args:
        import array
        wpl.load_actors([d.guid for d in wpl.get_actor_descs()])   # World Partition: alles, niet alleen het landschap
        hm = array.array("H")
        hm.frombytes(raw_path.read_bytes())          # little-endian op Windows
        c = (w - 1) / 2.0
        n = 0
        for a in actors.get_all_level_actors():
            if isinstance(a, unreal.LandscapeProxy):
                continue
            p = a.get_actor_location()
            if max(abs(p.x), abs(p.y)) <= 25000.0:
                continue
            col, row = int(round(c + p.x / 100.0)), int(round(c + p.y / 100.0))
            if not (0 <= col < w and 0 <= row < h):
                continue
            g = (float(hm[row * w + col]) - 32768.0) * meta["zscale_cm"] / 128.0
            log(f"buiten: {a.get_actor_label()} ({a.get_class().get_name()}) op {p.x / 100:.0f},{p.y / 100:.0f} m, z {p.z / 100:.1f} m, nieuwe grond {g / 100:.1f} m")
            n += 1
        log(f"buiten: {n} actors")
        return True

    # Past het landschap nog bij de hoogtekaart? (positie = hoek (0,0), schaal = 1 m per quad, Z-schaal)
    half = (meta["margin_m"] + meta["size_m"] / 2.0) * 100.0      # setup_karavaan_map.world(-m, SIZE + m)
    top_left = (-half, -half)
    loc = land.get_actor_location()
    scale = land.get_actor_scale3d()
    problems = []
    if abs(loc.x - top_left[0]) > 1.0 or abs(loc.y - top_left[1]) > 1.0 or abs(loc.z) > 1.0:
        # de hoekpunten worden 1-op-1 vervangen, dus een verschoven landschap krijgt toch de juiste vorm; alleen
        # de koppeling met RD/NAP (huizen, water, scatter) klopt dan niet meer -> waarschuwen, niet stoppen
        unreal.log_warning(f"[EW] hoogtes: landschap staat op {loc.x:.0f},{loc.y:.0f},{loc.z:.0f} cm, verwacht "
                           f"{top_left[0]:.0f},{top_left[1]:.0f},0 (setup_hattem_map.py); hoogtes worden toch vervangen")
    m_px = meta.get("meters_per_px", 1.0) * 100.0
    if abs(scale.x - m_px) > 1e-3 or abs(scale.y - m_px) > 1e-3:
        problems.append(f"XY-schaal {scale.x}/{scale.y}, verwacht {m_px}")
    if abs(scale.z - meta["zscale_cm"]) > 1e-3:
        problems.append(f"Z-schaal {scale.z}, verwacht {meta['zscale_cm']} (zscale_cm in heightmap.json)")
    if problems:
        err("landschap past niet bij heightmap.json: " + "; ".join(problems)
            + ". Hoogtes zouden verschuiven; gebruik setup_hattem_map.py --rebuild of pas het script aan.")
        return False
    log(f"landschap {land.get_actor_label()} past bij {raw_path.name} ({w}x{h}, Z-schaal {scale.z})")

    if "--dry-run" in args:
        log("--dry-run: niets geschreven")
        return True

    changed = unreal.EWEditorBlueprintLibrary.replace_landscape_heights_from_raw(
        land, str(raw_path), w, h, 0, "--no-build" not in args)
    if changed < 0:
        err("ReplaceLandscapeHeightsFromRaw mislukt (zie LogExoworld hierboven)")
        return False
    if changed == 0:
        log("hoogtes waren al gelijk; niets opgeslagen")
        return True

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"klaar: {changed} van {w * h} hoekpunten vervangen en opgeslagen. "
        "Nu ook: setup_hattem_scatter.py (bomen op nieuwe grondhoogte) en, als het water veranderde, "
        "build_hattem_water.py + setup_hattem_water.py")
    return True


def main():
    args = sys.argv[1:]
    try:
        run(args)
    finally:
        if "--quit" in args:
            unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


main()
