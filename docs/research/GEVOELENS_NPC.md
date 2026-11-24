# Gevoelens en behoeftes van NPC's: onderzoek en voorstel

*Onderzoek door ew-designer, 2026-11-24. Hoort bij het ROADMAP-punt "gevoelens-/behoeftesysteem voor NPC's"
(stap 1: onderzoek + ontwerp). Bronnen staan onderaan met een nummer [n]. **(aanname)** = geen bron, maar een
ontwerpkeuze of een schatting. Alle getallen zijn startwaarden om te tunen, geen waarheid.*

## 0. Het vaste uitgangspunt (ontwerp van de gebruiker)

- Twee assen: **mood** (stemming) van *grumpy* (0) tot *chuffed* (1), en **energy** van *flat* (0) tot *buzzing* (1).
- **Needs:** fullness, energy, wonder, joy, calm.
- **Factoren** (elk met een niveau): hunger, rest, calm, company, something new, the urge to make.
- **Dopamine-regel:** steeds dezelfde korte, makkelijke route → **7x minder** dopamine; een **originele** manier → **2x meer**.
- Freud moet erin verwerkt worden.

Twee namen komen dubbel voor: *energy* (as én need) en *calm* (need én factor). Advies: houd de namen in het spel, maar
gebruik in de code verschillende namen: `AxisEnergy` / `NeedEnergy` en `NeedCalm` / `FactorCalm` **(aanname)**.

---

## 1. Freud: wat bruikbaar is voor een NPC

Freud (1856-1939) gaf ons een rijke *taal* voor drijfveren en innerlijk conflict. Als wetenschap is veel ervan
verouderd (zie 1.10), maar als **ontwerpkader voor geloofwaardig gedrag** werkt het goed: het denkt al in
"druk die oploopt", "iets wat ik wil tegenover iets wat mag" en "omwegen".

### 1.1 Drift (Trieb): bron, doel, object, druk
Freud beschrijft een drift met vier delen [1][2]:
- **Bron:** waar de spanning in het lichaam ontstaat (maag, vermoeidheid).
- **Doel:** altijd *bevrediging*: de spanning wegnemen.
- **Object:** waarmee dat gebeurt. Dit is het **meest veranderlijke** deel: hetzelfde doel kan via veel objecten.
- **Druk (Drang):** hoe hard de drift duwt; het kwantitatieve deel.

**Voor de NPC:** elke factor is een drift. *Druk* = 1 − niveau (een lege maag duwt hard). *Object* = de handeling
+ plek + gezelschap waarmee hij de drift bevredigt. Dat object mag wisselen; dat is precies waar de dopamine-regel
op stuurt (zelfde doel, ander object).

### 1.2 Lustprincipe tegenover realiteitsprincipe
Het **lustprincipe** zoekt de kortste weg naar genot; het **realiteitsprincipe** houdt rekening met de wereld en
stelt genot uit of neemt een omweg [3][4]. Het realiteitsprincipe vervangt het lustprincipe niet, maar *vormt het om* [4].

**Voor de NPC:** de driften stellen de kortste weg voor (nu eten, nu slapen); de wereld zegt wat kan (de bakker is
dicht, de smidse moet nu branden, de poort is na zonsondergang dicht).

### 1.3 Es, Ich, Über-Ich: drie stemmen in elke keuze
- **Es (id):** de driften, wil alles nu. → *stelt handelingen voor* op basis van druk.
- **Über-Ich (superego):** geweten, regels, idealen van ouders/kerk/stand. → *weegt* plicht, geloof, eer, schaamte.
- **Ich (ego):** bemiddelt tussen beide en de werkelijkheid. → *kiest* wat haalbaar is.

**Voor de NPC:** dit is één-op-één een utility-AI met drie lagen (zie 3.3). In 1535 is het Über-Ich zwaar: kerk,
gilde, heer, stand, vastendagen.

### 1.4 Libido/Eros en doodsdrift
**Eros** is bij de late Freud de levensdrift: verbinden, opbouwen, voortplanten. De **doodsdrift** (*Beyond the
Pleasure Principle*, 1920) is een drang naar rust/terugval en, naar buiten gericht, agressie [3]. Bruikbaar:
- Eros → **company** en **the urge to make** (verbinden en maken).
- Doodsdrift → alleen als *agressie naar buiten* bij frustratie (ruzie, schelden). Verder weglaten: te vaag voor een spel.

### 1.5 Sublimatie
Een drift die niet direct mag of kan, wordt omgezet in sociaal gewaardeerd werk of kunst [9][10]. Anna Freud zag
het als de "gezonde" afweer [9].

**Voor de NPC:** past perfect bij **the urge to make**. Een gefrustreerde of onrustige NPC (lage calm, geen company)
krijgt een bonus om te *maken*: de smid hamert harder door, de marktvrouw vlecht manden. Maken vult dan ook een
beetje calm en joy.

