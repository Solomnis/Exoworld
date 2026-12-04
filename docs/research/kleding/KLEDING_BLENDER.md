# Kleding als echt textiel uit Blender (zonder Marvelous Designer)

Onderzoek 2026-12-03 (ew-techart, voor Mahrokh en volgende bewoners). Doel: lange mantels/kaftans, tunieken met
mouwen, sjerpen, hoofddoeken, tulbanden en wijde broeken (Perzië/Zagros 1535) die eruitzien als **stof**, niet als
klei. Alles moet uit een Python-script komen (Blender 5.2 headless), daarna op het MetaHuman-skelet en naar Unreal.
Achtergrond: `docs/lookdev/mahrokh_versies/README.md` (v11 rok gelukt, v12 kap bijna, twee proeven bovenstuk mislukt)
en `Tools/Blender/kleding/mahrokh_kleding.py`.

## 0. Getest in Blender 5.2.3 (CPU, 3-5 s per proef)
Scriptje in de scratchpad: twee **platte** panelen 12 cm voor/achter een cilinder (straal 15 cm), 62 losse
naadranden links en rechts, `use_sewing_springs`, zwaartekracht met keyframes uit (beeld 1-20) en aan (vanaf 25).
- **Alle API-namen bestaan in 5.2:** `use_sewing_springs`, `sewing_force_max`, `shrink_min`, `shrink_max`,
  `vertex_group_shrink`, `use_pressure`, `uniform_pressure_force`, `use_internal_springs`,
  `internal_spring_max_length`, `internal_tension_stiffness`, `time_scale`, `quality`, `bending_model`, `pin_stiffness`,
  `use_dynamic_mesh`, `effector_weights.gravity`; botsing: `collision_settings.distance_min`, `collision_quality`,
  `use_self_collision`, `self_distance_min`, `self_friction`, `impulse_clamp`, `vertex_group_self_collisions`;
  op het botslichaam: `collision.thickness_outer`, `thickness_inner`, `cloth_friction`, `damping`, `use_culling`, `use_normal`.
- **Zwaartekracht met keyframes werkt:** `s.effector_weights.keyframe_insert("gravity", frame=...)` gaf 0,00 en
  daarna 1,00 tijdens de `frame_set`-lus. (Instellingen *binnen* de lus veranderen maakt de cache ongeldig: altijd keyframes.)
- **Belangrijkste les:** panelen van 2 x 40 cm (samen 80 cm) om een buis met omtrek ~100 cm: de naden gingen
  **nooit dicht** (gat bleef 7-9 cm, de stof werd uitgerekt). Met 2 x 60 cm (120 cm): naden dicht binnen **10 beelden**
  (gat 0,0 cm), zonder zwaartekracht. Een pand moet dus altijd **ruimer** zijn dan het lichaam (+ botsafstand).

## 1. Waarom de proeven mislukten (diagnose)
1. **Te smal.** De T-tuniek had een romp van 2 x 38 cm = 76 cm omtrek en mouwen van 2 x 17 cm = 34 cm. Een vrouwenromp
   is 85-95 cm, plus 2 x (1,2 + 0,6) cm botsafstand; om de armbuis (straal ~4,5 cm + 1,8 cm) is ~40 cm nodig. De naden
   konden niet sluiten -> stof uitgerekt -> kreukels, zoom kroop omhoog (dezelfde fout als in de test hierboven).
2. **Bovenkant vastgepind.** `laat_vallen` pint standaard de bovenste 6 cm (schouders). Wat vastzit kan niet naar de
   naad toe; de rest trekt scheef. Een genaaid kledingstuk hangt aan de schouders, niet aan pinnen.
3. **Start te dicht bij het lichaam en al gebogen.** 2,5 cm is binnen `thickness_outer` + `distance_min` (1,8 cm):
   in beeld 1 wordt de stof al weggeduwd. Panelen moeten plat (of licht gebogen) en vrij starten.
4. **Naaien en vallen tegelijk.** Zwaartekracht vanaf beeld 1 trekt de panelen al omlaag terwijl de naden nog 15-30 cm
   open zijn.
5. **Net te fijn voor de stijfheid.** Op 1,2 cm wordt dezelfde `bending_stiffness` slapper (meer veren, meer punten);
   en `mass` is in Blender **per punt**: een fijner net maakt de stof zwaarder. Simuleer op 2-2,5 cm, verfijn daarna.
