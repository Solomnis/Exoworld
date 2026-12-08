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

import math
import unreal

MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1"

# versies. zon_indirect: Indirect Lighting Intensity van de zon; hemel: SkyLight-intensity; boost: Lumen Diffuse Color Boost;
# scene_q/gather_q: Lumen-kwaliteit; le_schaduw: kaarttag EWLocalExposureShadow (local exposure schaduw overdag, -1 = geen
# tag, dan ew.LocalExposureShadowDag 0,5 zoals Hadem); schemer_verz: kaarttag EWTwilightSaturation (-1 = geen tag, 0,65);
# nevel2_*: tweede mistlaag (dichtheid, falloff, hoogte in cm) = stof/luchtperspectief boven het plateau; mie: Mie-verstrooiing
# van de SkyAtmosphere (standaard 0,003996; meer = blekere horizon); ap: Aerial Perspective View Distance Scale (luchtperspectief
# van de atmosfeer: >1 = verte sneller blauwgrijs).
V00 = dict(zon_indirect=1.0, hemel=1.0, boost=1.0, scene_q=1.0, gather_q=1.0, le_schaduw=-1.0, schemer_verz=-1.0,
           nevel2_dichtheid=0.0, nevel2_falloff=0.2, nevel2_hoogte=0.0, mie=0.003996, ap=1.0,
           goud_hoogte=-1.0, goud_exp=-1.0, goud_k=-1.0, demagenta=-1.0, kaats_cd=0.0, hemel_warm=-1.0, dag_verz=-1.0, leem_tint=None,
           nevel_kleur=None, kaats_kleur=(255, 196, 140), mie_kleur=None, kaats_hoogte=15.0, kaats_barn=50.0,
           hemel_kleur=(1.0, 1.0, 1.0), mie_verdeling=1.2, leem_verz=-1.0, lucht_factor=1.0, nevel_falloff=0.2, kaats_afstand=100.0, kaats_pitch=20.0, kaats_maat=(250.0, 120.0), mie_aniso=-1.0, stof=-1.0, kaats_vleugel=None, belichting=-9.0)
# v01 (2026-12-05): zon indirect 2,5 + boost 2 (samen met de bleker grond in setup_karavaan_landscape_material.py):
# schaduwmuur hof 0,47 -> 0,64 van de zonmuur, badhuis 0,48 -> 0,68 van de grond, boogwand 0,32 -> 0,50
V01 = dict(V00, zon_indirect=2.5, boost=2.0)
# v02 (2026-12-05, docs/lookdev/licht_versies/README.md): minder zon-indirect/boost (die maakten de zonnige leem oranjer
# dan v00), meer hemellicht (schaduw neutraler, zoals de refs) en local exposure 0,2 als kaarttag (alleen dit land);
# schemering minder verzadigd (geen roze grond); luchtperspectief (ap 5, Mie x2) en een dunne stoflaag boven het plateau.
HUIDIG = dict(V01, zon_indirect=2.0, boost=1.0, hemel=1.5, le_schaduw=0.2, schemer_verz=0.25, nevel2_dichtheid=0.0015,
              nevel2_falloff=0.015, nevel2_hoogte=4400.0, mie=0.008, ap=3.0)
# v03: namiddag warmer vanaf 50 graden (EWGoldenHour*), schemering minder mauve (EWTwilightDemagenta), warme terugkaatsing
# in de kamers (kaats_cd: RectLights met tag EWDagKaats, sterkte bij volle zon; EWTimeWeatherSubsystem schaalt ze)
HUIDIG = dict(HUIDIG, le_schaduw=0.1, schemer_verz=0.1, goud_hoogte=50.0, goud_exp=1.0, goud_k=4500.0, demagenta=0.25,
              kaats_cd=85000.0, mie=0.05, hemel_kleur=(1.0, 0.94, 0.86))
