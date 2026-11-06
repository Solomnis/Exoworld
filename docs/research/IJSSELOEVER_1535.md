# IJsseloever bij de oude kanaalmonding, 1535 (ew-designer, 2026-11-06)

Vraag (ROADMAP): sprong van ~90 m in de Hattemse oever op x ~201450: west y ~499580, oost y ~499490. ❓ = aanname.
Bronnummers zoals in `REFERENTIEBOEK_1500.md`.

## Conclusie
**Geen van beide waarden klopt op x 201450. De sprong komt door ons script, niet door de rivier.** De IJssel draait hier van
noordwest naar noord, dus de Hattemse oever loopt schuin (~0,6 m naar het noorden per meter naar het westen). Ongestoorde
AHN-punten aan beide kanten liggen op één rechte lijn: west (201360, 499579), oost (201540, 499468). Op x 201450 hoort de
oever dus op **y ~499525**. De sprong ontstaat doordat:
1. `CANAL` begint op (201420, 499560) met een halve breedte van 32 m. De rechthoekige knip (x 201388–201452, tot y 499592)
   pakt ook ~30 m rivier mee, en die wordt via de inpainting land: een landtong met een rechte oostwand op x 201452.
2. Oostelijk van de knip blijven moderne kanaalwerken over: een smalle strook kanaalwater op x 201452–201457 (tot y 499430),
   een **leidam** (land op x 201457–201480, tot y ~499500) en een inham erachter (x 201480–201510, y 499440–499520).

Historisch: het Apeldoorns Kanaal (toen "Griftkanaal") is van 1825–1829 [35]. Vóór 1829 kwam hier geen watergang in de IJssel
uit: de Grift/Voorgang mondde ~350 m oostelijker uit, bij ~(201775, 499335) [27]. In 1535 was de oever hier dus een gewone,
doorgaande rivieroever zonder monding, dam of inham. Topotijdreis (TMK ~1850, Bonne ~1900) toont de rivier op dezelfde plek
[30], maar de tegels liggen tot ~100 m verschoven en de kanaalmonding bestaat dan al: ze kunnen een verschil van 90 m niet
beslechten. De Van Deventer-kaart van Hattem (ca. 1558–1573) tekent de rivier schematisch (en zelf niet gezien [28]); het
kadaster-minuutplan van 1832 is van na het kanaal. **De oeverlijn hieronder komt dus uit AHN4 (ongestoorde stukken),
geïnterpoleerd over het kanaal heen**, met de historische regel "geen monding vóór 1829".

## Oeverlijn 1535, Hattemse (zuid-/west)oever, RD (x, y)
| x | y | zekerheid | herkomst |
|---|---|---|---|
| 201300 | 499632 | ✅/❓ | AHN; de inham ten westen (201200–201330) is 19e-eeuws/modern, oever hier gewoon doorgetrokken |
| 201340 | 499586 | ✅ | AHN, ongestoord |
| 201360 | 499579 | ✅ | AHN, ongestoord |
| 201400 | 499554 | ❓ | interpolatie (AHN 499574 is kanaaldijk/kribvoet) |
| 201420 | 499542 | ❓ | interpolatie over de kanaalmonding |
| 201450 | 499525 | ❓ | interpolatie; hier zat de sprong |
| 201480 | 499505 | ❓ | interpolatie over leidam/inham |
| 201520 | 499480 | ✅ | AHN, ongestoord |
| 201540 | 499468 | ✅ | AHN |
| 201600 | 499424 | ✅ | AHN |
| 201700 | 499366 | ✅ | AHN |
| 201800 | 499323 | ✅ | AHN (net voorbij de Voorgang-monding op 201775) |

"✅" = de huidige oever op die plek; dat de 1535-oever er op de meter lag is altijd ❓. Hattem ligt in de **buitenbocht**
(rivier draait rechtsom), zonder kribben en normalisatie (19e eeuw [33]) was de oever waarschijnlijk wat steiler en grilliger,
misschien 10–30 m landinwaarts ❓. Geen bron daarvoor; ik stel voor de AHN-lijn te houden.

## Voorstel voor `Tools/Terrain/build_hattem_heightmap.py` (niet uitgevoerd)
Bij de constanten (na `KEEP_WATER`):
```python
# IJsseloever 1535 over de kanaalmonding (docs/research/IJSSELOEVER_1535.md): rechte lijn tussen ongestoorde AHN-oever.
# In IJSSEL_FIX_BOX wordt alles ten noordoosten van de lijn rivier en alles ten zuidwesten land (kanaal, leidam, inham weg).
IJSSEL_BANK_FIX = [(201340, 499586), (201360, 499579), (201400, 499554), (201420, 499542), (201450, 499525),
                   (201480, 499505), (201520, 499480), (201540, 499468), (201560, 499456)]
IJSSEL_FIX_BOX = (201340, 499420, 201560, 499620)    # xmin, ymin, xmax, ymax; bovenrand blijft onder de overkant
```
In `main()`, vóór de lus over `KEEP_WATER`:
```python
    bx0, by0, bx1, by1 = IJSSEL_FIX_BOX
    img = Image.new("L", (W, H), 0)
    ImageDraw.Draw(img).polygon([rd_to_px(x, y) for x, y in IJSSEL_BANK_FIX + [(bx1, by1), (bx0, by1)]], fill=1)
    fix_river = np.asarray(img, bool)
    fix_box = np.zeros((H, W), bool)
    c0, r0 = rd_to_px(bx0, by1); c1, r1 = rd_to_px(bx1, by0); fix_box[r0:r1, c0:c1] = True
    fix_land = fix_box & ~fix_river
```
In de lus, direct na de `binary_closing` van de rivier (vóór `distance_transform_edt`, zodat de diepte meeloopt):
```python
            if name == "IJssel":
                comp = (comp & ~fix_land) | fix_river
```
Waarom zo: `fix_land`-pixels die nu water of knip zijn zitten al in `hole` (nodata | remove) en worden opgevuld vanuit de oever;
`fix_river`-pixels krijgen dezelfde bodem (opgevuld − diepte) als de rest van de IJssel. `CANAL` zelf hoeft niet te veranderen.
Controle na draaien: watermasker rond x 201340–201560 heeft één schuine oever zonder trede; `preview.png`; in Unreal een opname
vanaf de oever bij (201450, 499500). Daarna `build_hattem_water.py` en het landmasker opnieuw (oevercontour verandert).
