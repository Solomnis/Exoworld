# De zeven bewoners in tien versies (gestart 2026-12-03, onderwerp 4)

Na Mahrokh: Yadgar, Hovsep, Kamran, Golnar, Salim, Ahmed, Jalal krijgen eigen kleding met dezelfde werkwijze
(`Tools/Blender/kleding/`, `Tools/Unreal/mahrokh_kleding.py` als voorbeeld). V17 had nog geen antwoord; dit is mijn
advies (E), zie VRAGEN.

**Conceptbeelden** (SDXL, eigen opdrachten, seeds 1535/1536; `docs/design/karavaanland/concept/bewoners_sdxl.jpg`,
kolommen: Yadgar, Hovsep, Kamran, Golnar, Salim, Ahmed, Jalal; boven 1535, onder 1536). Gekozen richting:
| Bewoner | Keuze | Kleding |
|---|---|---|
| Yadgar (62, mirab) | boven | witte tulband, lange donkerblauwe jas met sjerp, witte broek, grijze baard, meetstok |
| Hovsep (55, stal, Armeens) | geen (pet/hoed te modern) | eigen ontwerp: ronde vilten muts, bruine wollen jas met leren riem, laarzen |
| Kamran (16, staljongen) | onder | ongeverfde linnen tuniek, touwgordel, wijde broek, blootsvoets |
| Golnar (34, weefster) | onder | indigo jurk, oker lijfje, hoofddoek met band |
| Salim (36, karavaanman) | boven | witte tulband, lichte gestreepte mantel, reisdoek, riem met mes |
| Ahmed (44, zijdehandelaar) | onder | witte tulband, groene kaftan met bont aan de mouwen, gele laarzen |
| Jalal (51, pachter) | boven | eenvoudige tulband, vale blauwe tuniek tot de knie, touwgordel, schop |

**Plan ❓:** werkwijze van Mahrokh algemeen maken (`kleding.py` met maten/kleuren per bewoner, mannenskelet van Taro) →
per ronde één of twee bewoners aankleden → slotronde met groepsfoto in de hof.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v01 | conceptbeelden; startfoto: de bewoners zijn nog Taro/Ada in moderne kleding (hoodie, spijkerbroek, sneakers) | alles: geen eigen kleding |
| v02 | gereedschap per persoon (`-- --wie <naam>` in Blender, `--wie` in Unreal; PERSONEN met kleuren en onderdelen; Mahrokh komt er precies hetzelfde uit); **Golnar** aangekleed: indigo jurk, oker lijfje zonder mouwen, oker sjerp met knoop, lichte hoofddoek (BP_Golnar, uiterlijk "Golnar") | Golnar af op hoofdlijn; jurk in de zon nog te lichtblauw; de zes mannen zijn nog modern (Taro) |

**Les (v02):** een kopie van BP_Ada brengt vaste materialen (blouse, broek) mee op Torso en Legs; die gaan vóór de
materialen van de nieuwe mesh. Het script maakt `override_materials` nu leeg (Golnar was magenta, grijs en paars).
| v03 | **mannen** op Taro's lichaam: zelfde skelet, vormen per hoogte omgerekend naar Ada-maat (`naar_vrouw`/`terug` langs de botten), kleding gebouwd en teruggerekend; capuchon, koordjes en onderband van zijn hoodie weg; **tulband** op maat van het hoofd. **Yadgar**: donkerblauwe jas, witte sjerp met knoop, witte tulband (BP_Yadgar, bron Taro) | werkt in het spel; maar zie de speeltest van 2026-12-03: de kleding lijkt "met klei gevormd, niet als textiel" |

**Speeltest 2026-12-03 (gebruiker):** kleding als dikke klei. Volgende versies gaan over op **stofsimulatie in Blender**
(patroonstukken om het lichaam laten vallen), zie `docs/FEEDBACK_2026-12-03.md` (F). Eerst de snelle fouten (A).

**Ronde 2 (2026-12-03, ew-kleding): patroonkleding voor Golnar en Yadgar (`-- --patroon`, nog niet in het spel).**
| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v04 (Blender) | **Golnar**: genaaide tuniek (indigo) + rok + nieuwe genaaide hoofddoek (kap + cape, zie Mahrokh v14); **oker lijfje** nu als laag óp de gevallen tuniek (kopie van voor- en achterpand vanaf 0,93 m, midden voor open, 7 mm naar buiten; de oude schil van de blouse lag binnen de tuniek). **Yadgar**: genaaide tuniek op Taro's lichaam (in vrouwenmaat gebouwd, botten ook omgerekend, teruggerekend bij de export), lange mouwen, rok eronder (lange jas), witte sjerp, tulband zoals hij was (`kleding2_golnar_*.png`, `kleding2_yadgar_*.png` in de scratchpad) | Yadgar: naad mouw-voorpand 0,69 cm (na samenvoegen dicht); lijfje volgt de plooien van de tuniek (geen eigen stof); importeren en looptest in het spel |

**Lessen (ronde 2):** de hoodie van Taro heeft boorden met romp-gewichten: in het botslichaam gaven die vliezen van de
taille naar de polsen en de tuniek bleef haken (rek 400 %); rompunten nu alleen binnen |x| < 0,27 m (alleen mannen).
Langere panden bij Taro raakten de handen; de jas = tuniek tot de heup + gesimuleerde rok onder de sjerp (zoals Mahrokh).
| v04 (spel) | Mahrokh, Golnar en Yadgar met de genaaide kleding in Unreal (`v04.jpg`: Golnar met nieuwe hoofddoek, lijfje en jurk; Yadgar van achter) | werkt; nog: hoekige vouwen op Yadgars rug, puntje op de kruinnaad van de hoofddoek, de vijf andere mannen (Hovsep, Kamran, Salim, Ahmed, Jalal) nog modern |