6. **De blouse (proef 1)** heeft driehoekjes, ongelijke randen en naden van de modelleur: geen goed stofnet. Stof wil
   een regelmatig, rechthoekig net met gelijke randen per naad.

## 2. Zo doen professionals het in Blender (werkwijze)
- **Patroonstukken als platte netten** (zoals een kleermaker): voorpand, achterpand, twee mouwen, oksel-gusset
  (vierkantje 8-10 cm, typisch voor de Perzische/Midden-Oosterse tuniek en kaftan), eventueel zijpanden (godets) voor
  wijdte onderaan. Historisch klopt dat ook: 16e-eeuwse tunieken waren rechthoeken en driehoeken, geen gebogen mouwkop.
- **Plaatsing:** elk stuk plat (of als stuk cilinder) 8-15 cm van het lichaam in **A-houding**; mouwen als rechthoek
  die om de arm-as is "opgerold" tot een halfopen koker (straal arm + 6 cm), zodat de naad maar kort hoeft te reizen.
- **Naden = losse randen** (edges zonder vlak) tussen bijpassende randpunten. Beide randen evenveel punten,
  paarsgewijs langs de lengte. Blender ziet ze als `sewing springs` en trekt ze naar lengte 0.
- **Volgorde:** (a) naaien zonder zwaartekracht (20-30 beelden), (b) zwaartekracht aan en laten vallen (60-100
  beelden), (c) vastzetten (modifier toepassen), (d) naden samenvoegen, (e) dikte en verfijnen.
- **Botslichaam:** één gesloten, gladde, lage-poly vorm van lichaam + armen (2-5k punten, 3 mm opgeblazen), geen
  losse onderdelen of open randen. Benen als één gladde buis (dat werkte al bij de rok).
- **Truc "groeien":** start met een botslichaam op 85-90 % (schaal-keyframe) en laat het in 15 beelden naar 100 %
  groeien; dan zit de stof nooit in het begin al in het lichaam.
- **Sjerp/taille:** `vertex_group_shrink` + `shrink_min` (bv. 0,15) op een groep in de taille trekt de stof in, zoals een
  koord. Zo krijg je de bloesvorm boven de sjerp vanzelf.
- `use_pressure` is alleen voor gesloten vormen (kussen, opgevulde gewatteerde jas); voor open kleding niet nodig.
  `use_internal_springs` alleen voor dikke gevoerde stof; anders uit laten.

## 3. Startwaarden (Blender cloth)
Blender-presets (ingebouwd, ter vergelijking): Katoen massa 0,3 / spanning 15 / buigen 0,5; Zijde 0,15 / 5 / 0,05;
Denim 1 / 40 / 10; Leer 0,4 / 80 / 150. Onze werkende rok: 0,3 / 60-60-30 / buigen 0,4 (op 120 x 70 net).

| Stof (net 2-2,5 cm) | mass | tension = compression | shear | bending | air_damping | dikte (solidify) |
|---|---|---|---|---|---|---|
| Wol, mantel/kaftan | 0,35-0,5 | 50-60 | 25-30 | 1,0-3,0 | 1,0-1,5 | 3-4 mm |
| Linnen, tuniek/broek | 0,25 | 35-40 | 15-20 | 0,5-1,0 | 1,0 | 1,5-2 mm |
| Katoen, hoofddoek/sjerp | 0,2 | 20-30 | 10-15 | 0,2-0,5 | 1,0 | 1-1,5 mm |
| Zijde/fijne sluier | 0,15 | 10-15 | 5 | 0,05-0,1 | 1,5 | 1 mm |

Overig: `quality` 10-12 (sim-stappen per beeld), `bending_model="ANGULAR"` (standaard),
`tension_damping`/`compression_damping`/`shear_damping` 5-10, `bending_damping` 0,5, `time_scale` 1,0 (0,5 alleen als
het in beeld 2-5 ontploft). Botsing: `distance_min` 0,005, `collision_quality` 4-5, `use_self_collision` **aan** voor
tunieken met mouwen (mouw tegen zij) met `self_distance_min` 0,004 en `self_friction` 5. Botslichaam:
`thickness_outer` 0,004-0,006 (niet 0,012: dat liet de stof zweven), `cloth_friction` 5-10, `damping` 0,1.
Beelden: naaien 25, vallen 75-100, totaal ~120 (een tuniek van ~3k punten: ordegrootte 10-60 s op de CPU ❓).
Pinnen (`vertex_group_mass`): alleen voor rok (tailleband), kap (rond het gezicht) en sjerp-uiteinden, **niet** voor
een genaaide tuniek of kaftan.