### 1.6 Herhalingsdwang
Mensen herhalen patronen, ook als ze geen genot geven, vooral na schrik of trauma [3][4].

**Voor de NPC:** een mooie *tegenhanger* van de dopamine-regel. Herhaling geeft weinig dopamine, maar wél
**veiligheid**. Advies: een vertrouwde routine vult **calm** (een beetje), iets nieuws vult **joy/wonder**. Een
bange NPC (na magie gezien) valt terug op zijn routine. Zo is "steeds hetzelfde doen" niet alleen fout, maar een
keuze met een prijs en een opbrengst.

### 1.7 Afweermechanismen als zichtbaar gedrag
Anna Freud (1936) zette de afweermechanismen op een rij [9][10]. Als gedrag dat je kunt *zien* of *horen*:

| Afweer | Wat het is | Gedrag van een NPC (trigger) |
|---|---|---|
| Verdringing | Iets pijnlijks wegduwen uit het bewustzijn | Na magie gezien: zegt "ik heb niets gezien", herinnering in het Getuigensysteem krijgt lagere ernst, maar calm-basis blijft dagen lager |
| Verschuiving | Gevoel afreageren op een veilig doel | Smid boos op de heer/schout → snauwt naar zijn knecht of schopt de hond (frustratie, lage mood) |
| Rationalisatie | Een nette reden achteraf | Doel mislukt → zinnetje "die eieren waren toch al oud" (zure druiven) |
| Projectie | Eigen gevoel bij een ander leggen | Wie zelf schuld/angst voelt na magie, beschuldigt een buur van hekserij (roddel in het Getuigensysteem) |
| Sublimatie | Drift omzetten in werk | Bij frustratie: extra werkbonus (zie 1.5) |

Regel **(aanname)**: een afweer start alleen als een need laag is (< 0,3) én het doel geblokkeerd is. Welke afweer
volgt uit de persoonlijkheid (een gewicht per NPC). Max één afweer per speldag per NPC, anders wordt het toneel.

### 1.8 Angst: realistisch, neurotisch, moreel
- **Realistisch:** gevaar in de wereld (soldaten, wolven, magie gezien). → daalt calm direct, energy omhoog.
- **Neurotisch:** angst voor de eigen driften; voor ons: **vage onrust** zonder duidelijke oorzaak. Past bij de Breuk
  en de eindtijd-stemming van 1535 (wederdopers). → calm-basis zakt langzaam als de NPC dichter bij een scheur woont.
- **Moreel:** angst/schuld van het Über-Ich (zonde, schaamte). → calm daalt *na* een handeling die tegen plicht/geloof ingaat.

### 1.9 Uitstel van bevrediging
Het Ich kan wachten op een betere beloning later. **Voor de NPC:** een eigenschap *geduld* (0-1). Hoog geduld =
wacht op de maaltijd van 12.00, slaat het snelle stuk brood over; laag geduld = eet nu. In de formule: hoe zwaar
een *later* (via plan/rooster) haalbare optie meetelt.

### 1.10 Wat is wetenschappelijk verouderd?
- De structuur Es/Ich/Über-Ich is niet als zodanig in het brein aantoonbaar; veel claims zijn moeilijk te toetsen
  (Popper), en wat getoetst is, viel vaak tegen [11][12]. **Verdringing** in de sterke vorm is slecht onderbouwd [12].
- Het **seksuele** zwaartepunt (libido als bron van alles) en de **doodsdrift** zijn grotendeels verlaten.
- Wat **wél** overeind blijft in moderne vorm: onbewuste processen, conflict tussen impuls en controle (vergelijk
  "self-control"), en afweer/coping als patronen.
- Conclusie: gebruik Freud als **verhaal- en gedragstaal**, en de moderne modellen (hoofdstuk 2) als **rekenmodel**.

---

## 2. Moderne aanvulling (beter meetbaar)

### 2.1 Russell: het circumplexmodel
Russell (1980) toonde dat gevoelens vrij goed passen op twee assen: **valentie** (prettig-onprettig) en **arousal**
(actief-passief) [5][6]. Dat is **precies mood × energy**. De vier kwadranten geven gratis vier "stemmingen" voor
animatie en zinnetjes:

| | flat (energy laag) | buzzing (energy hoog) |
|---|---|---|
| **chuffed** | tevreden, ontspannen, loom | blij, opgewonden, spraakzaam |
| **grumpy** | somber, moe, lusteloos | geïrriteerd, bang, gespannen |

### 2.2 Panksepp: zeven emotionele basissystemen
Panksepp vond in zoogdierhersenen zeven systemen [7][8]. Koppeling met ons ontwerp:

