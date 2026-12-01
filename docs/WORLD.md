# De wereld: Zwaldor & Hadem, 1535 ↔ 2026

> Historische feiten zijn startpunten voor onderzoek: vóór het bouwen eerst verifiëren en de
> bronnen vastleggen in `docs/research/`. De fantasy-laag mag de geschiedenis buigen, maar het
> fundament moet kloppen.


> **Fictieve plaatsnamen (gebruiker, 2026-12-02):** in het spel en de blog heten de plaatsen Hadem (Hattem), Zwaldor (Zwolle),
> Devendrecht (Deventer), Meesdorp (Kampen), Zandkuil (Zandkamp) en Sint-Klearstkerk (Sint-Andreaskerk). Het onderzoek, de roadmap en
> bestandsnamen (zoals `L_Hattem_1535` en questfeiten als `Hattem.Schuur`) houden de echte namen: die beschrijven echte bronnen
> of zijn code. Rivieren en streken: Ielse (IJssel), Velaarde (Veluwe), Geldrik (Gelre), Over-Ielse (Overijssel). Münster blijft (echte geschiedenis).

## Geografie: het speelgebied
De **Ielse** is de ruggengraat. Ten oosten ligt **Zwaldor** (Hanzestad, ommuurd, grachten), ten
westen/zuidwesten **Hadem** (klein vestingstadje) aan de rand van de **Velaarde**: bossen, heide en
zandgrond, die hoger liggen dan de natte Ielsevlakte. Daartussen liggen uiterwaarden, dijken, een
veerpont, akkers en boerderijen.

Deze afwisseling (rivier ↔ uiterwaard ↔ grote stad ↔ klein stadje ↔ bos/heide) geeft op een
compact gebied veel variatie. Dat is ideaal voor een verticale slice.

## 1535: historische ankerpunten (te verifiëren)
> Stand van het onderzoek: zie `docs/research/REFERENTIEBOEK_1500.md`. Bevestigd: Over-Ielse Habsburgs sinds
> oktober 1528, Karel van Geldrik regeert tot 1538, wederdopers bij Bergklooster (Zwaldor) in maart 1534, kasteel
> Sint-Lucia ("Dikke Tinne", 1404) in Hadem. **Niet bevestigd:** dopers in Hadem, de Peperbus in aanbouw in
> 1535 (bronnen: toren 1454–1463), Hadem Geldriks na 1528. De Dijkpoort had in 1535 nog geen hoektorentjes (1908).
- **Grens- en machtsconflict.** Zwaldor en het Oversticht zijn sinds kort Habsburgs (Karel V).
  Hadem hoort bij het **Hertogdom Geldrik** van Karel van Egmond, de vijand van Habsburg. De Ielse
  is in 1535 dus een **grensrivier tussen twee machten**.
- **Wederdopers.** 1534–1535 is het jaar van het Münsterse Koninkrijk. In de Ielsestreek
  (waaronder Hadem en omgeving) zijn dopers actief en wordt er streng vervolgd. Het is een
  apocalyptische tijd waarin mensen het einde der tijden verwachten. Dat past perfect bij een
  scheur in het universum.
- **Zwaldor:** de stadsmuur met de **Sassenpoort**, de **Grote of Sint-Michaëlskerk**, de
  **Onze Lieve Vrouwetoren (Peperbus)**, die rond deze tijd nog in aanbouw/afbouw is (steigers en
  bouwplaats als speelomgeving), de Hanzehandel op de Ielse en de Broeders des Gemenen Levens.
- **Hadem:** stadsmuur met de **Dijkpoort**, de **Sint-Klearstkerk**, en een kasteel/versterking
  (onderzoeken).

## 2026: dezelfde plek
Station Zwaldor en de Hanzelijn, de Ielsebruggen (A28 en spoor), de binnenstad met dezelfde
Sassenpoort en Peperbus (restauraties!), nieuwbouwwijken, Hadem als toeristisch vestingstadje,
fietspaden, windturbines en de Velaarde als natuurgebied.

