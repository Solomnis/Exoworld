# Karavaanland, gebied 1: plan op één pagina (roadmap 2.1)

**Status:** versie 2 van 2026-12-02, na het antwoord van de gebruiker op V8: *"ik wil dat het omhoog loopt: hoe hoger, hoe
rijker de mensen, en beneden de rovers en een wat ruiger landschap met meer duinen."* Alles is **ontwerp** ❓, tenzij er
een bron bij staat. Plattegrond: `plan_gebied1.png` (`Tools/Scripts/draw_karavaan_plan.py`; maten in dat script).
Grondslag: `docs/design/KRACHTEN_EN_REGIO.md` §3, `docs/research/karavaanland/HUIZEN_RANGEN_KLEDING.md` (H) en
`WERK_ECONOMIE_VERMAAK.md` (W). De personen: `docs/design/personages/KARAVAANLAND_BEWONERS.md` (akkoord V9).

![plattegrond](plan_gebied1.png)

## In één zin
De karavaanroute komt uit het zuidwesten door ruw land met duinen, waar de rovers zitten, en klimt door een kloof naar
De Drie Lantaarns. Daarboven liggen akkers en een dorp, nog hoger de waterplaats, en bovenaan de rijke huizen met tuinen
en de weg naar Shekaf. **Hoe hoger je komt, hoe rijker de mensen.**

## Maten en hoogte
- **500 x 500 m**, eigen World Partition-kaart (niet in Hadem). Het land loopt omhoog van zuidwest (0 m) naar noordoost
  (~+110 m), in **drie terrassen**. Elke trede is ook een stap in rijkdom.
- **Beneden (0-20 m):** duinen, droge geulen, losse rotsen, weinig groen. Ruig en gevaarlijk. Hier is het roverskamp.
- **De kloof (18-40 m):** de route snijdt door de eerste terrasrand; smal, met het rotsgraf in de wand.
- **Midden (40-70 m):** karavanserai, akkers met qanatwater, het dorp: arm onderaan bij de serai, wat beter hogerop.
- **Boven (70-110 m):** de bron en waterplaats, daarboven de rijke huizen met muren, tuinen en schaduw.
- **Lopen:** van de zuidwestrand tot de kloof ~2 minuten, tot de serai ~1 minuut, en van de serai naar boven ~3 minuten (trappen).
- **Uitzicht:** vanaf de rijke huizen zie je het hele gebied, de duinen en, nog hoger in het noordoosten, Shekaf (blok 9).

## De plekken (van laag naar hoog)
| # | Plek | Wat je er doet | Bouwkeuze (bron) |
|---|---|---|---|
| 1 | **Roverskamp** tussen duinen en rotsen | Ilyas, Parvin, Mansur, Murad, Levon (blok 2.10). Uitkijken over de route; via een geul snel bij de kloof | Tenten en lage stenen hokken, in een droge geul uit de wind. Geen vaste "rovershoofdstad" |
| 2 | **Kloof met rotsgraf** | De gevaarlijke doorgang: hinderlaag, sluipen, klimmen; het graf ~6 m hoog in de wand | Kalkrots en puin; eenvoudige uitgehakte gevel met richel, eigen ontwerp ❓ (bron nog zoeken) |
| 3 | **De Drie Lantaarns** (40 x 40 m, hof 20 x 20 m) | Rusten, handelen, mensen ontmoeten: Mahrokh, Hovsep, Kamran, Golnar, reizigers als Salim en Ahmed | Klein, één ingang, lage stal, opslag, kamers op platforms, waterbak, oude herstelplekken (H 2.5) |
| 4 | **Dorp** | Arme huizen onderaan bij de serai (pachters, zoals Jalal), hogerop betere huizen met een eigen hof | Dorpstype: onder dieren en opslag, boven wonen, platte daken met rol; het dak van het ene huis is soms de hof van het volgende (H 2.2, 2.3) |
| 5 | **Waterplaats**: bron, waterhut, reservoir | Yadgar verdeelt het water; goten en qanat naar akkers, dorp en serai | Halfverdiept reservoir met lichte baksteenkap, overloop en trap; geen windtorens (H 2.1, 2.5) |
| 6 | **Rijke huizen met tuinen** | Bovenaan: wie het water het eerst krijgt, is het rijkst | Rijk type: bocht in de ingang, ontvangsthof en familiehof, goed steenwerk, houten galerij, een klein stuk tegelmozaïek; tuin met water en bomen (H 2.3) |

**Waarom dit klopt met het spel:** water komt van boven, dus wie hoger woont, heeft het eerst. Rijkdom en water liggen
bij elkaar; de rovers leven beneden, waar niets groeit. Zo zie je de rangen (H 1.3) in het landschap.

## Routes
- **Karavaanroute** (bruin): uit het zuidwesten door de duinen, door de kloof, langs de zuidkant van de serai (kort pad naar de poort), oostelijk om het dorp en met bochten omhoog naar Shekaf (looptest 2026-12-02).
- **Roverspad** (rood): een geul van het kamp naar de kloof; van boven slecht te zien.
- **Watergoten en qanat** (blauw): van de bron omlaag naar dorp, akkers en serai.
- **Trap** (groen): stenen trappen tussen de terrassen naar de rijke huizen.

## Licht, weer en sfeer
Beneden: zand, stof en gele rots, hete middagen. Hoger: grijs-crème kalksteen, leem, grijsbruin hout en meer groen bij
het water. Kleine stukjes diepblauw en turquoise alleen bij de rijke huizen. **Geen gele filter over alles**; 's nachts koud.
De duinen zijn een fantasy-keuze van de gebruiker (V8); de Zagros zelf is vaak rotsig en groen (H 2.2).

## Wat er (nog) niet in komt
Geen windtorens in de skyline, geen koffie, tabak of waterpijp, geen grote gekleurde ramen, geen Isfahan-tegels
(H 2.1). Geen personages, namen of plekken uit games of films (KRACHTEN_EN_REGIO §3).

## Bronnencheck
- De bouwkeuzes komen uit H §2.1-2.5. Daar staat per punt wat bewezen is en wat ontwerp is.
- **Nog te doen:** een bron voor rotsgraven in de Zagros; hoe een kleine karavanserai rond 1535 er echt uitzag; of
  duinen zo dicht bij bewoonde terrassen geloofwaardig zijn (anders: zandige geulen en puinhellingen met losse duintjes).
- **Sfeerbeelden:** komen uit het blokmodel (2.2), niet van anderen.

## Volgende stap
**2.2 blokmodel** op een eigen kaart: hoogtes en terrassen, duinen, kloof, blokken voor de gebouwen en routes; zelf
erdoorheen lopen en meten (fps, VRAM).