# v04 (oordeel v03): kaatslampen alleen als de hofvloer vóór de boog in de zon ligt (C++ stralen naar de zon), laag op de
# drempel, breed, warmer dan de vloer, alleen op lichtkanaal 1 (kamers wel, gordijnen niet: geen felle gordijnen); nevel
# neemt toe met de afstand ook op hoogte (falloff 0,004); Mie laag geconcentreerd (verdeling 0,5 km) = bleke horizonband
# met blauwe zenit; MI_K_Leem verzadiging 0,27 (-15 %, ook in setup_muur_material.py)
HUIDIG = dict(HUIDIG, kaats_cd=110000.0, nevel2_falloff=0.004, nevel2_dichtheid=0.0012, mie=0.12, mie_verdeling=0.5,
              ap=4.0, leem_verz=0.27)
# v04b: de lucht was te donker t.o.v. de zonnige grond (lucht boven de rug 0,6x de hofvloer; refs 3x de leem): Sky Luminance
# Factor 1,8 (alleen helderheid van de lucht en wat het hemellicht vangt), hemellicht 1,5 -> 1,0; hemelkleur minder geel
# (leem verz.), schaduw warm via meer terugkaatsing van de zon (indirect 2,5); lampen sqrt(sin), 100 000 cd
HUIDIG = dict(HUIDIG, lucht_factor=1.8, hemel=1.0, hemel_kleur=(1.0, 0.97, 0.93), zon_indirect=2.5, kaats_cd=100000.0,
              leem_verz=0.24)