| Panksepp | Betekenis | In het spel |
|---|---|---|
| **SEEKING** | zoeken, nieuwsgierig zijn, enthousiasme (dopamine) | *something new* → wonder; de dopamine-regel |
| **PLAY** | spelen, plezier met anderen | company + joy (kinderen, taveerne, dobbelen) |
| **CARE** | zorgen voor anderen | company; koster/moeder helpt anderen |
| **PANIC/GRIEF** | verdriet bij scheiding, eenzaamheid | lage company → mood omlaag |
| **FEAR** | angst voor gevaar | calm (en het voorstel *veiligheid*) |
| **RAGE** | woede bij blokkade | frustratie → verschuiving/ruzie |
| **LUST** | seksueel verlangen | weglaten (niet nodig voor dit spel) |

### 2.3 Schultz: dopamine = voorspellingsfout
Dopamine-neuronen vuren niet op de beloning zelf, maar op het **verschil tussen verwacht en gekregen**
(*reward prediction error*) [13][14]. Een **volledig voorspelde** beloning geeft bijna geen dopamine meer; de piek
schuift naar het signaal vooraf. Een **onverwachte** beloning geeft een grote piek. Ook **pure nieuwheid** activeert
het dopaminegebied bij mensen [15].

**Onderbouwing van de 7x/2x-regel:** de *richting* klopt: herhaling → minder dopamine, nieuw → meer. De *getallen*
7 en 2 zijn een ontwerpkeuze, geen meting. (In de hersenen kan de daling zelfs bijna 100% zijn.) Houd ze dus als
instelbare waarden.

**Belangrijke nuance (Berridge):** dopamine is vooral **"willen"** (motivatie), niet **"genieten"** [16]. Brood
blijft lekker, ook als je het niet meer *wilt*. Dat steunt het advies hieronder: de need wordt altijd gevuld, de
dopamine stuurt alleen keuze en joy.

### 2.4 Hedonische adaptatie
Mensen wennen aan wat goed (en slecht) is en zakken terug naar hun basisniveau (*hedonic treadmill*) [17].
**Voor de NPC:** elke NPC heeft een **basis-mood** (persoonlijkheid). Joy loopt na een piek terug naar die basis.
Herhaling wordt minder fijn, maar na een pauze weer fijner (herstel).

### 2.5 Maslow
Maslow (1943): eerst lichaam (eten, slapen), dan veiligheid, dan erbij horen, dan aanzien, dan zelfontplooiing [18].
De strikte "trap" is later afgezwakt, maar het idee dat **een lege basisbehoefte alles overstemt** is bruikbaar en zat
ook in *The Sims* [20]. **Voor de NPC:** een strafterm in de mood-formule voor de laagste basis-need (3.2).

### 2.6 Self-Determination Theory (SDT)
Ryan & Deci: drie psychologische basisbehoeftes: **autonomie**, **competentie**, **verbondenheid** [19].
- Competentie → *the urge to make* (iets afmaken wat lukt).
- Verbondenheid → *company*.
- Autonomie → origineel kiezen geeft extra (de 2x); gedwongen werk (plicht) geeft minder joy dan zelfgekozen werk.

### 2.7 Berlyne: optimale nieuwheid
Te weinig prikkel = verveling, te veel = angst, **een middenmaat** = nieuwsgierigheid (omgekeerde U, Wundt-curve) [21].
**Voor de NPC:** de 2x-bonus voor origineel geldt alleen als de NPC zich veilig genoeg voelt. Een bange NPC haalt
geen plezier uit nieuwe dingen; die zoekt juist routine (sluit aan bij herhalingsdwang, 1.6).

---

## 3. Vertaling naar het spel

### 3.1 Tabel: needs, factoren, Freud en modern

Elke **factor** heeft een niveau `L` van 0 (leeg) tot 1 (verzadigd). Druk = `1 − L` (Freud: Drang).
Elke **need** volgt uit factoren. De vervalsnelheden zijn per **speluur**.

| Need | Uit factoren | Verval/herstel per speluur | Freud | Modern |
|---|---|---|---|---|
| **fullness** | hunger | wakker −0,06 (vol→leeg in ~16 u), slapend −0,03; maaltijd +0,4 tot +0,7 | drift (bron: maag) | Maslow fysiologisch |
| **energy** (need) | 0,75·rest + 0,25·hunger | rest: wakker −0,05, zwaar werk −0,08, slapen +0,12 | lust- vs realiteitsprincipe (wanneer slapen) | Maslow fysiologisch |
| **wonder** | something new | −0,02 (een saaie week zakt van 0,8 naar ~0,4); iets nieuws +0,15 tot +0,3 | object wisselt; Eros | SEEKING, Berlyne, dopamine |
| **joy** | 0,5·joy-voorraad + 0,25·company + 0,25·urge to make | joy-voorraad zakt 10%/u naar de basis; company alleen −0,03, in gesprek +0,15; make niet bezig −0,04, aan het maken +0,2 | Eros, sublimatie | PLAY/CARE, SDT, hedonische adaptatie |
| **calm** | calm (+ later veiligheid, warmte) | herstelt +0,05/u naar de basis (0,7); schrik −0,2 tot −0,5 ineens; routine +0,03 | angst (3 soorten), herhalingsdwang | FEAR, PANIC/GRIEF |