## 4. Recept in bpy (kern voor `patroon.py`)
```python
import bpy, bmesh
from mathutils import Vector

def paneel(bm, naam, hoeken_fn, nu, nv, plaats_fn):
    """Regelmatig net nu x nv in (u,v) 0..1; hoeken_fn(u,v)->2D-punt op het patroon (meter);
    plaats_fn(p2d)->3D-punt. Geeft dict (i,j)->BMVert en de UV meteen (plat patroon = perfecte UV)."""
    g = {}
    for j in range(nv + 1):
        for i in range(nu + 1):
            p = hoeken_fn(i / nu, j / nv)
            if p is not None:
                g[i, j] = bm.verts.new(plaats_fn(p))
    uv = bm.loops.layers.uv.verify()
    for (i, j), v in list(g.items()):
        q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        if all(k in g for k in q):
            f = bm.faces.new([g[k] for k in q])
            for loop, k in zip(f.loops, q):
                loop[uv].uv = hoeken_fn(k[0] / nu, k[1] / nv)   # UV = patroonmaat (later schalen naar 0..1 per atlas)
    return g

def naai(bm, rand_a, rand_b):
    """Twee randen (lijsten BMVerts, zelfde richting langs de naad, zelfde aantal) paarsgewijs verbinden."""
    assert len(rand_a) == len(rand_b), (len(rand_a), len(rand_b))
    for a, b in zip(rand_a, rand_b):
        bm.edges.new((a, b))        # losse rand = sewing spring

def simuleer(o, lichaam, naai_beelden=25, val_beelden=95, stof="linnen"):
    c = lichaam.modifiers.new("Botsing", "COLLISION")
    lichaam.collision.thickness_outer = 0.005
    lichaam.collision.cloth_friction = 8.0
    m = o.modifiers.new("Stof", "CLOTH"); s = m.settings; cs = m.collision_settings
    s.quality = 10; s.mass = 0.25
    s.tension_stiffness = s.compression_stiffness = 40.0; s.shear_stiffness = 20.0
    s.bending_stiffness = 0.8; s.air_damping = 1.0
    s.use_sewing_springs = True; s.sewing_force_max = 0.0   # 0 = geen limiet (test: dicht in 10 beelden)
    cs.distance_min = 0.005; cs.collision_quality = 4
    cs.use_self_collision = True; cs.self_distance_min = 0.004
    ew = s.effector_weights
    ew.gravity = 0.0; ew.keyframe_insert("gravity", frame=1); ew.keyframe_insert("gravity", frame=naai_beelden)
    ew.gravity = 1.0; ew.keyframe_insert("gravity", frame=naai_beelden + 10)
    eind = naai_beelden + val_beelden
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, eind
    m.point_cache.frame_start, m.point_cache.frame_end = 1, eind
    for f in range(1, eind + 1):
        sc.frame_set(f)          # meet hier elke 10 beelden: grootste naadgat (losse randen) en laagste z
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="Stof")   # bij beeld 'eind' (niet eerst frame_set(1)!)

def naden_dicht(o, afstand=0.003):
    bm = bmesh.new(); bm.from_mesh(o.data)
    los = [e for e in bm.edges if not e.link_faces]
    punten = list({v for e in los for v in e.verts})
    bmesh.ops.delete(bm, geom=los, context="EDGES_FACES")  # alleen de losse randen
    bmesh.ops.remove_doubles(bm, verts=punten, dist=afstand)
    bm.normal_update(); bm.to_mesh(o.data); bm.free()
```
Let op bij `naden_dicht`: controleer na `remove_doubles` het grootste naadgat; is een naad > 3 mm open gebleven, dan
de punten paarsgewijs met `bmesh.ops.pointmerge` samenvoegen (we weten welke paren bij elkaar horen).
Kijk ook of `modifier_apply` het laatste beeld pakt: in `laat_vallen` staat het goed (apply vóór `frame_set(1)`).