**Kern van het contrast:** gebouwen die in beide tijdperken bestaan (Sassenpoort, kerken, Dijkpoort)
zijn de *ankers* waar de speler zich aan oriënteert. De scheuren openen bij voorkeur op die plekken.

## Fantasy-laag
- **Oorzaak van de breuk (besloten 2026-11-30):** een experiment in 2026. Een splinter van de machine kwam ruim vóór
  1535 in het verleden terecht en zit in het breukastrolabium. Hamani reist van Hadem naar het **karavaanland**
  (stad Shekaf), ook in 1535 <-> 2026. Verhaal, namen en regio: `docs/design/KRACHTEN_EN_REGIO.md`.
- **Magie en de breuk (voorstel):** sinds de breuk ontstond neemt de magie sterk toe, omdat de breuk
  energie "lekt". Magie en de scheur zijn zo hetzelfde probleem. Hoe meer Hamani de breuk herstelt,
  hoe zwakker de magie wordt: een moreel dilemma voor het einde.
- **Magie werkt in beide tijdperken (besloten).** Hamani neemt zijn magie mee naar 2026. Het
  verschil zit in hoe de wereld reageert. Dat is een kernmechaniek (zie hieronder).

### Hoe de wereld reageert op magie (besloten: per tijdperk anders)
| | 1535 | 2026 |
|---|---|---|
| Eerste reactie | Angst, bidden, vluchten, een kruis slaan | Verbazing, telefoon pakken en filmen, ongeloof ("is dit een stunt?") |
| Gezag | Pastoor en schout melden het; de inquisitie gaat zoeken; kans op de brandstapel | Politie, later "mannen in pakken"/onderzoekers; afzettingen rond de plek |
| Sociale gevolgen | Je wordt heks/ketter genoemd, of juist als heilige of profeet aanbeden (wederdopers!) | Viral gaan, fans, complotdenkers, media, wetenschappers die je opzoeken |
| Herinnering | Roddel verspreidt zich te voet, langzaam, en wordt overdreven | Gaat in minuten rond, maar wordt ook snel als "fake" afgedaan |
| Gameplay | Reputatie per stad/dorp; vermommen en onderduiken | Een "online bekendheid"-meter; camera's en drones zien meer |

Dit wordt een eigen systeem: het **Getuigensysteem** (`UEWWitnessSubsystem`). NPC's die magie zien,
krijgen een herinnering met plaats, tijd en ernst. Hun reactie volgt uit tijdperk, beroep, geloof
en persoonlijkheid, en het nieuws verspreidt zich met de snelheid van dat tijdperk.
- **Fantasy-architectuur:** bestaande historische gebouwen met bovennatuurlijke elementen.
  Torens die door de breuk scheef zijn gegroeid, zwevende puinstukken, kristallisatie, en
  "versteende momenten" (stukjes van 2026 die midden in 1535 zijn vastgezet, zoals een
  lantaarnpaal in een akker).
- **Wezens:** ontstaan uit de breuk; ze zijn een mengsel van beide tijden.

## De hoofdpersoon: Hamani, de Reiziger
- **Man, 23 jaar**, geboren in de omgeving van Zwaldor (exacte plek, familie en beroep van zijn
  ouders nog uit te werken).
- **Een reiziger:** hij is al jong vertrokken en trekt langs steden en dorpen. Hij kent de streek,
  maar hoort nergens echt bij. In 2026 komt hij terug op plekken die hij kent, maar herkent hij ze
  bijna niet meer.
- **Naam:** Hamani (gekozen door de gebruiker, 2026-12-01; eerst heette hij Jeremy). Herkomst van de naam en hoe die past
  bij zijn familie en 1535: open ❓. De naam bepaalt niets over zijn karakter.
- **Uiterlijk (voor MetaHuman, uit te werken):** iemand die veel buiten leeft, met een verweerde
  huid, kleding die versleten is van het reizen, een mantel, een reistas en een wandelstaf.