### 3.2 Hoe mood en energy uit de needs volgen

Afkortingen: F = fullness, E = need energy, W = wonder, J = joy, C = calm (alles 0-1).

```
doelMood  = 0,25·F + 0,20·E + 0,15·W + 0,20·J + 0,20·C
          − 0,5 · max(0; 0,3 − min(F; E; C))        // Maslow: lege basisbehoefte trekt hard omlaag
mood      = mood + 0,35 · (doelMood − mood)          // per speluur: stemming verandert traag
mood      = clamp(mood + persoonlijkheidsBasis·0,1; 0; 1)

doelEnergy = 0,50·E + 0,20·(1 − C) + 0,20·Dr + 0,10·licht
energy     = energy + 0,5 · (doelEnergy − energy)    // per speluur: energie reageert sneller
```

- `Dr` = recente dopamine (zakt met halfwaardetijd 2 speluur): een fijne verrassing maakt even "buzzing".
- `(1 − C)`: angst en onrust geven ook arousal (bang = grumpy + buzzing, zoals Russell).
- `licht` = daglicht 0-1. In november (zon op ~8.00, onder ~16.45) zijn de avonden lang en donker: NPC's worden
  vroeg "flat". Dat klopt met het leven in 1535.
- Labels voor zinnetjes/animatie: mood 0-0,2 grumpy, 0,2-0,4 knorrig, 0,4-0,6 gewoon, 0,6-0,8 tevreden,
  0,8-1 chuffed; energy idem van flat tot buzzing.

### 3.3 Hoe een NPC kiest: utility-AI met drie stemmen

Utility-AI (Dave Mark & Kevin Dill) geeft elke optie een score uit **response curves** en kiest dan de beste, of
gewogen-willekeurig uit de top [22][23]. *The Sims* werkt op dezelfde manier: voorwerpen "adverteren" welke need
ze vullen [20]. Onze drie lagen:

```
1. Es stelt voor:     es(a) = Σ druk_i² · winst_i(a)  +  0,5 · verwachteDopamine(a)
                      (druk_i² : een bijna lege drift telt veel zwaarder dan een halfvolle)
2. Über-Ich weegt:    ub(a) = Σ gewicht_n · regel_n(a)        // plicht, geloof, eer, schaamte (+ of −)
3. Ich kiest:         score(a) = max(0; es(a) + ub(a)) · haalbaar(a) · uitstel(a)
                      haalbaar = open? · afstand · weer · gevaar · tijd-tot-plicht (0-1)
                      kies gewogen-willekeurig uit de top 3; de huidige handeling krijgt +15% (volhouden)
```

Voorbeelden van Über-Ich-regels in 1535 **(aanname, te verifiëren in REFERENTIEBOEK_1500)**:
- **Plicht:** werkuren (smidse, kraam), gildeplicht, herendienst. Niet doen = −0,3 en later morele angst.
- **Geloof:** zondag kerk en niet werken, vrijdag/vastendagen geen vlees, getijdenklok. Overtreden = calm −0,2 (schuld).
- **Eer/schaamte:** een koster in de taveerne is ongepast (−0,4); een vrouw alleen 's avonds buiten (−0,3).
- **Stand:** niet zomaar bij hoger geplaatsten aanschuiven.

Elke NPC heeft een **Über-Ich-gewicht** (0-1): de koster 0,9, de smid 0,5, een zwerver 0,2.

### 3.4 De dopamine-regel uitgewerkt

**Geheugen per NPC.** Een kleine lijst van sleutels `(need, handeling, plek, gezelschap)` met per sleutel:
een herhalingsteller `h` en de tijd van de laatste keer. Gebruik **grove** waarden, anders is alles "origineel":
- plek = zone-tag (smidse, markt, kerk, taveerne, IJsseloever, thuis), niet de exacte positie;
- gezelschap = soort (alleen, gezin, vriend, vreemde, de speler), niet een specifieke NPC.

**Verlaging (geleidelijk, niet aan/uit).**
```
s   = 1 − e^(−h / 5)                 // h = aantal recente herhalingen van deze sleutel
m   = 1 − (6/7) · s                  // vermenigvuldiger: van 1 naar 1/7
na elke keer: h = h + 1
herstel:      h = h · 0,5^(Δuren / 72)     // halveert elke 3 speldagen
```