**Afwerking daarna (volgorde):** Corrective Smooth (1-2 herhalingen, alleen tegen sim-ruis) -> Solidify (dikte uit
tabel, `offset=1` naar buiten, `use_rim=True`, `use_even_offset=True`) -> eventueel Subdivision 1 niveau
(Catmull-Clark) -> toepassen. Zoom: de onderste 2-3 cm van elk pand bij het maken al als extra rij laten
omvouwen ("omgeslagen zoom") of een aparte dunne ring van 1,5 cm met 2x dikte; dat geeft het echte randje.

**Tuniek/kaftan, maten om mee te starten** (A-houding, Mahrokh): voor- en achterpand elk 56-60 cm breed (omtrek
lichaam + 25-30 cm ruimte; kaftans zijn wijd), van schouder tot enkel (mantel) of knie (tuniek); halsgat 16 x 10 cm
(voor dieper); mouw als rechthoek 42-46 cm omtrek x armlengte, oksel-gusset 9 x 9 cm; zijpanden (driehoek, 20 cm
onderaan, 0 bij de oksel) voor wijdte. Net 2,0 cm. Start: panden 12 cm voor/achter het lichaam, mouwen om de arm-as
op straal arm + 6 cm. Naden: schouders (voor-achter), zijkanten (voor-zijpand-achter), mouw-onderkant, mouw aan pand,
gusset aan mouw en zijkant. Halsgat, zoom en mouwopening open.

## 5. Detail: van "glad" naar "afgewerkt"
- **Plooien in de vorm** komen uit de sim (dat werkt al bij de rok). Voor de game-mesh: simuleer op 2 cm, eventueel
  één keer op 1 cm verfijnen en kort na-simuleren (10-20 beelden, zelfde instellingen, mass per punt / 4).
- **Kreukel-normal map bakken:** hoog = sim-mesh + Subdivision 2 + Solidify; laag = sim-mesh (2 cm) of gedecimeerd
  (`DECIMATE`, ratio 0,3-0,5). Bakken in Cycles op de CPU (`bpy.ops.object.bake(type="NORMAL",
  use_selected_to_active=True, cage_extrusion=0.01)`), 1024² per kledingstuk, 2048² voor een hoofdpersoon. Kort CPU-werk.
