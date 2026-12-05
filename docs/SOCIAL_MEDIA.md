# Dagelijkse blog over Exoworld (TikTok)

**Wens gebruiker (2026-12-01):** iedere dag een leuke video over wat er in het spel is gebeurd, met een stem. Claude mag een
account maken, beeld verzamelen en de blog beheren "als het lukt". **Het mag niet ten koste gaan van het spel.**
De uitwerking hieronder is een voorstel ❓.

## 1. Wie doet wat?
| Taak | Wie |
|---|---|
| Onderwerp kiezen, beelden, tekst, stem, ondertitels en video | Claude |
| Bijschrift, hashtags, reacties en ideeën klaarzetten | Claude (voorstellen; alleen met reacties die de gebruiker doorgeeft) |
| Account aanmaken, code invullen, inloggen | **Gebruiker** (wachtwoord en codes nooit delen) |
| Video bekijken, AI-label aanzetten en plaatsen | **Gebruiker** |

**Waarom niet volledig automatisch?**
- TikTok vraagt **juiste gegevens over jezelf**, zoals je geboortedatum. Je toestemming om TikTok te gebruiken is persoonlijk
  en mag je niet aan iemand anders geven. Deel je wachtwoord niet [1]. Claude vult dus niets over de gebruiker in en
  omzeilt geen controles.
- Een app zonder keuring kan via de API alleen **privé** plaatsen. "A utility tool to help upload contents to the
  account(s) you or your team manages" staat bij wat **niet** mag [2]. We bouwen dus geen eigen uploader en vragen geen keuring aan.
- Er zijn ook conceptuploads in de API [3]; de voorwaarden daarvoor zijn niet gelezen. Niet gebruiken zonder nieuw onderzoek.
- Vooruit plannen op de website: de uitlegpagina was niet leesbaar ❓. De gebruiker kan zien of het in de eigen app kan.
- De bedrijfsvoorwaarden gelden als je het platform voor een bedrijf of beroep gebruikt [1]. Die zijn nog niet gelezen:
  nakijken voordat we er reclame, verkoop of inkomsten aan koppelen.

## 2. Het spel gaat voor
- Hooguit **één video per dag** en ongeveer **10 minuten** werk van Claude. Geen nieuws of geen tijd? Dan **geen video**.
- Alleen beelden van tests die toch al nodig zijn, of een paar seconden extra aan het eind van zo'n test. Geen aparte bouwtaken.
- Nooit terwijl er een meting loopt (fps of VRAM). Bij weinig gebruikslimiet vervalt de video als eerste.
- **Gratis.** Betaalde stemmen, reclame of abonnementen alleen na een akkoord.

## 3. Wat laten we zien?
- **Opbouw (15-35 s):** meteen iets grappigs of vreemds → wat ging er mis of wat is nieuw → laat het zien → korte vraag.
  Afwisselen: fout van de dag, voor en na, geheim van 1535, een personage stelt zich voor, jij kiest.
- **Eerlijk:** alleen wat echt gebeurd is. Testkaart, proefkleding en dingen die nog niet af zijn noemen we ook zo. Geen
  releasedatum, beloften, nepreacties, gekochte volgers of overdreven clickbait. We doen niet alsof de stem een mens is.
- **Privé:** geen naam, e-mail, woonplaats, foto's, mappen, schermen met persoonlijke gegevens of privégesprekken van de gebruiker.
  **Hamani mag in beeld** (gebruiker 2026-12-02). **Plaatsnamen fictief**, lijkend op het origineel (gebruiker); in de blog
  nooit Hadem of Zwaldor noemen.
- **Geen spoilers:** niets over Ruben, Laleh, de finale of andere geheimen uit het script, en niets van V2 dat nog niet
  goedgekeurd is.
- **Respect:** geen grappen over geloof, volk, accent of beperking. Geen beelden, muziek of geluiden van anderen zonder
  duidelijk recht. Voorlopig geen muziek. Vóór de eerste video ook de licenties van gebruikte modellen en texturen nakijken.

## 4. Stem
| Stem | Wat weten we? |
|---|---|
| **Frank (Windows, nl-NL)** | Staat al op de pc, gratis, werkt zonder internet. Klinkt als een computerstem. Of de stem in **openbare** video's mag, is niet nagekeken ⚠️: **alleen voor proefvideo's** |
| **Chatterbox Multilingual V3** | Beste kandidaat ❓: MIT-licentie, Nederlands, lokaal. Elk bestand krijgt een onhoorbaar bedoeld watermerk [4]. Niet geïnstalleerd; kwaliteit, grootte en snelheid op deze pc zijn niet getest. Alleen de standaardstem, nooit iemands stem namaken |
| **Eigen stem van de gebruiker** | Meest persoonlijk, maar ook herkenbaar. Alleen als de gebruiker dat zelf wil; niet klonen |
| **Piper** | Heeft Nederlandse stemmen, maar de licentie verschilt per stem ⚠️ (alleen zoekresultaten) |

**AI-label altijd aanzetten.** Volgens zoekresultaten geldt TikToks regel voor realistisch AI-beeld, -geluid en -video. De
uitlegpagina zelf was niet leesbaar ⚠️. Ook zonder plicht zijn we er open over. Zet in de accountbeschrijving bijvoorbeeld:
*"We bouwen Exoworld, een spel in 1535 en 2026. Gemaakt met hulp van AI, met een AI-stem."*

## 5. Video maken
1. Maak `Saved/Social/<datum>/` (niet in git) met een paar beelden en `verhaal.json` (uitleg bovenin `Tools/Social/make_clip.py`).
2. `C:/Users/<naam>/.ew-tools/social-venv/Scripts/python.exe Tools/Social/make_clip.py <verhaal.json> <uit.mp4>`
   (venv met Pillow, numpy en imageio-ffmpeg; 184 MB; buiten OneDrive).