| h (recente herhalingen) | 0 | 1 | 2 | 3 | 5 | 10 | 15 | 20 | ∞ |
|---|---|---|---|---|---|---|---|---|---|
| m (dopamine-factor) | 1,00 | 0,85 | 0,72 | 0,61 | 0,46 | 0,26 | 0,19 | 0,16 | 0,14 (= 1/7) |

Wat dat in de praktijk geeft (evenwicht):
- 1x per dag hetzelfde (bv. zondags hetzelfde bier): h blijft rond 3,9 → m ≈ 0,54. Mild.
- 3x per dag hetzelfde brood op dezelfde plek alleen: h blijft rond 12,5 → m ≈ 0,21 (~1/5). Daar duwt de regel.
- Een week niet gedaan: h zakt tot ~0,2 → bijna weer vol fijn.

**Origineel (2x).** Een sleutel die deze NPC de laatste **7 speldagen** niet deed (laatste keer ≥ 168 u geleden
of nooit) → `m = 2`. Dat geldt **één keer**; daarna begint de sleutel gewoon in de curve. Berlyne-rem: de bonus
schaalt met calm:
```
mOrigineel = 1 + 1 · clamp((C − 0,2) / 0,4; 0; 1)     // calm ≤ 0,2: geen bonus; calm ≥ 0,6: volle 2x
```
"**Nooit iemand in het dorp**" (een dorpslijst in een subsystem): géén extra dopamine (2x blijft het maximum),
maar wel een **gebeurtenis**: andere NPC's horen het (wonder +0,05 bij hen, roddel), en de NPC krijgt
aanzien (zie voorstel 4.3). Zo voelt originaliteit sociaal, zonder dat de getallen exploderen.

**Wat dopamine wél en niet doet (belangrijk).**
```
D = basisBeloning(a) · m              // basis: maaltijd 0,3 · gesprek 0,3 · werkstuk af 0,5 · iets nieuws zien 0,3
need van de handeling  += volle vulling (ONAFHANKELIJK van m)   // brood vult de maag altijd
joy-voorraad           += 0,5 · D
Dr                     += D           // korte energy-piek
something new          += 0,3 als de handeling origineel was
verwachteDopamine(a)    = basisBeloning(a) · m_huidig          // gaat terug in de keuze (3.3: Es)
```
De honger wordt dus **wél** gevuld; dopamine beïnvloedt alleen joy, energy en de **voorkeur** bij de volgende keuze
("willen", Berridge [16]). Anders verhongeren NPC's die steeds brood eten. Een NPC met maar één optie (arm, alleen
brood) eet dus gewoon brood en wordt hooguit wat knorrig: dat is realistisch.

### 3.5 Valkuilen en hoe je ze voorkomt

| Valkuil | Oplossing |
|---|---|
| NPC's doen alleen nog **rare dingen** | Opties komen uit een vaste, geschreven lijst per beroep/persoon (zelfde need, andere handeling/plek/gezelschap), nooit willekeurige combinaties. Het Über-Ich en `haalbaar` filteren. Dopamine weegt maar 0,5 in de Es-score: een lege maag wint altijd. |
| **Flippen** tussen twee handelingen | +15% volhoudbonus, minimale duur per handeling (bv. 30 spelminuten), mood/energy veranderen traag (3.2), gewogen-willekeurig uit de top 3. |
| **Originaliteit farmen** (rondje langs 7 varianten) | 2x geldt maar één keer per sleutel per 7 dagen; daarna gewone curve. Afwisselen tussen 3 plekken om brood te eten is trouwens prima en echt. |
| **Te veel rekenwerk** | Bijwerken **1x per speluur**, niet per frame; NPC's verspreid over frames (elke tick een deel). Plus directe *gebeurtenissen* (magie gezien, schrik) die meteen calm aanpassen. 20 NPC's × ~15 opties is verwaarloosbaar. |
| Geheugen groeit | Sleutels met `h < 0,05` en ouder dan 14 dagen weggooien; ~30-60 sleutels per NPC. Opslaan in de save. |
| Alles is **onzichtbaar** | Zichtbaar maken via houding, looptempo en korte zinnen per kwadrant (2.1); debug met `ew.NPCFeel`. |
| De getallen 7 en 2 zijn te streng/zacht | In een DataAsset of config zetten, niet hard in C++. |

---

## 4. Voorstellen: extra parameters die bij 1535 passen (max 4)

De gebruiker vroeg expliciet om betere/extra factoren. Advies: **vier**, niet meer, zodat het overzichtelijk blijft.

### 4.1 Warmte (factor) → voedt calm en need energy
- **Waarom:** het spel speelt in **november**; huizen zijn tochtig, brandhout kost geld. Wie het koud heeft, zoekt
  het vuur, de smidse of de kerk (en zo ontstaan vanzelf ontmoetingen). De speler heeft al een **Kou-attribuut**
  (`UEWAttributeSet::Cold`, 0-100): gebruik dezelfde schaal (warmte = 1 − Cold/100), dan kunnen speler en NPC hetzelfde
  weer/vuur-systeem delen.
