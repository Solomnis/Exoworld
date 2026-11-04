# Water rond Hattem 1535: voorstel voor de scripts (ew-designer, 2026-11-04)

Onderbouwing en bronnen: `REFERENTIEBOEK_1500.md` §5.1. Dit is een **voorstel** (nog geen besluit); ❓ = aanname.
Alle punten zijn RD-coördinaten (x, y) van middenlijnen. Controlescript van de ontwerper: `Tools/Terrain/check_water_1535.py`
(legt de lijnen naast de muurring en leest AHN-hoogtes).

## Weg (modern)
- `IJssel_noordelijk_deel` (zaad 202067, 499523): nevengeul Scheller en Oldeneler Buitenwaarden (Ruimte voor de Rivier, RWS 2018).
- `uiterwaardwater_midden` (zaad 201632, 499692): kleiput bij 19e-eeuwse steenoven / nevengeulen.
- Zaad "uiterwaardwater west": ligt in de IJssel (cosmetisch).
- `stadsgracht_2` (peil +4,48, binnen de muurring): latere tuinvijver. Regel: grachtstukken met zwaartepunt binnen RING of peil > 3 m overslaan.
- Klein: de kanaalverwijdering knipt een inkeping in de IJsseloever bij ~201400-201440, 499580.

## Houden / aanpassen
- IJssel: ligging en peil +0,50 blijven. Eventueel zandplaten in binnenbochten ❓, veer bij ~201950, 499370 ❓.
- `oude_rivierarm` = de **Grift/Voorgang** (40 voet ≈ 12 m breed, sinds 1415): peil +1,28 -> **+0,6** ❓, hernoemen.
  Verbindingen 12 m breed: naar de Streng `[(201465,498880),(201480,498930),(201491,498970)]`, naar de IJssel
  `[(201758,499283),(201772,499305),(201775,499335)]`.
- `stadsgracht_1` = binnengracht (ja), `stadsgracht` ten noorden van de Dijkpoort = restant buitengracht (waarschijnlijk ja).

## Nieuw (uitgraven na de inpainting; bodem = peil - diepte)
1. **Binnengracht** ❓ breedte 18 m (15-25), peil **+1,7**, diepte 1,5 m; van dam ZO met de klok mee tot dam Dijkpoort (brug bij 201381, 498906):
   `[(201485,498598),(201460,498590),(201420,498582),(201392,498578),(201367,498580),(201337,498590),(201307,498599),(201285,498612),(201267,498635),(201250,498658),(201225,498678),(201198,498693),(201170,498711),(201153,498732),(201144,498760),(201130,498790),(201130,498818),(201137,498845),(201158,498861),(201194,498878),(201224,498892),(201254,498900),(201284,498904),(201314,498907),(201344,498908),(201381,498906),(201420,498900)]`
2. **Buitengracht** ❓ breedte 10 m, peil **+1,7**, Nieuwstadpoort -> west -> Dijkpoort (west: maaiveld ~5,2 m, diep graven):
   `[(201392,498541),(201340,498550),(201290,498566),(201245,498595),(201205,498625),(201165,498655),(201125,498688),(201085,498728),(201060,498770),(201052,498810),(201058,498850),(201078,498888),(201115,498915),(201165,498925),(201215,498928),(201262,498933),(201300,498937),(201335,498940),(201362,498938)]`
3. **Streng** (oostkant, 40 voet ✅) breedte 12 m, peil **+0,6** ❓, Dijkpoort-dam -> langs oostmuur -> ZO:
   `[(201420,498900),(201465,498880),(201505,498845),(201540,498800),(201565,498760),(201575,498720),(201568,498680),(201545,498645),(201510,498612),(201485,498598)]`
   Dammen gracht(+1,7)/Streng(+0,6): Dijkpoort ✅ (~201425, 498902), ZO ❓ (~201485, 498598). Hoenwaardse brug ❓ ~201565, 498760.
   Let op: ZO-hoek loopt door grond van +3,7-4,6 m; RING ligt daar mogelijk te ver naar buiten (lage strook op x ≈ 201480).
4. **Grift ZO uit de Hoenwaard** ❓ (optioneel) breedte 10 m, peil +0,6:
   `[(201575,498720),(201600,498700),(201700,498570),(201800,498490),(201900,498430),(202000,498360),(202100,498270),(202180,498150),(202230,498000),(202260,497850),(202280,497699)]`
5. **Molecatense beek** ❓ breedte 2 m (1,5-2,5), diepte 0,5 m, **aflopend peil** (x, y, peil):
   `[(200300,497699,9.4),(200318,497735,8.2),(200333,497765,7.3),(200355,497799,6.0),(200381,497831,5.9),(200405,497861,5.5),(200427,497888,5.3),(200489,497878,5.0),(200549,497891,4.9),(200605,497908,4.7),(200661,497925,4.4),(200747,497962,3.8),(200831,498001,3.6),(200844,498045,3.5),(200874,498138,3.4),(200911,498214,2.7),(200935,498240,2.65),(200959,498260,2.5),(200985,498279,2.45),(201032,498275,2.4),(201080,498267,2.35),(201120,498259,2.3),(201146,498273,2.25),(201172,498297,2.2),(201197,498338,2.15),(201264,498349,2.1),(201337,498356,2.0),(201370,498420,1.95),(201385,498490,1.9),(201390,498541,1.8)]`
   Mondt uit in de buitengracht, via (201392, 498578) in de binnengracht. In 1535 nog geen wijer/dam (1597), sprengen of Cingelbeek.
   **Molenkolk** ❓ centrum 200335, 497772 (rapport noemde 201335; ligt aan de beek bij de molen, dus 200335), 24 x 14 m, as ~54° vanaf oost, peil +7,3.
   **Molen 1535** (korenmolen 1348, iets NO van het huidige complex): LANDMARK verplaatsen van 200205, 497785 (midden van de straat
   Molecaten, fout) naar ~200360, 497805 ❓, beekrichting ~54°, val ~1,3 m (middelslagrad).
6. **Kasteelgracht** ❓ 8 m breed, peil +1,7, U-vorm aan de stadskant: `[(201250,498673),(201293,498703),(201266,498743),(201223,498713)]`

## Niet toevoegen
Wiessenberger Kolk (ouderdom onbekend); de Waai hooguit als rietmoeras ❓.

## Open
Van Deventer-kaart van Hattem zelf (grachtbreedte, buitengracht), ouderdom Wiessenberger Kolk, plek van de Nyerstatmoyle, dijkprofiel 1535.