# v04c (eigen meting v04b): lampen op de hofvloer 1 m vóór de boog, laag en schuin omhoog naar binnen (licht van de vloer,
# geen hete vlek bij de drempel), 75 000 cd (kamer 16.40 1,02 en cam 06 13.00 0,90 > 0,85); hemellicht warmer bij lage zon
# (EWSkyWarm, schaduw R/B 17.30 0,83); leemtint minder oranje (verz. 0,41 > 0,38); nevel blauwgrijs (bergen tint ~300)
HUIDIG = dict(HUIDIG, kaats_cd=75000.0, hemel_warm=0.6, leem_tint=(2.26, 2.12, 1.86), nevel_kleur=(0.80, 0.90, 1.0))
# v04c2 (meting v04c1): geen vlekken meer, L3 bijna overal 0,55-0,85, maar kamers grijsblauw (R/B 0,4-0,8 x zon) en
# EWSkyWarm 0,6 te zwak (schaduw R/B 17.30 0,80): lampen warmer en iets sterker, hemel helemaal mee (C++ doel 1/0,72/0,48)
HUIDIG = dict(HUIDIG, kaats_cd=90000.0, hemel_warm=1.0, kaats_kleur=(255, 165, 95))
# v04c3: bergen = vooral nevel; luchtperspectief maakt de warme grond roder, blauwe nevel erboven = paarsgrijs; nevel
# met cyaanzweem (meer groen) als tegenwicht
HUIDIG = dict(HUIDIG, nevel_kleur=(0.70, 0.92, 1.0))
# v04c3 proef: nevelkleur deed niets op de bergen (hoogtenevel zit laag); de waas is luchtperspectief. Stofwaas (Mie)
# iets minder rood, zodat de bergen van paarsgrijs naar blauwgrijs gaan
HUIDIG = dict(HUIDIG, mie_kleur=(0.75, 1.0, 1.0), mie=0.3)
# v04c4: warm hemellicht verwarmt ook de zonkant (verhouding blijft); schaduw warmer en lichter alleen via meer
# terugkaatsing van de zonnige grond (L1 16.40 0,64, L4 17.30 0,78)
HUIDIG = dict(HUIDIG, zon_indirect=3.5, leem_verz=0.12, leem_tint=(2.22, 2.12, 1.94))   # meer kaatslicht = oranjere zonkant
# v04c7: nevelkleur terug (cyaan deed niets op de bergen, maar gaf een melkige waas in donkere kamers); kaatslampen niet
# in de nevel; bouncekleur voller (boost 1,5): schaduw naast oranje grond warmer (L4 17.30 0,73, bogen 0,37-0,79)
HUIDIG = dict(HUIDIG, nevel_kleur=(0.80, 0.90, 1.0), boost=1.5)
# v04c8: hele beeld iets gedempter (EWDaySaturation; leem 0,43 komt van het licht, het materiaal is al bijna grijs)
HUIDIG = dict(HUIDIG, dag_verz=0.88)
HUIDIG = dict(HUIDIG, kaats_hoogte=80.0, kaats_barn=35.0)
# v05 (oordeel v04: lucht grijs, zenit verz. 0,18): stof lager (Mie-verdeling 0,5 -> 0,25 km), zenit weer diepblauw
HUIDIG = dict(HUIDIG, mie_verdeling=0.25)
# v05b: bergen zijn ~95 % waas (30 % donkerder gesteente = 1 % donkerdere berg): luchtperspectief 4 -> 2
HUIDIG = dict(HUIDIG, kaats_cd=110000.0, zon_indirect=4.0)   # v05b: diepblauwe lucht = minder warm vullicht (L1 16.40 0,69, boog 0,47)
HUIDIG = dict(HUIDIG, mie=0.5)   # v06: stof laag en meer: bleke lichte band vlak boven de horizon (L7, rug/lucht L8)
HUIDIG = dict(HUIDIG, nevel2_dichtheid=0.0006)   # v06f: lage stofnevel halveren: de egale band verbergt de bergvoet (rechte lijn, oordeel v05 L8)
HUIDIG = dict(HUIDIG, kaats_cd=160000.0, hemel_warm=1.4)   # v06b-hof: kamers 16.40 (0,49) en 17.30 (R/B 0,69) te donker/koel
# v07b proef nevel_falloff 0,5: geen verschil (de band aan de bergvoet is niet de hoogtemist), niet gebruikt
HUIDIG = dict(HUIDIG, kaats_cd=150000.0, kaats_barn=60.0, kaats_hoogte=120.0, kaats_pitch=40.0, kaats_maat=(350.0, 250.0))   # v07i: grotere bron + bredere bundel (om 18.36 een lichtkolom midden op de achterwand); v07h: steiler omhoog (plafond + bovenkant achterwand, zoals kaatslicht van de vloer); v07g barn 80 + 2,5 m: kamers donkerder (19 R/B 0,50); v07f: lampen nu recht voor de boog (v07e); 220 000 + barn 60 gaf een gloed onderaan de achterwand en oranje stroken om 18.36
# v08b proef zon_indirect 6,0: cam 06 0,82 -> 0,88, cam 14 gelijk, leem verz. 0,40 (> 0,38): niet gebruikt. v08: bogen ZW grijskoel (cam 14 R/B 0,74); proef: hemel uit 0,73, Lumen uit 0,49 = de warmte komt van het kaatslicht van de zonnige vloer
HUIDIG = dict(HUIDIG, kaats_cd=400000.0)   # v08c: met de zachte brede bron (v07i) telden de lampen nauwelijks mee
# v09c proef: lampen zonder Lumen-kaatsing (indirect 0) op 500 000: kamer 08 0,47 (de lamp bereikt die wand alleen via
# Lumen), cam 06 schaduwmuur 0,94: niet gebruikt.
HUIDIG = dict(HUIDIG, kaats_cd=250000.0)   # v09: warme binnenpleister doet nu het werk; 400 000 maakte cam 06 schaduwmuur 13.00 koeler (0,97)
# v09d proef mie_aniso 0,65: lucht cam 14 gelijk (0,09); het "witte" vlak rechts is een berg in de stofmist (mist uit: donkere wand)
HUIDIG = dict(HUIDIG, kaats_kleur=(255, 200, 135))   # v10b (v10a 255/190/135: tint 22-23): kamers lazen terracotta (tint 19-22); minder rood kaatslicht
HUIDIG = dict(HUIDIG, kaats_vleugel={"N": (1.0, (255, 225, 190)), "O": (1.0, (255, 225, 190)), "Z": (1.4, None), "W": (1.4, None)})   # v12d-proef 1,8: cam 06 niet warmer (0,96), terug   # v11 (oordeel v10 L5): N/O-bogen te warm (R/B 2,0-2,2), ZW net te koud (0,98). v11d N/O (1,0; 255/225/190): 17.30 0,75 en 18.36 0,69 te koel; v11e (255/212/160): 13.00 2,04 / 17.30 0,96. v11f x1,15 + C++ ew.KaatsWarmK 1500: 16.40 1,95. Nu x1,0
HUIDIG = dict(HUIDIG, stof=0.015)
# muren v17-proeven belichting (kaarttag EWExposureBias, sleutel belichting): +0,3/0,45/0,55 EV maakt de muur 154/160/167
# (doel ~177), maar cam 06 schaduwmuur R/B zakt naar 0,88-0,92 (L4) en boog 08 naar 1,92-2,13 (L5); leem x1,2 idem. Niet gezet. (kaarttag EWExposureBias)   # muren v17: leem x1,2 lichter (zelfde tint/verz.; setup_muur_material TINT)   # v09e: stofmist (EWDust, kaarttag; setup_karavaan_map 0,03) halveren: om 16.40 waren de bergen aan de zonkant weggewassen
HUIDIG = dict(HUIDIG, mie=0.4)   # v07: lucht cam 14 16.40 melkwit bij Mie 0,5 (oordeel v06 punt 3)
HUIDIG = dict(HUIDIG, ap=2.0)   # v06: met verweerde graten minder waas nodig (bergen waren ~helemaal waas, rug = lucht); v05d: 2 gaf textuurcontrast 1,04x (geen waas op de graten), 4 een egaal grijs gordijn
HUIDIG = dict(HUIDIG, leem_tint=(2.62, 2.46, 2.10))
HUIDIG = dict(HUIDIG, belichting=0.4, hemel=0.85, le_schaduw=0.0)   # muren v19f (regisseur v18 M8 "~17 % te donker"): leem zon poort 127 -> 149 (licht_m19f2); schaduw/zon-verhoudingen bijna gelijk (01 0,59, 06 0,67 R/B 0,87, 13 0,92)   # muren v19f: zelfde als setup_muur_material TINT (dit script zette de oude tint terug)
TAGS = {"le_schaduw": "EWLocalExposureShadow", "schemer_verz": "EWTwilightSaturation", "goud_hoogte": "EWGoldenHourElev",
        "goud_exp": "EWGoldenHourExp", "goud_k": "EWGoldenHourK", "demagenta": "EWTwilightDemagenta",
        "hemel_warm": "EWSkyWarm", "dag_verz": "EWDaySaturation", "stof": "EWDust", "belichting": "EWExposureBias"}