- **Verval:** buiten −0,04 tot −0,1 per uur (weer, regen), bij het vuur +0,2. Telt mee: `E = 0,65·rest + 0,2·hunger + 0,15·warmte`,
  en `C = min(calm; 0,5 + 0,5·warmte)`.

### 4.2 Veiligheid (factor) → voedt calm (en energy omhoog bij angst)
- **Waarom:** 1535 is onveilig: de IJssel is een **grensrivier** (Habsburg ↔ Gelre), wederdopers worden vervolgd,
  en in ons spel lekken de **Breuk** en **magie**. Dit is Panksepps FEAR en Freuds realistische + neurotische angst.
- **Bronnen:** het **Getuigensysteem** (magie gezien: −0,2 tot −0,5 ineens, ernst uit de herinnering), afstand tot een
  scheur (langzame neurotische onrust), soldaten/vreemden, nacht buiten de muren.
- Splits het van *calm*: calm = innerlijke rust (druk, schuld, lawaai); veiligheid = gevaar van buiten. `C = min(calm; veiligheid; …)`.

### 4.3 Aanzien/eer (factor) → voedt joy en calm
- **Waarom:** in een standensamenleving draait veel om eer: je naam in het dorp, je plek in de kerkbank, je gilde.
  Maslow's "esteem" en SDT-competentie. Het geeft ook een haak voor de speler: helpen of te schande maken.
- **Verval:** heel traag (−0,01/dag); omhoog door goed werk, originele dingen die het dorp ziet (3.4), gunsten;
  omlaag door roddel, schande, armoede. Telt mee in joy (0,15) en geeft bij een daling morele angst (calm).

### 4.4 Plicht en geloof (Über-Ich-gewicht, géén need)
- **Waarom:** plicht (werk, gilde, heer) en geloof (kerk, vasten, zonde) sturen het dagritme in 1535 sterker dan
  zin of lust. Maak het **geen** need die leegloopt, maar een **gewicht per NPC** op de regels uit 3.3.
- Vervulling geeft een beetje calm (+0,05: "goed gedaan"), verzuim geeft morele angst (calm −0,2). Zingeving
  (*waarvoor doe ik het*) zit hierin: een gelovige koster haalt rust uit de getijden, ook als het saai is.

### Niet als aparte factor (advies)
- **Gezondheid/pijn:** alleen als *modifier* voor zieke of gewonde NPC's (energy-plafond lager, mood −0,1), later.
- **Weer/licht:** geen factor, maar *invoer*: licht zit al in de energy-formule; regen/kou gaan via warmte en `haalbaar`.

Totaal dan: **5 needs**, **6 + 3 factoren** (warmte, veiligheid, aanzien) en **1 Über-Ich-blok** (plicht/geloof/eer/schaamte).

---

## 5. Drie NPC's: een dag in getallen

*Illustratief, met de formules uit 3 (afgerond). Dag: dinsdag in november 1535, Hattem. Kolommen: F fullness,
E need energy, W wonder, J joy, C calm, M mood, En energy-as. Dopamine-factor = m.*

### 5.1 De smid (Über-Ich 0,5 · geduld 0,4 · basis-mood 0 · urge to make sterk)
Hij eet al weken hetzelfde roggebrood alleen in de smidse (h ≈ 12, m ≈ 0,21).

| Tijd | Handeling | F | E | W | J | C | M | En | Toelichting |
|---|---|---|---|---|---|---|---|---|---|
| 06.00 | wakker, brood alleen in de smidse | 0,75 | 0,80 | 0,40 | 0,45 | 0,70 | 0,60 | 0,55 | m 0,21 → D 0,06: maag vol, weinig plezier |
| 09.00 | hoefijzers smeden (vaste klus) | 0,60 | 0,65 | 0,38 | 0,50 | 0,72 | 0,58 | 0,60 | urge to make +; werk is plicht (+), maar h hoog |
| 12.00 | middagmaal thuis **met gezin** | 0,90 | 0,62 | 0,37 | 0,55 | 0,74 | 0,63 | 0,55 | andere sleutel (thuis, gezin): h 3 → m 0,61 |
| 14.00 | **nieuw:** scharnier voor de kerkdeur (vraag koster) | 0,80 | 0,52 | 0,60 | 0,72 | 0,74 | 0,68 | 0,72 | origineel, calm ≥ 0,6 → m 2 → D 1,0: joy-piek, buzzing |
| 16.30 | schout eist herendienst morgen | 0,72 | 0,45 | 0,58 | 0,62 | 0,50 | 0,57 | 0,70 | plicht botst met eigen werk: calm −0,2 |
| 17.00 | snauwt naar knecht | | | | | | | | **verschuiving** (frustratie, mood daalt) |
| 17.15 | blijft hameren tot donker | 0,66 | 0,38 | 0,57 | 0,60 | 0,56 | 0,56 | 0,62 | **sublimatie**: maken vult calm een beetje |
| 20.00 | taveerne met de knecht (goedmaken) | 0,72 | 0,35 | 0,58 | 0,66 | 0,66 | 0,59 | 0,45 | company +; h 4 → m 0,55 |
| 22.00 | slapen | | | | | | | 0,20 | rest +0,12/u tot 06.00 |

