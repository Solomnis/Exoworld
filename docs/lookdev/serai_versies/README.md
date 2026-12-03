# Karavanserai De Drie Lantaarns in tien versies (werkwijze gebruiker; V17 zonder antwoord -> advies A)

Elke versie: vier beelden (spel, 1280x800) samengevoegd tot `vNN.jpg` (2x2).

| Beeld | Camera (`ew.Cam x y z pitch yaw fov`), tijd |
|---|---|
| linksboven: aankomst bij de poort | `3100 5300 4620 -3 -98 70`, 9.00 |
| rechtsboven: hof van boven | `2500 1700 5500 -32 -90 80`, 9.00 |
| linksonder: hof op ooghoogte | `2200 1700 4570 2 -90 75`, 9.00 |
| rechtsonder: poort 's avonds | `3100 5300 4620 -3 -98 70`, 21.30 |

| Versie | Wat veranderde | Grootste zwakte daarna |
|---|---|---|
| v01 | uitgangspunt (bouwset, bewoners, slaapmatten, voerbakken, weefgetouw, lantaarns) | muren egaal en kaal (geen slijtage/vuil/kleurverschil); hof leeg; 's avonds heel donker |
| v02 | verwering aan voor MI_K_Leem/Kalksteen/Baksteen/Hout (vertexkleuren uit weather_props: stof/vuil onderaan, ontkleuring; geen mos/vochtrand) | muren iets grauwer en minder nieuw (subtiel); hof nog leeg |
| v03 | 19 spullen (`--inrichting`): bagage, kisten, kleden, kruiken in de kamers, manden/aardewerk, brandhout, waterkuip, touw, voerzakken | van ver nauwelijks zichtbaar (te klein, in de kamers te donker); hof oogt nog leeg -> grotere dingen nodig |
| v04 | twee schaduwbomen bij de waterbak (EWScatterCell, wind, stam-botsing), 4 grote baalstapels langs de noordgalerij, handkar | duidelijk levendiger: schaduw over de hof, boom zichtbaar door de poort; 's avonds nog bijna zwart |
| v05 | avond: poortlantaarns 28 cd/14 m met schaduw (was 8/9), lamp in de poortdoorgang, vuurkorf bij de waterbak (45 cd, schaduw), olielampjes in 6 bewonerskamers (`v05_nacht.jpg`: poort en hof 's avonds) | 's avonds sfeervol; overdag: de kamers zijn zwarte gaten, gevels en galerijen nog kaal (geen gordijnen, deuren, details) |
| v06 | doeken in 11 kamerbogen (SM_K_Gordijn_Rood/Licht, plooien, aan een stok, half opzij getrokken; deels gespiegeld) | kamers geen zwarte gaten meer, kleur in de galerijen; aankomst buiten de poort nog kaal (lege grond, vlakke muur) |
| v07 | buiten de poort (`--buiten`): zonnescherm van een handelaar (SM_K_Luifel, doek op 4 palen, scheerlijnen) met kleed, zakken, manden, kruiken; drinkbak en waterkuip bij de ezel; bagage | aankomst levendig; de poort zelf is een kale vlakke gevel (karavanserais hebben een versierde poortnis met baksteenbanden) |
| v08 | versierde poortnis (`poort_versiering` in karavanserai.py): dubbel baksteenkader, geblokte band boven de boog, ruitjes in de zwikken, stenen drempel (`v08_poort.jpg`: doorkijk naar de hof) | poort heeft karakter; ruitjes nog wat los; muren en torens van buiten nog vlak en hetzelfde over de hele lengte |
| v09 | ronde hoektorens (naar boven smaller, baksteenband, 8 kantelen) i.p.v. vierkante blokken; ondiepe blinde boognis in elk muurdeel aan de buitenkant | silhouet en ritme langs de muur; 's avonds is de poortgevel buiten de lantaarns nog erg donker, en de hele gevel heeft één kleur |
| v10 | vier fakkels langs de buitenmuur aan de poortkant (SM_Prop_Fakkel, 22 cd); fotoscript wacht langer op het laden van de kaart | hele poortgevel 's avonds zichtbaar en warm. **Serai klaar** (`v01_v10.jpg`). Rest voor later: ruitjes bij de poort losjes, gevel één kleur, gordijnen van dichtbij plat |