KAATS_TAG = "EWDagKaats"


FOG_PROPS = ("fog_density", "fog_height_falloff", "second_fog_data", "fog_inscattering_luminance", "directional_inscattering_luminance",
             "directional_inscattering_exponent", "start_distance", "fog_max_opacity", "fog_cutoff_distance", "volumetric_fog",
             "volumetric_fog_distance", "volumetric_fog_albedo", "volumetric_fog_extinction_scale")
ATMO_PROPS = ("mie_scattering_scale", "mie_scattering", "mie_absorption_scale", "mie_absorption", "mie_anisotropy",
              "mie_exponential_distribution", "rayleigh_scattering_scale", "rayleigh_exponential_distribution",
              "aerial_pespective_view_distance_scale", "height_fog_contribution", "aerial_perspective_start_depth",
              "ground_albedo", "multi_scattering_factor")


def log(m):
    unreal.log_warning(f"[EW] licht: {m}")


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument("--rapport", action="store_true")
    p.add_argument("--terug", action="store_true")
    for k in HUIDIG:
        if k not in ("hemel_kleur", "leem_tint", "nevel_kleur", "kaats_kleur", "mie_kleur", "kaats_maat", "kaats_vleugel"):
            p.add_argument("--" + k.replace("_", "-"), type=float)
    a = p.parse_args(argv)
    waarden = dict(V00 if a.terug else HUIDIG)
    for k in waarden:
        v = getattr(a, k, None)
        if v is not None:
            waarden[k] = v

    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if ues.get_editor_world().get_path_name().split(".")[0] != MAP_PATH:
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError("er staat een onopgeslagen kaart open: niets gedaan")
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if not a.rapport:                                       # kamers kunnen ruimtelijk geladen zijn (World Partition)
        wpl = unreal.WorldPartitionBlueprintLibrary
        wpl.load_actors([d.guid for d in wpl.get_actor_descs()])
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
    for s in suns:
        log(f"zon-tags: {[str(t) for t in s.get_editor_property('tags')]}")
    for cls, comp, props in ((unreal.ExponentialHeightFog, unreal.ExponentialHeightFogComponent, FOG_PROPS),
                             (unreal.SkyAtmosphere, unreal.SkyAtmosphereComponent, ATMO_PROPS)):
        for x in [y for y in actors if isinstance(y, cls)]:
            c = x.get_component_by_class(comp)
            vals = []
            for prop in props:
                try:
                    vals.append(f"{prop}={c.get_editor_property(prop)}")
                except Exception:  # noqa: BLE001
                    vals.append(f"{prop}=?")
            log(f"{x.get_actor_label()} (z {x.get_actor_location().z:.0f}): " + ", ".join(vals))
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
        sl = s.get_component_by_class(unreal.SkyLightComponent)
        sl.set_editor_property("intensity", waarden["hemel"])
        # v03: hemellicht licht warm (stoflucht + zonnige grond rondom); schaduw R/B was 0,84-0,92 x de zonkant
        hk = waarden["hemel_kleur"]
        sl.set_editor_property("light_color", unreal.Color(r=round(255 * hk[0]), g=round(255 * hk[1]), b=round(255 * hk[2]), a=255))
        changed.append(s)
    for v in unbound:
        st = v.get_editor_property("settings")
        for prop, val in (("lumen_diffuse_color_boost", waarden["boost"]), ("lumen_scene_lighting_quality", waarden["scene_q"]),
                          ("lumen_final_gather_quality", waarden["gather_q"])):
            st.set_editor_property("override_" + prop, True)
            st.set_editor_property(prop, val)
        v.set_editor_property("settings", st)
        changed.append(v)
    for s in suns:
        c = s.get_component_by_class(unreal.DirectionalLightComponent)
        if not (c.get_editor_property("atmosphere_sun_light") and c.get_editor_property("atmosphere_sun_light_index") == 0):
            continue
        tags = [str(t) for t in s.get_editor_property("tags") if str(t).split("=")[0] not in TAGS.values()]
        for k, tag in TAGS.items():
            if waarden[k] >= 0:
                tags.append(f"{tag}={waarden[k]:g}")
        s.set_editor_property("tags", [unreal.Name(t) for t in tags])
        log(f"zon-tags nu: {tags}")
    for f in [y for y in actors if isinstance(y, unreal.ExponentialHeightFog)]:
        fc = f.get_component_by_class(unreal.ExponentialHeightFogComponent)
        d2 = fc.get_editor_property("second_fog_data")
        d2.set_editor_property("fog_density", waarden["nevel2_dichtheid"])
        d2.set_editor_property("fog_height_falloff", waarden["nevel2_falloff"])
        d2.set_editor_property("fog_height_offset", waarden["nevel2_hoogte"] - f.get_actor_location().z)
        fc.set_editor_property("second_fog_data", d2)
        # v07: hoofdmist (dichtheid zet EWTimeWeatherSubsystem: weer + EWDust x warmte) steiler laten afnemen met de hoogte:
        # bij 0,2 lag er een egale stofband van ~100 m over de bergvoet (oordeel v06 L8) en was de lucht om 16.40 melkwit
        fc.set_editor_property("fog_height_falloff", waarden["nevel_falloff"])
        if waarden["nevel_kleur"]:
            # v04c: de kleur van de nevel vermenigvuldigt het luchtlicht in de nevel; blauwgrijs i.p.v. paarsig op de bergen
            oud_k = fc.get_editor_property("fog_inscattering_luminance")
            nk = waarden["nevel_kleur"]
            m = max(oud_k.r, oud_k.g, oud_k.b, 1e-4)
            fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(m * nk[0], m * nk[1], m * nk[2], 1.0))
            log(f"nevelkleur {oud_k} -> {fc.get_editor_property('fog_inscattering_luminance')}")
        changed.append(f)
    for x in [y for y in actors if isinstance(y, unreal.SkyAtmosphere)]:
        sa = x.get_component_by_class(unreal.SkyAtmosphereComponent)
        sa.set_editor_property("mie_scattering_scale", waarden["mie"])
        sa.set_editor_property("mie_exponential_distribution", waarden["mie_verdeling"])
        if waarden["mie_aniso"] >= 0:
            # v09 (oordeel v08 punt 3): om 16.40 een melkwitte lucht aan de zonkant = de voorwaartse stralenkrans van het stof
            sa.set_editor_property("mie_anisotropy", waarden["mie_aniso"])
        mk = waarden["mie_kleur"] or (1.0, 1.0, 1.0)
        sa.set_editor_property("mie_scattering", unreal.LinearColor(mk[0], mk[1], mk[2], 1.0))
        sa.set_editor_property("sky_luminance_factor", unreal.LinearColor(waarden["lucht_factor"], waarden["lucht_factor"], waarden["lucht_factor"], 1.0))
        sa.set_editor_property("aerial_pespective_view_distance_scale", waarden["ap"])
        changed.append(x)
    old_pk = []
    oud = [y for y in actors if y.actor_has_tag(KAATS_TAG)]
    if oud:
        old_pk = [y.get_package() for y in oud]
        eas.destroy_actors(oud)
    n_kaats = 0
    if waarden["kaats_cd"] > 0:
        kamers = [y for y in actors if isinstance(y, unreal.StaticMeshActor) and y.static_mesh_component.static_mesh
                  and y.static_mesh_component.static_mesh.get_name() == "SM_Serai_Kamer"]
        if kamers:
            cx = sum(k.get_actor_location().x for k in kamers) / len(kamers)
            cy = sum(k.get_actor_location().y for k in kamers) / len(kamers)
        for k in kamers:
            org, ext = k.get_actor_bounds(False)
            dx, dy = cx - org.x, cy - org.y
            ln = max((dx * dx + dy * dy) ** 0.5, 1.0)
            ux, uy = dx / ln, dy / ln                       # naar de hof (open kant)
            # v07 (kamer 08 reageerde niet op de lamp): de richting naar het hofmidden is voor kamers aan het eind van een
            # vleugel schuin; de lamp stond dan half voor een pijler en scheen scheef de kamer in. Recht op de vleugelas.
            ux, uy = (math.copysign(1.0, ux), 0.0) if abs(ux) >= abs(uy) else (0.0, math.copysign(1.0, uy))
            half = abs(ux) * ext.x + abs(uy) * ext.y
            # v04c: op de hofvloer 1 m vóór de boog, 15 cm hoog, 20 graden omhoog de kamer in (licht van de zonnige vloer;
            # v04: op de drempel gaf het hete vlekken op de kamervloer). De C++ meet de vloer 1,2-5,4 m vóór de lamp.
            # v04d: 80 cm hoog met een smallere bundel (barn door 35): op 15 cm scheen de lamp van dichtbij op de voorkant van de
            # kamervloer (felle oranje strook langs de onderrand van de bogen om 16.40-17.30)
            pos = unreal.Vector(org.x + ux * (half + waarden["kaats_afstand"]), org.y + uy * (half + waarden["kaats_afstand"]), org.z - ext.z + waarden["kaats_hoogte"])
            yaw = math.degrees(math.atan2(-uy, -ux))        # de kamer in
            la = eas.spawn_actor_from_class(unreal.RectLight, pos, unreal.Rotator(roll=0.0, pitch=waarden["kaats_pitch"], yaw=yaw))
            la.set_actor_label(f"Licht_Kaats_{k.get_actor_label()}")
            la.set_folder_path("Lighting/Karavaan")
            la.set_editor_property("tags", [unreal.Name(KAATS_TAG)])
            lc = la.get_component_by_class(unreal.RectLightComponent)
            lc.set_mobility(unreal.ComponentMobility.MOVABLE)
            lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            # v11: per vleugel (kant waar de kamer naar de hof opent; wereld -Y = noord): (factor, kleur of None)
            vl = ("N" if uy > 0 else "Z") if uy != 0 else ("W" if ux > 0 else "O")
            vf, vk = (waarden["kaats_vleugel"] or {}).get(vl, (1.0, None))
            lc.set_editor_property("intensity", waarden["kaats_cd"] * vf)
            lc.set_editor_property("source_width", waarden["kaats_maat"][0])
            lc.set_editor_property("source_height", waarden["kaats_maat"][1])
            lc.set_editor_property("barn_door_angle", waarden["kaats_barn"])
            lc.set_editor_property("barn_door_length", 20.0)
            lc.set_editor_property("lighting_channels", unreal.LightingChannels(channel0=False, channel1=True, channel2=False))
            lc.set_editor_property("attenuation_radius", 800.0)
            lc.set_editor_property("cast_shadows", False)
            lc.set_editor_property("volumetric_scattering_intensity", 0.0)
            kk = vk or waarden["kaats_kleur"]
            lc.set_editor_property("light_color", unreal.Color(r=kk[0], g=kk[1], b=kk[2], a=255))   # warmer dan de zonnige hofgrond
            if la.get_editor_property("is_spatially_loaded"):
                la.set_editor_property("is_spatially_loaded", False)
            changed.append(la)
            n_kaats += 1
            log(f"kaatslamp {k.get_actor_label()}: vleugel {vl}, x{vf}, kleur {kk}")
    # kamers ontvangen kanaal 0 (gewoon licht) en 1 (kaatslampen); gordijnen en de rest alleen 0
    for k in [y for y in actors if isinstance(y, unreal.StaticMeshActor) and y.static_mesh_component.static_mesh
              and y.static_mesh_component.static_mesh.get_name() == "SM_Serai_Kamer"]:
        k.static_mesh_component.set_editor_property("lighting_channels",
                                                    unreal.LightingChannels(channel0=True, channel1=waarden["kaats_cd"] > 0, channel2=False))
        changed.append(k)
    if waarden["leem_verz"] >= 0:
        mi = unreal.load_asset("/Game/Exoworld/Era1500/Materials/MI_K_Leem")
        if mi:
            unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mi, "Verzadiging", waarden["leem_verz"])
            if waarden["leem_tint"]:
                unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*waarden["leem_tint"], 1.0))
            unreal.MaterialEditingLibrary.update_material_instance(mi)
            unreal.EditorAssetLibrary.save_loaded_asset(mi, False)
            log(f"MI_K_Leem verzadiging {waarden['leem_verz']}")
        else:
            log("LET OP: MI_K_Leem niet gevonden")
    log(f"kaatslampen: {len(oud)} oud weg, {n_kaats} nieuw")
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([x.get_package() for x in changed] + old_pk, False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"gezet {waarden} op {len(changed)} actors, opgeslagen {ok}")


try:
    main(sys.argv[1:])
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