### 5.2 De marktvrouw (Über-Ich 0,6 · geduld 0,6 · basis-mood +0,5 · company sterk)

| Tijd | Handeling | F | E | W | J | C | M | En | Toelichting |
|---|---|---|---|---|---|---|---|---|---|
| 06.30 | pap met de kinderen, kraam opzetten | 0,80 | 0,85 | 0,50 | 0,60 | 0,75 | 0,70 | 0,60 | gezin: lage h, m 0,7 |
| 09.00 | verkopen, praten | 0,70 | 0,75 | 0,55 | 0,72 | 0,75 | 0,73 | 0,70 | company +0,15/u: chuffed + buzzing |
| 11.30 | **ziet magie** (de speler) op de markt | 0,65 | 0,72 | 0,70 | 0,65 | 0,30 | 0,58 | 0,90 | realistische angst: calm −0,45; wonder +, maar *geen* 2x (calm < 0,2 na de schrik → Berlyne-rem) |
| 12.00 | slaat een kruis, sluit vroeg | 0,60 | 0,70 | 0,70 | 0,60 | 0,35 | 0,50 | 0,80 | grumpy + buzzing: "bang" |
| 13.00 | vertelt de buurvrouw dat de weduwe Aleid "het gedaan heeft" | | | | | 0,40 | | | **projectie** → roddel in het Getuigensysteem |
| 14.00 | eieren niet verkocht | | | | | | | | **rationalisatie**: "die waren toch al oud" |
| 15.00 | thuis manden vlechten (vaste routine) | 0,55 | 0,62 | 0,68 | 0,58 | 0,48 | 0,54 | 0,60 | **herhalingsdwang**: routine +0,03 calm/u, weinig joy |
| 18.00 | avondeten met gezin | 0,85 | 0,55 | 0,66 | 0,62 | 0,58 | 0,61 | 0,45 | herstel; calm nog onder de basis (dagen) |

### 5.3 De koster (Über-Ich 0,9 · geduld 0,8 · basis-mood −0,5 · weinig company)
Zijn leven is herhaling: getijden luiden, kaarsen, kerk vegen. Herhaling geeft hem **calm**, geen joy.

| Tijd | Handeling | F | E | W | J | C | M | En | Toelichting |
|---|---|---|---|---|---|---|---|---|---|
| 05.30 | klok luiden (metten/priem) | 0,60 | 0,75 | 0,30 | 0,35 | 0,80 | 0,50 | 0,40 | plicht + routine: calm hoog, wonder laag |
| 07.00 | ontbijt: brood, alleen in het kosterhuis | 0,85 | 0,72 | 0,29 | 0,36 | 0,82 | 0,52 | 0,42 | m 0,2: flat, knorrig-neutraal |
| 10.00 | kerk vegen, kaarsen | 0,72 | 0,62 | 0,28 | 0,34 | 0,84 | 0,50 | 0,38 | **grumpy-flat dreigt**: wonder zakt al weken |
| 13.00 | vraagt de smid om een scharnier, kijkt mee in de smidse | 0,65 | 0,58 | 0,48 | 0,50 | 0,80 | 0,56 | 0,55 | origineel (plek smidse, gezelschap vriend): m 2; warm bij het vuur |
| 17.00 | Es wil naar de taveerne | | | | | | | | Über-Ich: eer −0,4 × 0,9 → afgewezen; **uitstel** |
| 17.30 | vesper luiden, voorbereiden Sint-Andries (30 nov, patroon van de kerk) | 0,55 | 0,50 | 0,52 | 0,52 | 0,86 | 0,57 | 0,45 | plicht vervuld +0,05 calm; feest = iets nieuws in aantocht |
| 20.00 | slapen | | | | | | | 0,20 | |

Wat deze drie laten zien: de smid wordt door de dopamine-regel naar nieuw werk geduwd (sublimatie), de marktvrouw
valt na schrik terug op routine (herhalingsdwang, Berlyne), de koster blijft door zijn Über-Ich vastzitten tot iets
nieuws binnen zijn plicht past.

---