3. **Controle:** bekijk minstens een beeld per scène. Klopt elke zin? Geen Hamani, privégegevens, spoilers of onleesbare tekst? Luister ook
   naar het geluid. Claude kan niet echt luisteren, dus dat doet **de gebruiker** vóór het plaatsen.
4. Zet naast de video een `bijschrift.txt` met tekst, hooguit vijf hashtags en "AI-label aanzetten".

## 6. Stand
- **Proefvideo (2026-12-01):** "Vast achter de kerkdeur", 27 s, 1080 x 1920, stem Frank. Maken duurde 21 s. Lengte, beeldformaat en een
  beeld per scène zijn nagekeken; niemand heeft het geluid beluisterd. **Nog niet plaatsen** (stemlicentie). Later ook bewegende
  spelbeelden gebruiken.
- **Keuzes gebruiker (2026-12-02):** inhoud = de roadmap (wat is er vandaag gebouwd, wat komt hierna); Nederlands; Hamani mag in beeld;
  fictieve plaatsnamen; zoek een realistischere **lokale** AI-stem. Accountnaam: **exoworld.devlog**.
- **Chatterbox (2026-12-01):** geïnstalleerd in `C:/Users/<naam>/.ew-tools/tts-venv` (2,1 GB, torch 2.6 cu124; chatterbox-tts 0.1.7 zette eerst de
  cpu-versie). Laden 18 s, daarna ~5 s per zin op de GPU. Twee van drie zinnen gaven "forcing EOS" (einde mogelijk afgekapt).
  Proefzinnen naast Frank in `Saved/Social/stemtest/`. **Keuze gebruiker (V5, 2026-12-02): Chatterbox**; proefzin 3 klonk het
  best, maar "nog net niet helemaal menselijk". Volgende stap: instellingen proberen (expressie, tempo, kortere zinnen) en
  de afgekapte zinseinden oplossen. Niet tegelijk met Unreal gebruiken (VRAM). Daarna de eerste openbare video.

- **Video 2026-12-02 "Van grijze blokken tot dorp"** (36 s, stem Chatterbox): **bewegend beeld** uit het spel (voorkeur gebruiker).
  Opnemen: `ew.Cam` (begin) + `ew.CamTo <x y z pitch yaw seconden>` (camera glijdt) + `ew.Record <seconden> <map>` (elk spelbeeld als png,
  vaste tijdstap 1/30 s, alleen het spelbeeld, geen bureaublad). Daarna ffmpeg naar mp4; `make_clip.py` kent nu `"video"` per scène.
  Png's buiten OneDrive en meteen weg (~2,3 GB voor 45 s); losse clips de volgende dag weg, eindvideo bewaren. ffmpeg gdigrab gaf
  zwart beeld (DX12) en het hele scherm opnemen kan privévensters tonen: niet gebruiken. Chatterbox: per zin tot 12 pogingen, kies
  0,33-0,50 s per woord; de melding "forcing EOS" komt bijna altijd en zegt weinig. **Gebruiker luistert vóór plaatsen.**
- **Video 2026-12-03 "Paarden en ezels in het karavaanland"** (24 s, Chatterbox, 6 bewegende clips: paarden in het kamp,
  grazende schimmel, ezel bij de waterhut, Golnar aan het weefgetouw, ezel bij de poort, kampvuur 's nachts).
  `Saved/Social/2026-12-03/exoworld_2026-12-03.mp4` + `bijschrift.txt`. Opgenomen in 1080x1350 (staand). ffmpeg staat in
  `social-venv/Lib/site-packages/imageio_ffmpeg/binaries/` (niet op PATH). Zin 3 is wat snel (0,30 s/woord), zin 6 had
  "forcing EOS": **eerst luisteren**. Ruwe stembestanden van 2026-12-02 weg (eindvideo bewaard).

- **Video 2026-12-04 "De bewoners krijgen echte kleding"** (14 s, Chatterbox, 3 bewegende clips: Kamran en Hovsep op
  een rij, camera naar Ahmeds tulband, bewoners draaien om en lopen naar de camera; opgenomen met `ew.Opstellen`).
  `Saved/Social/2026-12-04/exoworld_2026-12-04.mp4` + `bijschrift.txt`. Zin 3 had "forcing EOS": **eerst luisteren**.
  Png's meteen weg; losse clips 2026-12-05 weg.
- **Video 2026-12-05 "Echt haar voor paarden en ezels"** (9 s, Chatterbox, 2 bewegende clips: camera glijdt langs de paarden
  in het kamp, camera draait om de ezel bij de poort). `Saved/Social/2026-12-05/exoworld_2026-12-05.mp4` + `bijschrift.txt`.
  Zin 2 is snel (0,28 s/woord): **eerst luisteren**. Png's meteen weg; losse clips van 12-04 weg (eindvideo bewaard).

## Bronnen
1. TikTok-voorwaarden EER/VK/Zwitserland (juli 2026): https://www.tiktok.com/legal/page/eea/terms-of-service/en
2. Content Sharing Guidelines (30 november 2026): https://developers.tiktok.com/doc/content-sharing-guidelines
3. Content Posting API, beginnen (26 november 2026): https://developers.tiktok.com/doc/content-posting-api-get-started
4. Chatterbox, modelpagina: https://huggingface.co/ResembleAI/chatterbox

Bron 1-4 zijn op 2026-12-01 gelezen door een hulpagent, niet nagekeken door de hoofdsessie. Niet leesbaar: de TikTok-uitleg over
AI-labels, video's plannen en een account maken. Regels kunnen veranderen: kijk ze na vóór de eerste video.