- **Weefsel:** procedureel/tegelend in Unreal (`M_EW_Weefsel` bestaat al); omdat patroonstukken een **platte, rechte
  UV** krijgen, loopt de draad van de stof eindelijk recht (draadrichting = UV-v). Ook borduurbanden en
  stiklijnen worden gewoon strepen in UV langs de pandrand: geen losse buizen meer nodig (scheelt de "dikke
  mouwranden" van v10).
- **Stiklijnen/naden:** een smalle strook (5-8 mm) in UV langs elke naad met een tegelende stiknormal + iets
  donkerder (AO). Naadpunten na het samenvoegen in een vertexgroep zetten -> vertexkleur -> masker in het materiaal.
- **Budget (indicatie ❓):** bewoner dichtbij (LOD0) hele kleding 15-25k driehoeken; LOD1 ~50 %, LOD2 ~25 %, LOD3
  ~10 %. Achtergrondbewoner 5-8k. Een mantel van 60 x 120 punten (net 2 cm) met solidify is ~25k driehoeken: dikte
  op LOD1+ weglaten (alleen rand), Unreal maakt LOD's automatisch (Skeletal Mesh LOD Settings / reduction).

## 6. Skinnen op het MetaHuman-skelet
- **Data Transfer** van het lichaam: modifier `DATA_TRANSFER`, `use_vert_data=True`,
  `data_types_verts={'VGROUP_WEIGHTS'}`, `vert_mapping='POLYINTERP_NEAREST'`, `layers_vgroup_select_src='ALL'`,
  `layers_vgroup_select_dst='NAME'`; eerst `bpy.ops.object.datalayout_transfer(modifier=...)` (maakt de groepen),
  dan toepassen. Daarna `vertex_group_limit_total(limit=4)` en `vertex_group_normalize_all()`.
- **Lange rok/kaftan:** niet direct van de benen nemen (de stof scheurt tussen de benen). Neem de gewichten van een
  **hulpbuis** om beide benen (zelfde als het botslichaam) die eerst gewichten krijgt en dan per hoogte gemengd wordt:
  bovenaan pelvis/spine, onderaan 30-50 % thigh_l/r + calf_l/r (Mahrokh v09: max 78 % onderaan werkte), vooraan/achteraan
  links-rechts gemengd. Daarna `vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=10)`.
- **Mouwen:** gewone Data Transfer werkt (arm vult de mouw). Wijde mouwen: oksel-gusset en onderkant mouw
  smoothen (`repeat=5`) zodat ze niet in de romp knikken.
- **Hoofddoek/tulband:** 100 % head (en neck onderaan, gemengd). Slippen/sjerp-uiteinden: pelvis + Chaos Cloth.

## 7. Chaos Cloth in Unreal (beweging tijdens het spel)
- **Oude weg (Skeletal Mesh Clothing Data):** in de mesh-editor een sectie omzetten naar clothing data en "Max
  Distance" schilderen (Cloth Paint Tool). Werkt, maar **handwerk in de UI**, niet scriptbaar.
- **Nieuwe weg (Chaos Cloth Asset + Dataflow, Panel Cloth Editor, sinds 5.3):** kleding als eigen asset met een
  Dataflow-graaf, in de blueprint via een `ChaosClothComponent` die het lichaam volgt. Python: `unreal.ChaosClothAsset`
  bestaat; de graaf zit in `DataflowInstance` (oude velden zijn deprecated). Volgens Epic komt in **5.8** de node
  `VertexColorToAttribute`: max distance/vastzetten kan dan als **vertexkleur uit Blender** komen (bv. rood = vrij),
  dus zonder schilderen. Plan: één sjabloon-graaf met de hand (eenmalig), daarna per bewoner alleen de mesh met
  vertexkleuren importeren en het sjabloon koppelen (Interchange-factory kent een Dataflow-sjabloonpad). ❓ testen.
- **ML Cloth / ML Deformer:** traint op sim-data voor hoofdpersonen; veel werk en training, niet voor bewoners.
- **Kosten (indicatie ❓):** een sim-mesh van 500-1500 punten kost ~0,1-0,3 ms CPU per personage. Alleen op
  rok-zoom, slippen, sluier-uiteinden; sim-mesh grover dan de render-mesh; uit op afstand (LOD) en voor achtergrond.
- Wat al goed werkt (rok volgt botten met gemengde gewichten) blijft de basis; Chaos Cloth is de laatste stap.

## 8. Gratis hulpmiddelen (headless, geen account)
| Wat | Licentie | Bruikbaar? |
|---|---|---|
| Blender cloth, Data Transfer, bake (ingebouwd) | GPL | Ja, de kern van dit plan |
| Geometry Nodes (bv. stiklijnen, zoomringen langs randen) | GPL | Ja, voor afwerking |
| GarmentCode / `pygarment` (Korosteleva, PyPI) | MIT | Deels: maakt parametrische naaipatronen (panelen + naden als JSON/SVG) in Python; de sim zit in NVIDIA Warp of Maya/Qualoth, niet Blender. Panelvormen kunnen we lezen en in onze Blender-sim naaien. Moderne snitten; Perzische rechthoek-snit maken we zelf sneller. |
| NVIDIA Warp | Apache-2.0 | Alleen met CUDA-GPU; niet nodig |
| Garment Studio (Superhive) | GPL, maar betaald | Nee (betaald) |
| Marvelous Designer, Simply Cloth | betaald | Nee |

## 9. Advies: plan voor onze pijplijn
1. **`Tools/Blender/kleding/patroon.py`** (herbruikbaar): `paneel`, `naai`, `botslichaam` (gesloten lichaam + armen,
   3 mm opgeblazen, met groei-keyframe), `simuleer` (naaien zonder zwaartekracht -> vallen), `naden_dicht`,
   `afwerken` (smooth, solidify, zoom), `gewichten` (Data Transfer + rok-menging), meet-functies (naadgat, laagste
   zoom, punten binnen het lichaam) die in de log komen. Eerst testen op een cilinder (zoals de test hierboven).
2. **Eerste kledingstuk: simpele rechte tuniek** (voor, achter, 2 mouwen, 2 gussets) op Mahrokh, net 2 cm, linnen-
   waarden, geen pinnen. Succes = alle naden < 3 mm, zoom zakt niet > 2 cm in de laatste 20 beelden, geen punt binnen
   het lichaam, foto voor/zij/achter.
3. Daarna de **kaftan/mantel** (zelfde stukken, langer, wol, zijpanden, open voorkant met voorband in UV) en
   de sjerp met `vertex_group_shrink` in de taille; rok (v11) en kap (v12) bestaan al.
4. **Afwerking:** UV-strepen voor borduur/stiksels, kreukel-normal map bakken, LOD's in Unreal.
5. **Pas dan Chaos Cloth** voor zoom en slippen via de Dataflow-sjabloon met vertexkleuren (5.8).

Bronnen: Blender-handleiding Cloth (Shape/Sewing, Collisions); GarmentCode
[pypi.org/project/pygarment](https://pypi.org/project/pygarment) en [arxiv 2306.03642](https://arxiv.org/html/2306.03642v2);
Epic [Panel Cloth Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview),
[Clothing Tool](https://dev.epicgames.com/documentation/en-us/unreal-engine/clothing-tool-in-unreal-engine),
[Python ChaosClothAsset](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/ChaosClothAsset),
[forum: vertexkleuren in Dataflow (5.8)](https://forums.unrealengine.com/t/can-unreal-engine-dataflow-assets-use-vertex-colors-for-cloth-constraints-instead-of-manual-painting/2380975).
Eigen test: Blender 5.2.3, naaitest op cilinder (zie §0). ❓ = schatting, nog niet zelf gemeten.

## 10. Gebouwd en getest: `Tools/Blender/kleding/patroon.py` (2026-12-03)
Module met `Kledingstuk.paneel` (regelmatig net uit een 2D-veelhoek, netlijnen door alle naadeinden), `naai` (randen
paarsgewijs, ongelijke aantallen naar relatieve positie), `bouw` (UV = patroonmaat in m, vormsleutel "Patroon" =
platte rustvorm), `ellips_boog`/`As`/`mouw_plaats` (plaatsing), `botslichaam` (capsules + ringbuis -> voxel-remesh ->
glad -> 3 mm naar binnen), `simuleer` (zwaartekracht 0 -> 1, meet naadgat/zoom/rek/punten binnen), `naden_dicht`
(unie-vind, samenvoegen, naadzone strijken, vertexgroep "Naad"), `t_tuniek`, `gewichten`, `mahrokh_borduur`, `render`.
Proeven: `-- --test a` (pop van buizen) en `-- --test b` (Mahrokh); bouw: `mahrokh_kleding.py -- --wie mahrokh --stof --patroon`.
**Uitkomst Mahrokh (wol, net 2,2 cm, 2320 punten, 120 beelden, ~30 s):** grootste naadgat 0,40 cm, 0 punten binnen het
botslichaam, rek max 22 % (oksel), zoom 0,80 -> 0,854 m en stil in de laatste 20 beelden.
**Lessen (nieuw):**
- **Rustvorm als vormsleutel** (`settings.rest_shape_key`): de stukken mogen gebogen om het lichaam starten (ellips
  op booglengte, mouw als halfopen koker); de veren houden de maat van het platte patroon.
- **Netlijnen door de naadeinden** (oksel, halsgat): anders paren de punten scheef en rekt de stof bij de oksel 2-4x.
- **Mouw-as zonder knik** (Bezier door de elleboog, meegedragen assenstelsel): een knik gaf 2x rek in de mouw.
- **Oksel-gusset (9 cm) is nodig:** zonder bleef het knooppunt van vier naden in de oksel klem zitten (gat 1,3-2 cm).
- **Lengte = van de schoudernaad:** een deel van het pand gaat over de schouder; de zoom komt ~5-8 cm hoger dan plat.
- **Taille-koord:** `vertex_group_shrink` (22 %) op een band van het pand: bloest erboven, schootje eronder; de sjerp
  wordt dan om alleen de panden gemeten (met de mouwen erbij werd hij een brede schijf).
- Normalen na het samenvoegen gelijk richten (`recalc_face_normals`): het achterpand lag gespiegeld (donkere trapjes).


## 11. Hoofddoek als patroon en mannen (2026-12-03, ronde 2)
`patroon.hoofddoek_patroon(gezicht, tuniek, lijf=...)`: kap (rechthoek; bovenrand en achterrand met zichzelf gespiegeld
genaaid, `_spiegel_paren`), ovaal gat met `gat_snap` (randpunten precies op het ovaal) en vastgespeld (`simuleer(...,
vast="Vast")`), cape als cirkelsegment op een **poolnet** (`Kledingstuk.paneel_pool`), genaaid met `naai_lijst` (naad
langs een boog). Botslichaam: `samen_botslichaam` (voxel-vereniging van hoofd, lijf en de tuniek met solidify 3 cm naar
binnen; nooit een open schil). Mannen: `mahrokh_bovenstuk(..., zmap=naar_vrouw, romp=..., oksel_x=0.24,
mouw_straal=0.12)`, vorm = schoongemaakte hoodie. Lessen: zie `docs/lookdev/mahrokh_versies/README.md` (ronde 2) en
`docs/lookdev/bewoners_versies/README.md` (ronde 2).


## 12. Strijken, kruin en de vijf mannen (2026-12-04, ronde 3)
- **Trapjes op de rug (spel):** sim-ruis van één vakje (net 2,2 cm) + wol met buigstijfheid 1,5 gaf plooitjes die het
  net niet kan dragen; in het spel hoekige trapjes. Oplossing: `patroon.strijk` (Taubin: stap 0,5, terug -0,53, 8x, randen
  vast) na `naden_dicht`, voor alle patroonstukken; mannenjas (wol) `bending` 4 (bredere plooien, rek 38 -> 27 %).
  `bmesh.ops.smooth_laplacian_vert` met volumebehoud **ontplofte** op de samengevoegde naden (punten met veel buren).
- **Puntje op de kruinnaad (hoofddoek):** het voorste eind van een rechte bovenrand die met zichzelf gespiegeld wordt
  genaaid is een vouw van 180 graden (een vin). Bovenrand voor 5 cm laten inzakken (`kruin_dip`, als een coupenaad):
  het eind wordt een kegeltje en de kruin is rond. 3,5 cm gaf bij Golnar een geknepen vouw voor in de cape (de sim is
  gevoelig voor kleine verschillen); 5 cm niet.
- **Taro heeft geen benen:** het lichaam is bijgesneden onder de spijkerbroek en in het spel gaat de broek weg (Legs =
  hoofddeksel). Kortere jassen (knie, halve kuit) krijgen dus een wijde broek: kopie van de spijkerbroek (gewichten
  kloppen), gesplitste naden eerst samenvoegen (`remove_doubles` 1 mm; anders kieren én werden hele pijpstukken als
  "eilandje" weggegooid), gladgestreken, naar buiten bollend onder de knie, smal bij de enkel.
- **Strepen zonder textuur:** het patroonnet is regelmatig en de UV is patroonmaat, dus een kolom vlakken = een baan;
  eigen slot Streep. Rok: elke 5e van de 120 kolommen (wordt vanzelf breder naar de zoom).
- **Bontrand:** de mouwband van het patroon (vlakattribuut borduur) 1,1 cm opbollen + slot Bont.


## 13. Vilten muts en schoenen (2026-12-04, ronde 4)
- **`vilten_muts`** (muts `soort="vilt"`): profiel (dz boven de rand, extra straal buiten het hoofd) dat om
  `patroon.hoofdveld` draait: rol onderaan (begint binnen, omlaag, buiten weer op), kruin = hoofdvorm met koepel naar
  de eigen top + `bol` dat het grootst is net boven de rol, top scheef, lage golven. Breedst bóven de rand = muts;
  breedst onderaan = helm.
- **`schoenen`** (eigen maat, na `terug`): `LEEST` (ringen hiel -> teen, superellips met platte onderkant) +
  schacht (`_veld`: per hoogte en richting de verste punt van stomp en broek, glad maar nooit binnen, + marge) als twee
  gesloten buizen -> voxel-remesh 4,5 mm (vereniging) -> enkelzone glad -> Taubin -> decimate (~3500/2500 punten per
  schoen) -> zool plat -> spiegelen -> `bisect_plane` bovenrand (+ rand strijken op het vlak) en zoolrand (rechte
  grens Leer/Zool) -> solidify 2,5 mm (rand vlak gezet via `rim_vertex_group`). Gewichten: foot/ball + spijkerbroek
  (KD-boom), eigen `gewichten_strijken` (`vertex_group_smooth` werkt alleen in weight paint), max 4, genormaliseerd.
- Broek in de schoen: `broek(..., in_schoen=z)` legt de broek onder z op 3 mm van de spijkerbroek (4 cm overgang).
- Loophouding: `-- --loop <voorvoegsel>` draait botten om de wereld-x-as (`Matrix.Translation(h) @ Rotation @
  Translation(-h) @ b.matrix`, ouders eerst) en zet daarna `matrix_basis` terug.