## 6. Open vragen voor de gebruiker (voor DECISIONS.md)
1. Akkoord dat dopamine **alleen** joy/energy/voorkeur stuurt en de need altijd vult?
2. Akkoord met de geleidelijke curve (1 → 1/7, herstel halveert per 3 dagen) en 2x één keer per 7 dagen?
3. Welke van de vier extra's (warmte, veiligheid, aanzien, plicht/geloof als gewicht) nemen we op?
4. Afweermechanismen: alleen als zinnetjes/gedrag, of ook met gevolgen in het Getuigensysteem (projectie → roddel)?

---

## Bronnen
1. Freud, S. (1915). *Instincts and Their Vicissitudes* (Triebe und Triebschicksale). Samenvatting, Encyclopedia.com — https://encyclopedia.com/psychology/dictionaries-thesauruses-pictures-and-press-releases/instincts-and-their-vicissitudes
2. Drive/Instinct (Trieb), Encyclopedia.com (International Dictionary of Psychoanalysis) — https://encyclopedia.com/psychology/dictionaries-thesauruses-pictures-and-press-releases/driveinstinct
3. Pleasure principle (psychology), Wikipedia — https://en.wikipedia.org/wiki/Pleasure_principle_(psychology)
4. Reality Principle, Encyclopedia.com — https://encyclopedia.com/psychology/dictionaries-thesauruses-pictures-and-press-releases/reality-principle
5. Russell, J. A. (1980). A Circumplex Model of Affect. *J. Pers. Soc. Psychol.* 39(6) — https://pdodds.w3.uvm.edu/research/papers/others/1980/russell1980a.pdf
6. Dimensional Models (circumplex), Penn State Psych 425 — https://psu.pb.unizin.org/psych425/chapter/circumplex-models/
7. Selected Principles of Pankseppian Affective Neuroscience, *Frontiers in Neuroscience* 2019 (PMC) — https://pmc.ncbi.nlm.nih.gov/articles/PMC6344464/
8. Jaak Panksepp lectures on emotions in animals, humans, Cornell Chronicle — https://news.cornell.edu/index%2ephp/node/286732
9. Defense Mechanisms, StatPearls (NCBI Bookshelf) — https://www.ncbi.nlm.nih.gov/books/NBK559106/
10. Defense Mechanisms In Psychology Explained, Simply Psychology — https://www.simplypsychology.org/defense-mechanisms.html
11. Critique of Psychoanalysis, J. F. Kihlstrom (UC Berkeley) — https://www.ocf.berkeley.edu/~jfkihlstrom/PersonalityWeb/Ch8CritiquePsychoanalysis.htm
12. Psychoanalysis: Science or Pseudoscience? Examining the status of Freudian theory, The Skeptic — https://www.skeptic.org.uk/2021/07/psychoanalysis-science-or-pseudoscience-examining-the-status-of-freudian-theory
13. Schultz, Dayan & Montague (1997). A Neural Substrate of Prediction and Reward. *Science* 275 — https://pubmed.ncbi.nlm.nih.gov/9054347/
14. Idem, volledige tekst (UCL Gatsby) — https://www.gatsby.ucl.ac.uk/~dayan/papers/sdm97.html
15. Bunzeck & Düzel (2006). Absolute coding of stimulus novelty in the human substantia nigra/VTA. *Neuron* 51 — https://research.uni-luebeck.de/en/publications/absolute-coding-of-stimulus-novelty-in-the-human-substantia-nigra/
16. Berridge & Robinson (1998). What is the role of dopamine in reward: hedonic impact, reward learning, or incentive salience? — https://pubmed.ncbi.nlm.nih.gov/9858756/
17. Hedonic treadmill (Brickman & Campbell 1971; Frederick & Loewenstein 1999), Wikipedia — https://en.wikipedia.org/wiki/Hedonic_treadmill
18. Maslow, A. H. (1943). A Theory of Human Motivation. *Psychological Review* 50 — https://psychclassics.yorku.ca/Maslow/motivation.htm
19. Ryan & Deci (2000). Self-determination theory and the facilitation of intrinsic motivation. *American Psychologist* 55 — https://pubmed.ncbi.nlm.nih.gov/11392867/
20. The Genius AI Behind The Sims (GMTK), samenvatting Game Industry Library — https://gameindustrylibrary.com/documents/gmtk-the-genius-ai-behind-the-sims
21. Yanagisawa & Honda (2025). Wundt-curve/Berlyne arousal potential en nieuwsgierigheid, *Frontiers in Psychology* — https://frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2025.1438080/full
22. Mark & Dill (2010). Improving AI Decision Modeling Through Utility Theory, GDC Vault — https://gdcvault.com/play/1012841/Improving-AI-Decision-Modeling-Through
23. Utility system, Wikipedia — https://en.wikipedia.org/wiki/Utility_system
