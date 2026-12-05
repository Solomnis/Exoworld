"""Lichtstudie karavaanland, gebied 1 (2026-12-05, onderwerp `licht`, zie docs/lookdev/licht_versies/README.md).

Zet de lichtwaarden van L_Karavaan_Gebied1 die bepalen hoe licht de schaduwkant is (zon -> grond -> muur):
- zon (DirectionalLight 'Sun'): Indirect Lighting Intensity = hoe sterk het zonlicht in Lumen terugkaatst;
- hemellicht (SkyLight): Intensity;
- nabewerking (PostProcess_Global, de onbegrensde PPV die EWTimeWeatherSubsystem ook stuurt): Lumen Diffuse Color
  Boost (terugkaatsing van bleke leem/zand), Lumen-kwaliteit.
Let op: de PPV-instelling 'Indirect Lighting Intensity' werkt in UE 5.8 NIET op Lumen (alleen op lightmaps/SSGI;
gecontroleerd in de engine-shaders), daarom gaf 2,0 eerder geen verschil.

Waarden die EWTimeWeatherSubsystem elke frame zet (belichting, local exposure, skylight leaking) blijven daar.

  py "<repo>/Tools/Unreal/setup_karavaan_licht.py"            # zet de waarden van de huidige versie
  py "<repo>/Tools/Unreal/setup_karavaan_licht.py" --rapport   # alleen tonen wat er staat (niets veranderen)
  py "<repo>/Tools/Unreal/setup_karavaan_licht.py" --zon-indirect 2 --hemel 1.5 --boost 2   # proefwaarden
  py "<repo>/Tools/Unreal/setup_karavaan_licht.py" --terug     # waarden van voor de lichtstudie (v00)
"""
import argparse
import sys

import unreal

MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"

# versies: (zon indirect, hemel intensity, Lumen diffuse color boost, scene lighting quality, final gather quality)
V00 = dict(zon_indirect=1.0, hemel=1.0, boost=1.0, scene_q=1.0, gather_q=1.0)
# v01 (2026-12-05): zon indirect 2,5 + boost 2 (samen met de bleker grond in setup_karavaan_landscape_material.py):
# schaduwmuur hof 0,47 -> 0,64 van de zonmuur, badhuis 0,48 -> 0,68 van de grond, boogwand 0,32 -> 0,50
HUIDIG = dict(zon_indirect=2.5, hemel=1.0, boost=2.0, scene_q=1.0, gather_q=1.0)


def log(m):
    unreal.log_warning(f"[EW] licht: {m}")


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument("--rapport", action="store_true")
    p.add_argument("--terug", action="store_true")
    for k in HUIDIG:
        p.add_argument("--" + k.replace("_", "-"), type=float)
    a = p.parse_args(argv)
    waarden = dict(V00 if a.terug else HUIDIG)
    for k in waarden:
        v = getattr(a, k)
        if v is not None:
            waarden[k] = v

    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = eas.get_all_level_actors()

    suns = [x for x in actors if isinstance(x, unreal.DirectionalLight)]
    skies = [x for x in actors if isinstance(x, unreal.SkyLight)]
    ppvs = [x for x in actors if isinstance(x, unreal.PostProcessVolume)]
    lands = [x for x in actors if isinstance(x, unreal.LandscapeProxy)]
    for s in suns:
        c = s.get_component_by_class(unreal.DirectionalLightComponent)
        log(f"zon {s.get_actor_label()}: intensity {c.get_editor_property('intensity'):.0f} lux, indirect "
            f"{c.get_editor_property('indirect_lighting_intensity'):.2f}, atmosfeerzon {c.get_editor_property('atmosphere_sun_light')}")
    for s in skies:
        c = s.get_component_by_class(unreal.SkyLightComponent)
        log(f"hemel {s.get_actor_label()}: intensity {c.get_editor_property('intensity'):.2f}, indirect "
            f"{c.get_editor_property('indirect_lighting_intensity'):.2f}, realtime {c.get_editor_property('real_time_capture')}, "
            f"onderkant zwart {c.get_editor_property('lower_hemisphere_is_black')}")
    for v in ppvs:
        st = v.get_editor_property("settings")
        log(f"ppv {v.get_actor_label()}: unbound {v.get_editor_property('unbound')}, prioriteit {v.get_editor_property('priority')}, "
            f"gewicht {v.get_editor_property('blend_weight')}, gi-methode override {st.get_editor_property('override_dynamic_global_illumination_method')}"
            f" {st.get_editor_property('dynamic_global_illumination_method')}, boost {st.get_editor_property('lumen_diffuse_color_boost'):.2f}"
            f" (override {st.get_editor_property('override_lumen_diffuse_color_boost')}), scene-q {st.get_editor_property('lumen_scene_lighting_quality'):.2f},"
            f" gather-q {st.get_editor_property('lumen_final_gather_quality'):.2f}, belichting {st.get_editor_property('auto_exposure_method')}")
    mats = {la.get_editor_property("landscape_material").get_path_name() for la in lands if la.get_editor_property("landscape_material")}
    log(f"landschap: {len(lands)} delen, materiaal {', '.join(sorted(mats))}")
    if a.rapport:
        return

    unbound = [v for v in ppvs if v.get_editor_property("unbound")]
    if len(unbound) != 1:
        log(f"LET OP: {len(unbound)} onbegrensde PPV's (EWTimeWeatherSubsystem neemt de eerste)")
    changed = []
    for s in suns:
        c = s.get_component_by_class(unreal.DirectionalLightComponent)
        if c.get_editor_property("atmosphere_sun_light") and c.get_editor_property("atmosphere_sun_light_index") == 0:
            c.set_editor_property("indirect_lighting_intensity", waarden["zon_indirect"])
            changed.append(s)
    for s in skies:
        s.get_component_by_class(unreal.SkyLightComponent).set_editor_property("intensity", waarden["hemel"])
        changed.append(s)
    for v in unbound:
        st = v.get_editor_property("settings")
        for prop, val in (("lumen_diffuse_color_boost", waarden["boost"]), ("lumen_scene_lighting_quality", waarden["scene_q"]),
                          ("lumen_final_gather_quality", waarden["gather_q"])):
            st.set_editor_property("override_" + prop, True)
            st.set_editor_property(prop, val)
        v.set_editor_property("settings", st)
        changed.append(v)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([x.get_package() for x in changed], False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"gezet {waarden} op {len(changed)} actors, opgeslagen {ok}")


try:
    main(sys.argv[1:])
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
