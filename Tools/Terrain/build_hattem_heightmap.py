"""
Hoogtekaart van Hattem rond 1535 voor een Unreal-landschap.

Bron: AHN4 DTM (maaiveld zonder gebouwen) via PDOK, 1 m per pixel, uitsnede in RD (EPSG:28992).
Stappen:
  1. gaten (gebouwen, water) en moderne werken (Apeldoorns Kanaal 1829, jachthaven) weghalen;
  2. die gaten opvullen vanuit de omgeving (piramide-inpainting: grof gemiddelde, daarna gladstrijken);
  3. water dat in 1535 bestond (IJssel, oude rivierarm, stadsgracht) een bodem geven onder de oever;
  4. wegschrijven als 16-bit PNG + RAW voor Unreal, met een JSON met de schaal en de RD-oorsprong.

Gebruik:  python build_hattem_heightmap.py [--download]
Uitvoer:  Art/Terrain/Hattem_1535/ (heightmap_2541x2033.png/.r16, heightmap.json, preview.png)
"""
import json, math, sys, urllib.request
from pathlib import Path
import numpy as np
import tifffile
from PIL import Image, ImageDraw
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "Art/Terrain/Hattem_raw"
OUT = REPO / "Art/Terrain/Hattem_1535"

# Uitsnede: 20 x 16 landschapscomponenten van 127 quads = 2540 x 2032 m, 2541 x 2033 hoekpunten.
X0, Y0, W, H = 200000, 497699, 2541, 2033          # linksonder (RD), breedte/hoogte in pixels (1 m)
Y1 = Y0 + H                                          # bovenkant (noord)
DTM = RAW / "dtm1_m2.tif"
URL = ("https://service.pdok.nl/rws/ahn/wcs/v1_0?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage"
       f"&COVERAGEID=dtm_05m&FORMAT=image/tiff&SUBSET=x({X0},{X0+W})&SUBSET=y({Y0},{Y1})&SCALEFACTOR=0.5")

# Unreal: Z-schaal van de landschapsactor in cm. Hoogte(cm) = (waarde - 32768) / 128 * ZSCALE.
# 25 -> bereik -64..+64 m rond NAP, stap 0,2 cm.
ZSCALE = 25.0

# Moderne werken die weg moeten (RD-polylijnen met een breedte in m, of rechthoeken).
# begint pas onder de rivier: waar het kanaal in de IJssel uitkwam, wordt het weer rivier
CANAL = [(201420, 499560), (201420, 499300), (201425, 499050), (201460, 498960), (201530, 498830),
         (201600, 498700), (201700, 498570), (201800, 498490), (201900, 498430), (202000, 498360),
         (202100, 498270), (202180, 498150), (202230, 498000), (202260, 497850), (202280, 497690)]
CANAL_HALF_WIDTH = 32.0   # water + kanaaldijken
# IJsseloever 1535 over de kanaalmonding (docs/research/IJSSELOEVER_1535.md): rechte lijn tussen ongestoorde AHN-oever.
# In IJSSEL_FIX_BOX wordt alles ten noordoosten van de lijn rivier en alles ten zuidwesten land (kanaal, leidam, inham weg).
IJSSEL_BANK_FIX = [(201340, 499586), (201360, 499579), (201400, 499554), (201420, 499542), (201450, 499525),
                   (201480, 499505), (201520, 499480), (201540, 499468), (201560, 499456)]
IJSSEL_FIX_BOX = (201340, 499420, 201560, 499620)    # xmin, ymin, xmax, ymax; bovenrand blijft onder de overkant
# Dijken 1535 (2026-11-25, docs/research/DIJKEN_1535.md §2/§4): de huidige dijken zijn verhoogd (kruin +5,2..+5,9). Per
# dijk de kruinlijn, kruinhoogte Zc (m NAP), halve kruinbreedte b, talud buiten/binnen (1:s), halve strookbreedte Wc en de
# buitenkant (RD-richting). In de strook: grond zonder dijk = lineair tussen de grond net buiten de strook aan beide kanten,
# dan z = max(grond, Zc - max(0, |d| - b) / s). Waar de grond hoger is (stadsheuvel, Wysenberch) loopt de dijk dood.
DIKES_1535 = [
    ("Gelderse Dijk", [(201360, 498975), (201300, 499033), (201260, 499052), (201211, 499059), (201143, 499096),
                       (201082, 499141), (201031, 499198), (200997, 499261), (200960, 499345), (200916, 499421),
                       (200862, 499488), (200834, 499521), (200798, 499584), (200751, 499657), (200726, 499736),
                       (200721, 499902), (200697, 499988)], 4.0, 2.0, 3.0, 2.0, 25.0, (1.0, 1.0)),
    ("Hoenwaardse dijk", [(201490, 498598), (201550, 498568), (201607, 498538), (201635, 498496), (201657, 498450),
                          (201661, 498422), (201717, 498336), (201761, 498299), (201826, 498263), (201832, 498233),
                          (201813, 498170), (201811, 498135), (201831, 498092), (201847, 498048), (201886, 497985),
                          (201958, 497939), (202020, 497875), (202093, 497837), (202152, 497797), (202191, 497775),
                          (202274, 497744), (202330, 497699)], 4.0, 1.5, 2.5, 1.5, 15.0, (1.0, 0.0)),
    ("Schellerdijk", [(202276, 499753), (202292, 499725), (202327, 499631), (202359, 499551), (202408, 499466),
                      (202441, 499430), (202478, 499394), (202517, 499362), (202541, 499333)], 4.0, 1.5, 3.0, 2.0, 18.0,
     (-1.0, -1.0)),
]
DIKE_KEEP = [((201380, 498955), 62.0)]     # Dijkpoort (oprit/bolwerk 4c/4d) en het hof ervoor (putwip, mesthoop): niet aanraken
# Modern weg (DIJKEN_1535.md §4): jaagpad langs het Apeldoorns Kanaal (OSM-lijn, rug ~1,5 m) en het steenovenplateau
JAAGPAD = [(202308, 497894), (202310, 497904), (202292, 497946), (202270, 497988), (202264, 498011), (202265, 498043), (202269, 498091), (202269, 498124), (202263, 498166), (202254, 498223), (202248, 498258), (202240, 498276), (202226, 498294), (202185, 498331), (202094, 498412), (202046, 498453), (202019, 498470), (201990, 498482), (201801, 498538), (201765, 498554), (201743, 498569), (201717, 498598), (201682, 498652), (201641, 498703), (201602, 498753), (201601, 498756), (201599, 498758), (201596, 498758)]
JAAGPAD_HALF_WIDTH = 6.0
# Moderne wegen op een talud (NWB-straatnamen; zie docs/audit/hoogtekaart_<datum>.md): Hoenwaardseweg (feedback 50),
# Jaagpad (kanaal 1829; de smalle JAAGPAD-strook hierboven liet de rest van het lichaam staan), Hertog Willempad, Koeweg,
# Stralsund (nieuwbouw). Niet: Geldersedijk/Schellerdijk/Kerkhofdijk/Dijkstoelpad/Kuiperijpad (oude dijken K1-K3).
MODERN_ROADS = {"Hoenwaardseweg", "Jaagpad", "Hertog Willempad", "Koeweg", "Stralsund"}
MODERN_ROAD_HALF = 11.0
STEENOVEN = [(201700, 499580), (201835, 499515), (201895, 499700), (201760, 499640)]
REMOVE_BOXES = [(201090, 499080, 201400, 499330),     # jachthaven (xmin, ymin, xmax, ymax)
                (200990, 499030, 201100, 499160)]     # sportbaan

# Water dat in 1535 al bestond: een punt erin (RD), diepte in m onder de oever.
# Punten gekozen uit de lijst van grote watervlakken (zie --list). Niet bewaard (onzeker of modern, ❓):
# het meer ten zuidoosten (201800-202200, 497850-498450) en het meer ten westen van de stad (200380-200820).
# 2026-11-04 (ew-designer, docs/research/WATER_1535_VOORSTEL.md): "IJssel (noordelijk deel)" = nevengeul Scheller en
# Oldeneler Buitenwaarden (Ruimte voor de Rivier), "uiterwaardwater midden" = kleiput -> modern, worden dichtgevuld.
# "Oude rivierarm" is de Grift/Voorgang (40 voet, sinds 1415).
KEEP_WATER = [((202034, 499333), 3.5, "IJssel"),
              ((201541, 499107), 1.5, "Voorgang")]
# Stadsgracht: smalle stukken water rond de binnenstad (de huidige gracht volgt grotendeels de oude loop).
MOAT_BOX = (201060, 498540, 201580, 498980)
MOAT_DEPTH = 1.2
# Open ruimtes (roadmap "Open ruimtes invullen", 2026-11-20; docs/research/OPEN_RUIMTES_1535.md §1-2): de AHN heeft binnen
# de muur in de zuidoosthoek een moderne geul (x ~201476-201492, 2-3 m diep) en een kuil achter de Waterpoort (bodem ~2,6 m).
# Binnen deze vorm (en alleen binnen de muurring) wordt het maaiveld opnieuw ingevuld vanuit de omliggende grond binnen de
# muur (niet vanuit de gracht erbuiten). De bult bij de Verkentoren (de wal) blijft staan.
OPEN_FILL = [[(201472, 498608), (201497, 498608), (201497, 498680), (201515, 498680), (201515, 498724), (201474, 498724),
              (201470, 498680)]]

# Watergangen van 1535 die nu ontbreken (voorstel ew-designer, ❓ = aanname; zie WATER_1535_VOORSTEL.md).
# (naam, soort, RD-middenlijn, breedte m, peil m NAP, diepte m). Graven gebeurt na het opvullen.
# Streng en Voorgang staan via de verbinding in open contact met de IJssel -> IJsselpeil 0,5 (voorstel zei +0,6 ❓).
CHANNELS = [
    ("binnengracht", "gracht", [(201485, 498598), (201460, 498590), (201420, 498582), (201392, 498578), (201367, 498580),
        (201337, 498590), (201307, 498599), (201285, 498612), (201267, 498635), (201250, 498658), (201225, 498678),
        (201198, 498693), (201170, 498711), (201153, 498732), (201144, 498760), (201130, 498790), (201130, 498818),
        (201137, 498845), (201158, 498861), (201194, 498878), (201224, 498892), (201254, 498900), (201284, 498904),
        (201314, 498907), (201344, 498908), (201381, 498906), (201420, 498900)], 18.0, 1.7, 1.5),
    ("buitengracht", "gracht", [(201392, 498541), (201340, 498550), (201290, 498566), (201245, 498595), (201205, 498625),
        (201165, 498655), (201125, 498688), (201085, 498728), (201060, 498770), (201052, 498810), (201058, 498850),
        (201078, 498888), (201115, 498915), (201165, 498925), (201215, 498928), (201262, 498933), (201300, 498937),
        (201335, 498940), (201362, 498938)], 10.0, 1.7, 1.3),
    ("kasteelgracht", "gracht", [(201250, 498673), (201293, 498703), (201266, 498743), (201223, 498713)], 8.0, 1.7, 1.2),
    ("Streng", "rivier", [(201420, 498900), (201465, 498880), (201505, 498845), (201540, 498800), (201565, 498760),
        (201575, 498720), (201568, 498680), (201545, 498645), (201510, 498612), (201485, 498598)], 12.0, 0.5, 1.5),
    ("Voorgang-Streng", "rivier", [(201465, 498880), (201480, 498930), (201491, 498970), (201506, 498980), (201519, 498992),
        (201521, 499014)], 12.0, 0.5, 1.5),
    ("Voorgang-IJssel", "rivier", [(201782, 499214), (201778, 499242), (201772, 499275), (201773, 499305),
        (201775, 499335)], 12.0, 0.5, 1.5),
]
# Overgang gracht (+1,7) -> Streng (+0,5). Tot 2026-11-07 een ronde dam (straal 13 m, vlak op 2,2 m, steile wanden: "dit
# stuk grond moet veranderd worden, maak hier een brug", feedback 7-11). Nu een **sluisbrug** (Tools/Blender/generators/
# hattem_bridges.py): een bakstenen brug met een doorvaart van 6 m waarin schotbalken (sluis) het grachtpeil vasthouden.
# De stadsrekeningen noemen "den dam in den Streng buten der Dijckpoirt" en sluizen bij de Nieuwstadmolen [21]: water werd
# met dammen en sluizen geregeld. (midden RD, stroomrichting in graden tegen de klok in vanaf oost (gracht -> Streng),
# bovenstrooms kanaal, benedenstrooms kanaal). Zelfde getallen in Tools/Terrain/build_hattem_bridges.py.
CHANNEL_LEVEL = {c[0]: c[4] for c in CHANNELS}   # naam -> peil (m NAP)
SLUICES = [((201425, 498902), -15.0, "binnengracht", "Streng"),
           ((201485, 498598), 23.0, "binnengracht", "Streng")]
SLUICE_PASS = 3.0          # m: halve breedte van de doorvaart (6 m)
SLUICE_SILL = 2.0          # m: halve lengte van de drempel (schotbalken) langs de stroom
SLUICE_HALF_LEN = 2.6      # m: halve dikte van de landhoofden langs de stroom
SLUICE_ACROSS = 17.0       # m: landhoofden/dam tot zo ver van de as
SLUICE_ROAD = 3.3          # m NAP: bovenkant landhoofd = brugdek (boog over de doorvaart: aanzet 2,3, kruin 3,05)
SLUICE_SILL_Z = 1.95       # m NAP: drempel boven het grachtpeil (1,7), zodat de watervlakken gescheiden blijven
SLUICE_CORE_MARGIN = 1.5  # m: grond op dekhoogte alleen tot zo ver binnen de gevel van het landhoofd (raster 1 m, diagonaal 1,42)
SLUICE_BRICK_END = 14.0   # m: metselwerk van het landhoofd loopt tot hier langs v (hattem_bridges.py: half_x - 3)
SLUICE_HIDDEN_Z = 0.0     # m NAP: grond binnen de gevel (onder de onderkant van het baksteen, +0,1; de tufvoet gaat dieper)
SLUICE_PASS_OUT = 4.0     # m: doorvaart zo ver buiten de gevel uitgraven (tot in het kanaal)
SLUICE_PASS_DEPTH = 0.6   # m: bodem van de doorvaart onder het peil van die kant
SLUICE_CLIP = 40.0         # m: binnen deze straal graaft elk kanaal alleen aan zijn eigen kant van de sluis
# Molecatense beek 1535 (natuurlijke bronbeek, voorstel ew-designer ❓): RD x, y, waterpeil m NAP (aflopend)
BEEK = [(200300, 497699, 9.4), (200318, 497735, 8.2), (200333, 497765, 7.3), (200355, 497799, 6.0), (200381, 497831, 5.9),
        (200405, 497861, 5.5), (200427, 497888, 5.3), (200489, 497878, 5.0), (200549, 497891, 4.9), (200605, 497908, 4.7),
        (200661, 497925, 4.4), (200747, 497962, 3.8), (200831, 498001, 3.6), (200844, 498045, 3.5), (200874, 498138, 3.4),
        (200911, 498214, 2.7), (200935, 498240, 2.65), (200959, 498260, 2.5), (200985, 498279, 2.45), (201032, 498275, 2.4),
        (201080, 498267, 2.35), (201120, 498259, 2.3), (201146, 498273, 2.25), (201172, 498297, 2.2), (201197, 498338, 2.15),
        (201264, 498349, 2.1), (201337, 498356, 2.0), (201370, 498420, 1.95), (201385, 498490, 1.9), (201390, 498541, 1.8)]
BEEK_WIDTH, BEEK_DEPTH = 2.0, 0.5
# molenkolk bij de molen: centrum, halve assen (m), hoek van de lange as vanaf oost (graden), peil
KOLK = ((200335, 497772), 12.0, 7.0, 54.0, 7.3)
IJSSEL_BANK_SMOOTH = 5.0   # m: band rond de IJssel-rand die gladgestreken wordt (geen zaagtand langs de waterlijn)
IJSSEL_SMOOTH_M = 22.0     # m: vervaging van de IJsselvorm (tanden van de kribbenvakken weg)
BANK_WIDTH = 16.0          # m: zo ver van de waterlijn kan de oever het maaiveld nog verlagen
# Natuurlijker gracht (feedback 7-11 "onnatuurlijk uitziende gracht bij waar de player spawnt", 2026-11-07):
# - breedte +-12% en de as +-0,8 m laten slingeren (lage frequenties, vast zaadje per kanaal);
# - oeverprofiel: ondiepe rand onder water -> plas-dras-strook net boven het peil (1,5-3 m, riet/pitrus via het landmasker)
#   -> talud 1:2..1:3 (wisselend), met een zachte overgang (smooth-min) naar het maaiveld i.p.v. een knik;
# - daarna de oeverzone licht gladstrijken (geen traptreden van 1 m-pixels);
# - de AHN-stukjes 'stadsgracht' (moderne slootjes/vijvertjes met verticale wanden: de kuil bij de spawn) niet meer
#   bewaren; de gegraven binnen-/buitengracht volgt de oude loop al.
KEEP_AHN_MOAT = False
BANK_EDGE = 0.30           # bodem aan de waterlijn = peil - 0,30 x diepte
PLAS_DRAS = (0.12, 0.06)   # m boven het peil aan het begin van de strook, helling van de strook
TALUD = (0.42, 0.10)       # helling van het talud (gemiddeld, +- variatie)
# Kades bij de houten bruggen (feedback 8-11: "beschoeiing oogt als losse balken op de oever", 2026-11-14): de beschoeiing
# (SM_Beschoeiing_4m, bovenkant peil + 0,8) staat nu tegen een rechte oever. Langs het kanaal binnen QUAY_RANGE van de brug
# (+ QUAY_FADE uitloop): water tot de waterlijn op peil - QUAY_DEPTH, daarachter QUAY_WIDTH m vlak op peil + QUAY_TOP,
# dan met hoogstens 1:4 terug naar het maaiveld. Zelfde brugpunten als BRIDGES in build_hattem_bridges.py.
QUAY_SITES = [("binnengracht", (201381, 498906)), ("binnengracht", (201132, 498800)), ("buitengracht", (201053, 498805)),
              ("binnengracht", (201392, 498579)), ("Streng", (201560, 498770))]
QUAY_RANGE, QUAY_FADE = 15.0, 3.0
QUAY_TOP, QUAY_WIDTH, QUAY_DEPTH = 0.75, 2.5, 0.7
# Oprit van de Dijkpoort-voorpoort naar de brug (2026-11-16, roadmap "Dijkpoort vervolg (a)"): het talud tussen de
# voorpoort (x 11) en het brughoofd (x ~22,9) was ~36 % (te steil voor karren). Nu een rechte helling van 4,38 naar
# 3,38 m NAP (~8 %) in het stelsel van de Dijkpoort (blockout.json: +X = naar buiten, +Y = links); de brug begint aan de
# stadskant dus ~0,9 m hoger dan de kade en helt ~5 % naar het veld. Alleen de kern (|y| <= DIJK_RAMP_CORE) gaat op
# hoogte: het bestrate dek en de keermuren zijn een mesh (SM_Poort_Dijkpoort_Oprit, dijkpoort_voorpoort.py) die de
# rand bedekt; zo ligt buiten de keermuren het oude talud en is er geen grondwig tegen de muur.
DIJK_RAMP = (11.0, 4.38, 22.9, 3.38)     # (x0, z0 m NAP, x1, z1 m NAP), lokaal stelsel Dijkpoort
DIJK_RAMP_CORE = 1.6
# Bolwerk (barbacane) bij de Dijkpoort, zelfde stelsel: keel op x 15,4, flanken y -14,2 .. -3,4, halve cirkel om
# (17,2; -8,8) met straal 5,4 (dijkpoort_bolwerk.py). Keldervloer 2,43 m NAP -> maaiveld binnen de muren op 1,93.
DIJK_BOLWERK = (15.4, -14.2, -3.4, 17.2, -8.8, 5.4)
DIJK_BOLWERK_SINK = 1.93


# torendeuren (2026-11-21, roadmap "Torendeuren bereikbaar"): binnen elke muurtoren het maaiveld onder de klinkervloer,
# voor de deur (stadskant) een pad dat van de drempel geleidelijk naar het maaiveld loopt. Leest walls.json (torens:
# midden, z = vloer, yaw; lokaal +X langs de muur, +Y naar buiten, deur op -Y). Let op: build_hattem_walls.py rekent de
# torenhoogte uit dit maaiveld; opnieuw draaien kan de torens een paar cm verschuiven (de muur schuift dan mee).
TOWER_FLOOR_R = 3.0          # m: binnen deze straal (binnenstraal 2,9) het maaiveld onder de vloer
TOWER_FLOOR_SINK = 0.15      # m onder de vloer (klinkervloer is 0,3 dik)
TOWER_DOOR_R = 4.0           # m: buitenkant toren = begin van het pad
TOWER_PATH_HALF = (1.0, 2.5) # m: halve breedte volledig op het pad / tot hier overvloeien naar het maaiveld
TOWER_PATH_SLOPE = 0.18      # gemiddelde helling van het pad (smoothstep: steilste stuk ~1,5x)
TOWER_PATH_LEN = (3.0, 10.0) # m: min/max lengte van het pad
# Uitstapbare oevers (roadmap "Uit het water komen bij steile oevers", 2026-11-21): bij de Streng (RD 201519, 498985)
# grensde de bodem van de gegraven Voorgang-Streng (-0,1) direct aan de vlakke AHN-bodem van de bewaarde Voorgang (+1,06):
# een wand van 1,1 m die je wadend niet op kwam. Langs IJssel/Voorgang (AHN-oevers) ~200 zulke randjes > 44 graden.
# Binnen BANK_LIMIT_ZONE m van de waterlijn (beide kanten) mag de grond per pixel hoogstens BANK_LIMIT_SLOPE dalen:
# alleen ophogen (lage kant), zodat er nergens nieuwe grond onder het peil komt. Driehoeken van het landschap: hoogstens
# ~sqrt(2) x de pixelhelling (0,5 -> 35 graden; de capsule loopt tot 44,8). Kades, sluizen en de Dijkpoort blijven zoals ze zijn.
BANK_LIMIT_SLOPE = 0.5
BANK_LIMIT_ZONE = 5


def dijk_ramp_z(x_local):
    x0, z0, x1, z1 = DIJK_RAMP
    return z0 + (z1 - z0) * (x_local - x0) / (x1 - x0)


def wave(s, seed, lengths=(37.0, 13.0, 5.3), amps=(0.55, 0.3, 0.15)):
    """Zachte ruis -1..1 langs de booglengte s (som van sinussen met vaste fasen per kanaal)."""
    rng = np.random.default_rng(seed)
    out = 0.0
    for L, a in zip(lengths, amps):
        out = out + a * np.sin(2 * np.pi * s / L + rng.uniform(0, 2 * np.pi))
    return out


def smin(a, b, k):
    """Zacht minimum (k = breedte van de overgang in m)."""
    h = np.clip(k - np.abs(a - b), 0.0, None) / k
    return np.minimum(a, b) - h * h * k * 0.25


def rd_to_px(x, y):
    return (x - X0), (Y1 - y)      # kolom, rij (rij 0 = noord)


def polyline_mask(points, half_width):
    rr, cc = np.mgrid[0:H, 0:W]
    mask = np.zeros((H, W), bool)
    for (xa, ya), (xb, yb) in zip(points, points[1:]):
        ca, ra = rd_to_px(xa, ya); cb, rb = rd_to_px(xb, yb)
        # alleen in de omhullende van dit stuk rekenen
        r0, r1 = int(max(0, min(ra, rb) - half_width - 2)), int(min(H, max(ra, rb) + half_width + 2))
        c0, c1 = int(max(0, min(ca, cb) - half_width - 2)), int(min(W, max(ca, cb) + half_width + 2))
        if r0 >= r1 or c0 >= c1:
            continue
        r, c = rr[r0:r1, c0:c1], cc[r0:r1, c0:c1]
        dx, dy = cb - ca, rb - ra
        t = np.clip(((c - ca) * dx + (r - ra) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        d = np.hypot(c - (ca + t * dx), r - (ra + t * dy))
        mask[r0:r1, c0:c1] |= d <= half_width
    return mask


def inpaint(a, hole):
    """Vult hole op vanuit de rest: piramide (gemiddelde van bekende pixels), daarna Jacobi-gladstrijken."""
    if not hole.any():
        return a
    levels = []
    val, known = np.where(hole, 0.0, a), (~hole).astype('f8')
    while min(val.shape) > 8:
        levels.append((val, known))
        h2, w2 = (val.shape[0] + 1) // 2, (val.shape[1] + 1) // 2
        pv = np.zeros((h2 * 2, w2 * 2)); pk = np.zeros_like(pv)
        pv[:val.shape[0], :val.shape[1]] = val * known; pk[:val.shape[0], :val.shape[1]] = known
        s = pv.reshape(h2, 2, w2, 2).sum((1, 3)); k = pk.reshape(h2, 2, w2, 2).sum((1, 3))
        val, known = np.where(k > 0, s / np.maximum(k, 1e-9), 0.0), (k > 0).astype('f8')
    est = np.where(known > 0, val, val[known > 0].mean() if (known > 0).any() else 0.0)
    for val, known in reversed(levels):
        up = np.kron(est, np.ones((2, 2)))[:val.shape[0], :val.shape[1]]
        est = np.where(known > 0, val, up)
        holes = known == 0
        for _ in range(12):   # gladstrijken binnen de gaten
            sm = ndimage.uniform_filter(est, 3, mode='nearest')
            est[holes] = sm[holes]
    return est


def dikes_1535(z, water):
    """Dijken terug naar hun profiel van 1535 (DIKES_1535). Geeft een nieuwe hoogtekaart terug."""
    out = z.copy()
    zs = ndimage.gaussian_filter(z, 4.0)                          # grond naast de strook (ruwweg de mediaan van de band)
    rr_all, cc_all = np.mgrid[0:H, 0:W]
    keep = np.zeros((H, W), bool)
    for (x, y), r in DIKE_KEEP:
        c, rw = rd_to_px(x, y)
        keep |= np.hypot(cc_all - c, rr_all - rw) <= r
    near_water = ndimage.binary_dilation(water, iterations=4)
    for name, pts, zc, b, s_out, s_in, wc, outward in DIKES_1535:
        best_d = np.full((H, W), np.inf); sign_d = np.zeros((H, W)); foot_c = np.zeros((H, W)); foot_r = np.zeros((H, W))
        nrm_c = np.zeros((H, W)); nrm_r = np.zeros((H, W))
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            ca, ra = rd_to_px(xa, ya); cb, rb = rd_to_px(xb, yb)
            dx, dy = cb - ca, rb - ra
            L = math.hypot(dx, dy)
            nx, ny = -dy / L, dx / L                                   # normaal in pixelassen (kolom, rij)
            # buitenkant: RD (ox, oy) -> pixel (ox, -oy)
            if nx * outward[0] - ny * outward[1] < 0:
                nx, ny = -nx, -ny
            r0, r1 = int(max(0, min(ra, rb) - wc - 2)), int(min(H, max(ra, rb) + wc + 2))
            c0, c1 = int(max(0, min(ca, cb) - wc - 2)), int(min(W, max(ca, cb) + wc + 2))
            if r0 >= r1 or c0 >= c1:
                continue
            r, c = rr_all[r0:r1, c0:c1], cc_all[r0:r1, c0:c1]
            t = np.clip(((c - ca) * dx + (r - ra) * dy) / (L * L), 0, 1)
            fc, fr = ca + t * dx, ra + t * dy
            d = np.hypot(c - fc, r - fr)
            sg = np.sign((c - fc) * nx + (r - fr) * ny)
            better = d < best_d[r0:r1, c0:c1]
            for arr, val in ((best_d, d), (sign_d, sg), (foot_c, fc), (foot_r, fr), (nrm_c, nx), (nrm_r, ny)):
                arr[r0:r1, c0:c1] = np.where(better, val, arr[r0:r1, c0:c1])
        corr = (best_d <= wc) & ~keep & ~near_water
        if not corr.any():
            continue
        dsig = (best_d * sign_d)[corr]
        fc, fr, nx, ny = foot_c[corr], foot_r[corr], nrm_c[corr], nrm_r[corr]
        off = wc + 7.5
        def sample(cx, cy):
            return ndimage.map_coordinates(zs, [np.clip(cy, 0, H - 1), np.clip(cx, 0, W - 1)], order=1, mode="nearest")
        g_out = sample(fc + nx * off, fr + ny * off)
        g_in = sample(fc - nx * off, fr - ny * off)
        base = g_in + (g_out - g_in) * (dsig + wc) / (2 * wc)
        slope = np.where(dsig > 0, s_out, s_in)
        dike = zc - np.maximum(0.0, np.abs(dsig) - b) / slope
        new = np.maximum(base, dike)
        # zachte rand (laatste 4 m van de strook): overvloeien naar de oude hoogte
        wgt = np.clip((wc - np.abs(dsig)) / 4.0, 0, 1)
        old = out[corr]
        out[corr] = old + (new - old) * wgt
        print(f"  dijk {name}: {int(corr.sum())} pixels, kruin was max {old[np.abs(dsig) <= b + 1].max():.2f} -> "
              f"{out[corr][np.abs(dsig) <= b + 1].max():.2f} m NAP")
    return out


def limit_bank_slope(z, water, keep):
    """Grond binnen BANK_LIMIT_ZONE px van de waterlijn en onder water: per buurpixel hoogstens BANK_LIMIT_SLOPE x afstand lager dan
    de buur (alleen ophogen). Pixels buiten de zone of in `keep` veranderen niet, maar tellen wel als buur."""
    edge = ndimage.binary_dilation(water, iterations=1) & ndimage.binary_dilation(~water, iterations=1)
    # ook de hele waterbodem: twee watervlakken kunnen met een wand op elkaar aansluiten (Voorgang-Streng / Voorgang)
    zone = (ndimage.binary_dilation(edge, iterations=BANK_LIMIT_ZONE) | water) & ~keep
    r_, c_ = np.nonzero(zone)
    r0, r1, c0, c1 = max(0, r_.min() - 1), r_.max() + 2, max(0, c_.min() - 1), c_.max() + 2
    win, zw = z[r0:r1, c0:c1].copy(), zone[r0:r1, c0:c1]
    before = win.copy()
    s1, s2 = BANK_LIMIT_SLOPE, BANK_LIMIT_SLOPE * np.sqrt(2.0)
    for _ in range(400):
        p = np.pad(win, 1, mode='edge')
        lim = np.maximum.reduce([p[:-2, 1:-1] - s1, p[2:, 1:-1] - s1, p[1:-1, :-2] - s1, p[1:-1, 2:] - s1,
                                 p[:-2, :-2] - s2, p[:-2, 2:] - s2, p[2:, :-2] - s2, p[2:, 2:] - s2])
        new = np.where(zw, np.maximum(win, lim), win)
        if np.abs(new - win).max() < 1e-4:
            win = new
            break
        win = new
    out = z.copy()
    out[r0:r1, c0:c1] = win
    return out, int((win - before > 0.01).sum())


def main():
    if "--download" in sys.argv or not DTM.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        print("AHN downloaden...")
        urllib.request.urlretrieve(URL, DTM)
    a = tifffile.imread(DTM).astype('f8')
    assert a.shape == (H, W), a.shape
    nodata = ~((a > -50) & (a < 200))
    print(f"AHN: {a[~nodata].min():.1f} .. {a[~nodata].max():.1f} m NAP, {nodata.mean()*100:.1f}% zonder waarde")

    # 1. moderne werken weg
    remove = polyline_mask(CANAL, CANAL_HALF_WIDTH)
    remove |= polyline_mask(JAAGPAD, JAAGPAD_HALF_WIDTH)
    simg = Image.new("L", (W, H), 0)
    ImageDraw.Draw(simg).polygon([rd_to_px(x, y) for x, y in STEENOVEN], fill=1)
    remove |= np.asarray(simg, bool)
    for xa, ya, xb, yb in REMOVE_BOXES:
        ca, ra = rd_to_px(xa, yb); cb, rb = rd_to_px(xb, ya)
        remove[max(0, ra):rb, max(0, ca):cb] = True

    # 2. water dat blijft: componenten van "geen waarde" (zonder de verwijderde stukken) met een zaadpunt
    labels, n = ndimage.label(nodata & ~remove)
    bx0, by0, bx1, by1 = IJSSEL_FIX_BOX
    img = Image.new("L", (W, H), 0)
    ImageDraw.Draw(img).polygon([rd_to_px(x, y) for x, y in IJSSEL_BANK_FIX + [(bx1, by1), (bx0, by1)]], fill=1)
    fix_river = np.asarray(img, bool)
    fix_box = np.zeros((H, W), bool)
    c0, r0 = rd_to_px(bx0, by1); c1, r1 = rd_to_px(bx1, by0); fix_box[int(r0):int(r1), int(c0):int(c1)] = True
    fix_land = fix_box & ~fix_river
    water = np.zeros((H, W), bool)
    depth = np.zeros((H, W))
    ijssel_mask = None
    for (x, y), d, name in KEEP_WATER:
        c, r = rd_to_px(x, y)
        lab = labels[int(r), int(c)]
        if lab == 0:
            print(f"  waarschuwing: zaadpunt {name} ({x},{y}) ligt niet in water")
            continue
        comp = labels == lab
        if name == "IJssel":
            comp = (comp & ~fix_land) | fix_river        # oeverlijn 1535 over de oude kanaalmonding
        if d >= 3.0:
            # rivier: kribben (19e eeuw) wegwerken door de oeverlijn te sluiten
            comp = ndimage.binary_closing(comp, structure=np.ones((3, 3)), iterations=18) | comp
            if name == "IJssel":
                # de vakken tussen de kribben (> 36 m) bleven als tanden in de oever staan (roadmap "Landschap", 2026-11-24):
                # de vorm vervagen en opnieuw afkappen rondt de oever af zonder hem te verplaatsen
                comp = ndimage.gaussian_filter(comp.astype(np.float32), IJSSEL_SMOOTH_M, mode="nearest") > 0.5
        water |= comp
        if name == "IJssel":
            ijssel_mask = comp
        dist = ndimage.distance_transform_edt(comp)
        depth = np.maximum(depth, np.where(comp, d * np.clip(dist / 15.0, 0.25, 1.0), 0))
        print(f"  water: {name}, {comp.sum()} m2")

    # stadsgracht: langgerekte stukken (vult < 25% van de eigen omhullende) binnen MOAT_BOX, maar niet binnen de muurring
    # (daar ligt een latere tuinvijver, peil +4,5; ew-designer 2026-11-04)
    blk = json.loads((OUT / "blockout.json").read_text(encoding="utf-8"))
    ring_img = Image.new("L", (W, H), 0)
    ImageDraw.Draw(ring_img).polygon([rd_to_px(x, y) for x, y in blk["ring"]], fill=1)
    inside_ring = np.asarray(ring_img, bool)
    objs = ndimage.find_objects(labels)
    bx0, by0, bx1, by1 = MOAT_BOX
    c0, r0 = rd_to_px(bx0, by1); c1, r1 = rd_to_px(bx1, by0)
    moat_area = 0
    for i, sl in enumerate(objs if KEEP_AHN_MOAT else []):
        if sl is None or sl[0].start < r0 or sl[0].stop > r1 or sl[1].start < c0 or sl[1].stop > c1:
            continue
        comp = labels[sl] == i + 1
        area = comp.sum()
        rr_, cc_ = np.nonzero(comp)
        if inside_ring[sl][rr_, cc_].mean() > 0.5:
            print(f"  overgeslagen: water binnen de muurring ({area} m2, modern)")
            continue
        if area > 300 and area < 0.25 * comp.size:
            sub = np.zeros((H, W), bool); sub[sl] = comp
            water |= sub
            depth = np.maximum(depth, np.where(sub, MOAT_DEPTH, 0))
            moat_area += area
    print(f"  water: stadsgracht, {moat_area} m2")

    hole = nodata | remove
    filled = inpaint(a, hole)
    # gebouwgaten en verwijderde werken iets gladder laten aansluiten
    soft = ndimage.binary_dilation(hole & ~water, iterations=3)
    sm = ndimage.gaussian_filter(filled, 2.0)
    filled[soft] = sm[soft]
    # open ruimtes: geul/kuil binnen de muur dicht, alleen vanuit grond binnen de ring invullen
    if OPEN_FILL:
        oimg = Image.new("L", (W, H), 0)
        for poly in OPEN_FILL:
            ImageDraw.Draw(oimg).polygon([rd_to_px(x, y) for x, y in poly], fill=1)
        ofill = np.asarray(oimg, bool) & inside_ring
        r_, c_ = np.nonzero(ofill)
        ra, rb, ca, cb = max(0, r_.min() - 30), r_.max() + 31, max(0, c_.min() - 30), c_.max() + 31
        win = filled[ra:rb, ca:cb]
        unknown = ofill[ra:rb, ca:cb] | ~inside_ring[ra:rb, ca:cb]
        est = inpaint(win, unknown)
        sm_ = ndimage.gaussian_filter(est, 1.5)
        edge = ndimage.binary_dilation(ofill[ra:rb, ca:cb], iterations=2) & inside_ring[ra:rb, ca:cb]
        before = win[ofill[ra:rb, ca:cb]].mean()
        win[ofill[ra:rb, ca:cb]] = est[ofill[ra:rb, ca:cb]]
        win[edge] = sm_[edge]
        print(f"  open ruimtes: {int(ofill.sum())} m2 opgevuld, gemiddeld {before:.2f} -> {win[ofill[ra:rb, ca:cb]].mean():.2f} m")
    # 3. waterbodem onder de oever
    final = np.where(water, filled - depth, filled)
    # IJsseloever gladstrijken (2026-11-24): de bodem lag direct 0,9 m onder de rand langs het pixeltrapje van het masker ->
    # zaagtand van 1-2 m langs de waterlijn. Band van IJSSEL_BANK_SMOOTH m aan beide kanten van de rand.
    if ijssel_mask is not None:
        edge_d = np.where(ijssel_mask, ndimage.distance_transform_edt(ijssel_mask), ndimage.distance_transform_edt(~ijssel_mask))
        band = edge_d <= IJSSEL_BANK_SMOOTH
        final = np.where(band, ndimage.gaussian_filter(final, 2.0), final)

    # 3b. dijken 1535 (zie DIKES_1535); na het opvullen, voor de watergangen/oprit (die maken hun eigen vorm)
    final = dikes_1535(final, water)

    # 3c. moderne weglichamen weg (2026-11-27, feedback 50 "autowegen uit de hoogtekaart" + Tools/Terrain/audit_heightmap.py):
    # wegen uit het NWB met een talud van 0,5-1,2 m die in 1535 niet bestonden. Binnen 30 m van de drie oude dijken, de
    # Dijkpoort en de stad (+30 m) niets aanraken. Alleen omlaag (min): sloten ernaast blijven.
    nwb = json.loads((RAW / "nwb.json").read_text(encoding="utf-8"))
    road_mask = np.zeros((H, W), bool)
    for f in nwb["features"]:
        if f["properties"].get("sttNaam") not in MODERN_ROADS:
            continue
        g = f["geometry"]
        for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            road_mask |= polyline_mask([tuple(q[:2]) for q in ln], MODERN_ROAD_HALF)
    keep = ndimage.binary_dilation(inside_ring, iterations=30)
    for _, pts, *_rest in DIKES_1535:
        keep |= polyline_mask(pts, 30.0)
    rr_g, cc_g = np.mgrid[0:H, 0:W]
    for (kx, ky), kr in DIKE_KEEP:
        kc, kr_ = rd_to_px(kx, ky)
        keep |= np.hypot(cc_g - kc, rr_g - kr_) <= kr
    road_mask &= ~keep & ~water
    if road_mask.any():
        filled = inpaint(final, road_mask)
        lowered = np.where(road_mask, np.minimum(final, filled), final)
        print(f"  moderne weglichamen: {int(road_mask.sum())} px, tot {float((final - lowered).max()):.2f} m omlaag")
        final = lowered

    # 4. watergangen van 1535 graven (na het opvullen): natuurlijk bodem- en oeverprofiel, sluizen tussen gracht en Streng
    rr, cc = np.mgrid[0:H, 0:W]
    # sluizen: lokale assen (u langs de stroom, v dwars) per sluis
    sl_geo = []
    for (x, y), ang, up, down in SLUICES:
        c, r = rd_to_px(x, y)
        a = np.radians(ang)
        du, dv = (cc - c), -(rr - r)                  # rij omlaag = zuid -> RD-y omhoog
        u = du * np.cos(a) + dv * np.sin(a)
        v = -du * np.sin(a) + dv * np.cos(a)
        near = np.hypot(du, dv) <= SLUICE_CLIP
        sl_geo.append((u, v, near, up, down))
    seeds = [{"rd": list(KEEP_WATER[0][0]), "name": "IJssel", "kind": "rivier", "level": None},
             {"rd": list(KEEP_WATER[1][0]), "name": "Voorgang", "kind": "rivier", "level": None}]
    bank_zone = np.zeros((H, W), bool)
    quays = []
    for ci, (name, kind, pts, width, level, dep) in enumerate(CHANNELS):
        half0 = width / 2.0
        # afstand (met teken) en booglengte tot de middenlijn, alleen in de omhullende rekenen
        d = np.full((H, W), np.inf)
        sd = np.zeros((H, W))
        sarc = np.zeros((H, W))
        s_acc = 0.0
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            ca, ra = rd_to_px(xa, ya)
            cb, rb = rd_to_px(xb, yb)
            seg_len = float(np.hypot(cb - ca, rb - ra))
            m = half0 * 1.2 + 1.0 + BANK_WIDTH + 2
            r0, r1 = int(max(0, min(ra, rb) - m)), int(min(H, max(ra, rb) + m))
            c0, c1 = int(max(0, min(ca, cb) - m)), int(min(W, max(ca, cb) + m))
            r, c = rr[r0:r1, c0:c1], cc[r0:r1, c0:c1]
            dx, dy = cb - ca, rb - ra
            t = np.clip(((c - ca) * dx + (r - ra) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            dd = np.hypot(c - (ca + t * dx), r - (ra + t * dy))
            sgn = np.sign((c - ca) * dy - (r - ra) * dx) * dd
            closer = dd < d[r0:r1, c0:c1]
            d[r0:r1, c0:c1] = np.where(closer, dd, d[r0:r1, c0:c1])
            sd[r0:r1, c0:c1] = np.where(closer, sgn, sd[r0:r1, c0:c1])
            sarc[r0:r1, c0:c1] = np.where(closer, s_acc + t * seg_len, sarc[r0:r1, c0:c1])
            s_acc += seg_len
        zone = np.isfinite(d)
        seed = 1535 + ci * 17
        half = half0 * (1.0 + 0.12 * wave(sarc, seed))                         # breedte +-12%
        off = (0.8 if width >= 10 else 0.4) * wave(sarc, seed + 1, (53.0, 21.0, 8.0), (0.6, 0.3, 0.1))
        de = np.where(zone, np.abs(sd - off), np.inf)                          # afstand tot de slingerende as
        # alleen aan de eigen kant van een sluis graven (anders zakt de Streng-oever onder het grachtpeil weg)
        allowed = np.ones((H, W), bool)
        for u, v, near, up, down in sl_geo:
            if name == down:
                allowed &= ~(near & (u < SLUICE_HALF_LEN))
            elif name == up:
                allowed &= ~(near & (u > -SLUICE_HALF_LEN))
        chan = (de <= half) & allowed
        e = de - half                                                           # afstand buiten de waterlijn
        bank = (e > 0) & (e <= BANK_WIDTH) & allowed & ~water
        bottom = level - dep * (BANK_EDGE + (1 - BANK_EDGE) * np.clip(1.0 - (de / np.maximum(half, 1e-3)) ** 2, 0, 1))
        final = np.where(chan, np.minimum(final, bottom), final)
        # oever: ondiepe rand -> plas-dras -> talud
        berm = 1.5 + 0.75 * (1.0 + wave(sarc, seed + 2, (29.0, 11.0), (0.7, 0.3)))     # 1,5..3 m
        slope = TALUD[0] + TALUD[1] * wave(sarc, seed + 3, (41.0, 17.0), (0.7, 0.3))
        z_edge = level - dep * BANK_EDGE
        rise = 1.4
        z1 = level + PLAS_DRAS[0]
        z2 = z1 + berm * PLAS_DRAS[1]
        ee = np.where(np.isfinite(e), e, 0.0)
        prof = np.where(ee < rise, z_edge + (z1 - z_edge) * np.clip(ee, 0, None) / rise,
                        np.where(ee < rise + berm, z1 + (ee - rise) * PLAS_DRAS[1], z2 + (ee - rise - berm) * slope))
        final = np.where(bank, smin(final, prof, 0.6), final)
        bank_zone |= bank
        for qc, (qx, qy) in QUAY_SITES:                 # kades: pas na het gladstrijken toepassen (zie onder)
            if qc == name:
                qcol, qrow = rd_to_px(qx, qy)
                s_site = sarc[int(round(qrow)), int(round(qcol))]
                wq = np.clip((QUAY_RANGE + QUAY_FADE - np.abs(sarc - s_site)) / QUAY_FADE, 0, 1) * zone * allowed
                quays.append((np.where(np.isfinite(e), e, np.inf), wq, level))
        water |= chan
        seeds.append({"rd": list(pts[len(pts) // 2]), "name": name, "kind": kind, "level": level})
        print(f"  gegraven: {name}, {chan.sum()} m2, peil {level:+.2f}, diepte {dep} m (natuurlijke oever)")
    # oeverzone licht gladstrijken (geen trapjes van 1 m-pixels); waterbodem en sluizen blijven zoals ze zijn
    sm = ndimage.gaussian_filter(final, 1.1)
    soft = bank_zone & ~water
    final = np.where(soft, sm, final)
    # kades bij de houten bruggen (na het gladstrijken, anders vervaagt de rechte oever)
    keep_shape = np.zeros((H, W), bool)          # bewust steile vormen: niet door de oeverbegrenzing (4f) laten afvlakken
    for e, wq, level in quays:
        keep_shape |= (e > -QUAY_DEPTH * 4 - 2.0) & (e <= QUAY_WIDTH + 4 * QUAY_TOP + 2.0) & (wq > 0)
        front = (e > -1.8) & (e <= 0.0) & (wq > 0)
        final = np.where(front, final + wq * (np.minimum(final, level - QUAY_DEPTH) - final), final)
        target = np.where(e <= QUAY_WIDTH, level + QUAY_TOP, level + QUAY_TOP - (e - QUAY_WIDTH) * 0.25)
        top = (e > 0.0) & (e <= QUAY_WIDTH + 4 * QUAY_TOP + 2.0) & (wq > 0)
        final = np.where(top, final + wq * (np.maximum(final, target) - final), final)
        flat = (e > 0.0) & (e <= QUAY_WIDTH) & (wq > 0)     # kade zelf vlak, ook waar het maaiveld hoger lag
        final = np.where(flat, final + wq * (target - final), final)
        print(f"  kade: {int((wq >= 1).sum())} m2 volle sterkte, peil {level:+.2f} -> kade {level + QUAY_TOP:+.2f}")
    # sluizen: drempel in de doorvaart, landhoofden (dam met weg) aan weerszijden; de brug dekt de randen af.
    # Het dek helt van maaiveld naar maaiveld (de oevers zijn niet even hoog: bij de Dijkpoort loopt de noordkant op naar
    # de dijk); in het midden minstens SLUICE_ROAD (boog over de doorvaart). Rondom loopt het maaiveld met hoogstens
    # 1:2,2 naar het dek toe (geen kuil en geen muur rond de weg). Deklijn -> sluices.json (voor build_hattem_bridges.py).
    sluice_out = []
    near_water = ndimage.binary_dilation(water, iterations=4)        # de natuurlijke oever bij de sluis niet optrekken
    for (u, v, near, up, down), ((x, y), ang, _, _) in zip(sl_geo, SLUICES):
        a = np.radians(ang)
        ends = []
        for sgn in (-1, 1):                       # maaiveld net buiten de uiteinden van het dek, langs v
            pts = [(x + (-np.sin(a)) * sgn * (SLUICE_ACROSS + 2) + np.cos(a) * du_,
                    y + np.cos(a) * sgn * (SLUICE_ACROSS + 2) + np.sin(a) * du_) for du_ in (-2.0, 0.0, 2.0)]
            zs = [final[int(round(Y1 - py)), int(round(px - X0))] for px, py in pts]
            ends.append(float(np.clip(np.median(zs), SLUICE_SILL_Z + 0.6, 6.0)))
        za, zb = ends                              # za bij v = -ACROSS, zb bij v = +ACROSS
        mid = (za + zb) / 2
        if mid < SLUICE_ROAD:
            za, zb = za + SLUICE_ROAD - mid, zb + SLUICE_ROAD - mid
        deck = za + (zb - za) * (np.clip(v, -SLUICE_ACROSS, SLUICE_ACROSS) + SLUICE_ACROSS) / (2 * SLUICE_ACROSS)
        sill = (np.abs(u) <= SLUICE_SILL) & (np.abs(v) <= SLUICE_PASS + 0.5)
        abut = (np.abs(u) <= SLUICE_HALF_LEN) & (np.abs(v) > SLUICE_PASS) & (np.abs(v) <= SLUICE_ACROSS)
        # rondom het dek: maaiveld naar de deklijn trekken, met een helling van hoogstens 0,45 (beide kanten op)
        dist = np.maximum(np.abs(u) - SLUICE_HALF_LEN, 0) + np.maximum(np.abs(v) - SLUICE_ACROSS, 0)
        zone = (dist > 0) & (dist <= 8.0) & ~(np.abs(v) <= SLUICE_PASS + 2.5) & ~near_water
        lim = dist * 0.45
        final = np.where(zone, deck + np.clip(final - deck, -lim, lim), final)
        # Alleen de kern van het landhoofd op dekhoogte. Het landhoofd staat schuin op het raster van 1 m; met het hele
        # landhoofd (|u| <= 2,6 = de gevel van de brug) op dekhoogte lag de helling naar de grachtbodem buiten de gevel en
        # staken er driehoekige grondpunten door het metselwerk (feedback 8-11 "grond loopt bijzonder tegen de brug aan").
        # Een buurpixel van de kern ligt hoogstens 1,42 m verder, dus de helling blijft binnen de gevel (|u| < 2,6).
        # De rest van het landhoofd (binnen de gevel, langs het metselwerk tot 1,5 m voor het einde) gaat omlaag tot onder de
        # voet van het metselwerk; die pixels zijn onzichtbaar en trekken de grond buiten de gevel niet meer omhoog (de
        # AHN-dam lag hier nog 3-5 m hoog). Aan de uiteinden (vleugels onder het dek) blijft het hele landhoofd op dekhoogte.
        core = abut & ((np.abs(u) <= SLUICE_HALF_LEN - SLUICE_CORE_MARGIN) | (np.abs(v) > SLUICE_BRICK_END - SLUICE_CORE_MARGIN))
        hidden = abut & ~core
        final[core] = deck[core]
        final[hidden] = np.minimum(final[hidden], SLUICE_HIDDEN_Z)
        final[sill] = SLUICE_SILL_Z
        keep_shape |= (np.abs(u) <= SLUICE_HALF_LEN + 10.0) & (np.abs(v) <= SLUICE_ACROSS + 10.0)   # incl. de 8 m rondom het dek
        water &= ~(sill | abut)
        # doorvaart voor en achter de drempel uitgraven tot onder het peil van die kant, met water erin: daar lag nog de
        # AHN-dam (aardhopen onder de boog, opname 2026-11-11). Bovenstrooms (-u) de gracht, benedenstrooms (+u) de Streng.
        for sgn, lev in ((-1, CHANNEL_LEVEL[up]), (1, CHANNEL_LEVEL[down])):
            gat = (np.abs(v) <= SLUICE_PASS - 0.1) & (sgn * u > SLUICE_SILL) & (sgn * u <= SLUICE_HALF_LEN + SLUICE_PASS_OUT)
            final[gat] = np.minimum(final[gat], lev - SLUICE_PASS_DEPTH)
            water |= gat
        sluice_out.append({"rd": [x, y], "flow_deg": ang, "z_a": round(za, 3), "z_b": round(zb, 3),
                           "note": "z_a = dek bij v = -ACROSS (lokaal -X van de brug), z_b bij +ACROSS"})
        print(f"  sluis bij {x},{y}: dek {za:+.2f} .. {zb:+.2f} m NAP")
    (OUT / "sluices.json").write_text(json.dumps(sluice_out, indent=1), encoding="utf-8")
    # 4c. oprit Dijkpoort (zie DIJK_RAMP): kern op de hellinglijn, niet in het water of op de lage kaderand
    g = next(x for x in blk["gates"] if x["name"] == "Dijkpoort")
    ga = np.radians(g["yaw_deg"])
    gc, gr = rd_to_px(*g["pos"])
    du, dv = cc - gc, -(rr - gr)                  # rij omlaag = zuid -> RD-y omhoog
    lx = du * np.cos(ga) + dv * np.sin(ga)
    ly = -du * np.sin(ga) + dv * np.cos(ga)
    oprit = ((lx >= DIJK_RAMP[0] - 0.5) & (lx <= DIJK_RAMP[2] + 0.5) & (np.abs(ly) <= DIJK_RAMP_CORE) & ~water &
             (final >= CHANNEL_LEVEL["binnengracht"] + 0.1))
    final[oprit] = dijk_ramp_z(lx[oprit])
    keep_shape |= ndimage.binary_dilation(oprit, iterations=2)
    print(f"  oprit Dijkpoort: {int(oprit.sum())} pixels, {DIJK_RAMP[1]:.2f} -> {DIJK_RAMP[3]:.2f} m NAP")
    # 4d. bolwerk Dijkpoort (SM_Poort_Dijkpoort_Bolwerk, docs/research/DIJKPOORT_BOLWERK_ONTWERP.md): binnen de muren
    # (1 m van de buitenkant; de muur is 2,6 m dik) het maaiveld onder de keldervloer, anders steekt het in de kelder
    (bx0, bfy0, bfy1, bcx, bcy, br), bz = DIJK_BOLWERK, DIJK_BOLWERK_SINK
    inset = 1.0
    d_in = (((lx >= bx0 + inset) & (lx <= bcx) & (ly >= bfy0 + inset) & (ly <= bfy1 - inset)) |
            ((lx > bcx) & (np.hypot(lx - bcx, ly - bcy) <= br - inset)))
    final[d_in] = np.minimum(final[d_in], bz)
    keep_shape |= ndimage.binary_dilation(d_in, iterations=3)
    print(f"  bolwerk Dijkpoort: {int(d_in.sum())} pixels onder {bz:.2f} m NAP")
    # 4e. torendeuren (zie TOWER_*): vloer vrij, pad van de drempel naar het maaiveld
    walls_json = OUT / "walls.json"
    if walls_json.exists():
        for t in json.loads(walls_json.read_text(encoding="utf-8"))["towers"]:
            tz, ta = t["z"], np.radians(t["yaw_rd"])
            tc, tr = rd_to_px(*t["rd"])
            r0_, r1_ = int(max(0, tr - 16)), int(min(H, tr + 17))
            c0_, c1_ = int(max(0, tc - 16)), int(min(W, tc + 17))
            du, dv = cc[r0_:r1_, c0_:c1_] - tc, -(rr[r0_:r1_, c0_:c1_] - tr)
            lx = du * np.cos(ta) + dv * np.sin(ta)
            ly = -du * np.sin(ta) + dv * np.cos(ta)
            win = final[r0_:r1_, c0_:c1_]
            wet = water[r0_:r1_, c0_:c1_]
            inner = (np.hypot(lx, ly) <= TOWER_FLOOR_R) & ~wet
            raised = int((win[inner] > tz - TOWER_FLOOR_SINK).sum())
            win[inner] = np.minimum(win[inner], tz - TOWER_FLOOR_SINK)
            # natuurlijk maaiveld langs de as van het pad (d = afstand vanaf de toren)
            def axis(d):
                rx = t["rd"][0] + (TOWER_DOOR_R + d) * np.sin(ta)
                ry = t["rd"][1] - (TOWER_DOOR_R + d) * np.cos(ta)
                c_, r_ = rd_to_px(rx, ry)
                return float(ndimage.map_coordinates(final, [[r_], [c_]], order=1)[0])
            length = TOWER_PATH_LEN[0]
            while length < TOWER_PATH_LEN[1] and abs(axis(length) - tz) / length > TOWER_PATH_SLOPE:
                length += 0.5
            g_end = axis(length)
            d = -ly - TOWER_DOOR_R
            k = np.clip(d / length, 0.0, 1.0)
            path_z = tz - 0.02 + (g_end - tz + 0.02) * k * k * (3 - 2 * k)
            w = np.clip((TOWER_PATH_HALF[1] - np.abs(lx)) / (TOWER_PATH_HALF[1] - TOWER_PATH_HALF[0]), 0.0, 1.0)
            w = w * np.clip((length + 2.0 - d) / 2.0, 0.0, 1.0)          # aan het eind overvloeien
            zone = (d >= -0.6) & (w > 0) & ~wet
            win[zone] = win[zone] * (1 - w[zone]) + path_z[zone] * w[zone]
            print(f"  toren {t['name']}: vloer {tz:.2f}, {raised} px onder de vloer gezet, pad {length:.1f} m naar "
                  f"{g_end:.2f} m NAP (drempel {axis(0.3) - tz:+.2f} -> {path_z[zone].min() - tz:+.2f}..{path_z[zone].max() - tz:+.2f})")
    # 4f. uitstapbare oevers (zie BANK_LIMIT_*): helling rond de waterlijn begrenzen door de lage kant op te hogen
    final, n_bank = limit_bank_slope(final, water, keep_shape)
    print(f"  oevers: {n_bank} pixels opgehoogd (helling <= {BANK_LIMIT_SLOPE} binnen {BANK_LIMIT_ZONE} m van de waterlijn)")
    # 5. beek (aflopend peil): smalle geul + lint voor build_hattem_water.py; niet in de vlakke waterlichamen
    beek = np.zeros((H, W), bool)
    half = BEEK_WIDTH / 2.0
    dmin = np.full((H, W), np.inf); lev = np.zeros((H, W))
    for (xa, ya, la), (xb, yb, lb) in zip(BEEK, BEEK[1:]):
        ca, ra = rd_to_px(xa, ya); cb, rb = rd_to_px(xb, yb)
        m = half + 6
        r0, r1 = int(max(0, min(ra, rb) - m)), int(min(H, max(ra, rb) + m))
        c0, c1 = int(max(0, min(ca, cb) - m)), int(min(W, max(ca, cb) + m))
        r, c = rr[r0:r1, c0:c1], cc[r0:r1, c0:c1]
        dx, dy = cb - ca, rb - ra
        t = np.clip(((c - ca) * dx + (r - ra) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        d = np.hypot(c - (ca + t * dx), r - (ra + t * dy))
        closer = d < dmin[r0:r1, c0:c1]
        dmin[r0:r1, c0:c1] = np.where(closer, d, dmin[r0:r1, c0:c1])
        lev[r0:r1, c0:c1] = np.where(closer, la + t * (lb - la), lev[r0:r1, c0:c1])
    beek = (dmin <= half + 0.5) & ~water
    bank = (dmin > half + 0.5) & (dmin <= half + 5) & ~water
    final = np.where(beek, np.minimum(final, lev - BEEK_DEPTH * (0.5 + 0.5 * np.clip(1 - (dmin / half) ** 2, 0, 1))), final)
    final = np.where(bank, np.minimum(final, lev - BEEK_DEPTH * 0.5 + (dmin - half) * 0.6), final)
    (kx, ky), ka, kb, kang, klev = KOLK
    kc, kr = rd_to_px(kx, ky)
    ang = np.radians(kang)
    u = (cc - kc) * np.cos(ang) - (rr - kr) * np.sin(ang)      # rij omlaag = zuid, dus y-teken omdraaien
    v = (cc - kc) * np.sin(ang) + (rr - kr) * np.cos(ang)
    e = (u / ka) ** 2 + (v / kb) ** 2
    kolk = e <= 1.0
    final = np.where(kolk, np.minimum(final, klev - 1.0 + 1.25 * e), final)   # bodem loopt op naar de kade: gladde waterlijn
    kring = (e > 1.0) & (e <= 1.6) & ~kolk
    final = np.where(kring, klev + 0.3, final)       # kade rondom (de kolk ligt op een helling: aan de lage kant een dam)
    # oever van de kolk gladstrijken: anders trapjes van 1 m (pixelellips + vlakke kade)
    zone = ndimage.binary_dilation(kolk | kring, iterations=3)
    sm = ndimage.gaussian_filter(final, 1.6)
    final = np.where(zone & ~kolk, sm, final)
    final = np.where(kring, np.maximum(final, klev + 0.25), final)   # kade blijft boven het water
    water |= kolk
    seeds.append({"rd": [kx, ky], "name": "molenkolk", "kind": "plas", "level": klev})
    np.save(OUT / "beek_mask.npy", beek & ~kolk)
    water |= beek            # voor landmasker/verspreiding; build_hattem_water.py haalt de beek er weer uit
    # lint: links heen, rechts terug, met peil per punt (RD); iets breder dan de geul zodat de rand onder de oever ligt
    pts = np.array([(x, y) for x, y, _ in BEEK], float)
    tang = np.gradient(pts, axis=0); tang /= np.linalg.norm(tang, axis=1)[:, None]
    nrm = np.stack([-tang[:, 1], tang[:, 0]], 1) * (half + 0.8)
    strip = {"left": (pts + nrm).round(2).tolist(), "right": (pts - nrm).round(2).tolist(),
             "level": [lv for _, _, lv in BEEK], "width_m": BEEK_WIDTH}
    (OUT / "beek.json").write_text(json.dumps(strip, indent=1), encoding="utf-8")
    print(f"  gegraven: Molecatense beek {beek.sum()} m2 (peil {BEEK[0][2]} -> {BEEK[-1][2]}), molenkolk {kolk.sum()} m2")
    (OUT / "water_seeds.json").write_text(json.dumps(seeds, indent=1, ensure_ascii=False), encoding="utf-8")

    OUT.mkdir(parents=True, exist_ok=True)
    q = np.clip(np.round(final * 100.0 / ZSCALE * 128.0 + 32768.0), 0, 65535).astype('<u2')
    Image.fromarray(q, mode='I;16').save(OUT / f"heightmap_{W}x{H}.png")
    q.tofile(OUT / f"heightmap_{W}x{H}.r16")
    np.save(OUT / "water_mask.npy", water)
    meta = {"rd_origin_bottom_left": [X0, Y0], "rd_top_left": [X0, Y1], "width_px": W, "height_px": H,
            "meters_per_px": 1.0, "zscale_cm": ZSCALE, "height_formula": "Z_cm = (v - 32768) / 128 * zscale_cm",
            "unreal_axes": "X = oost, Y = zuid (rij 0 = noord); Z = NAP",
            "min_m": float(final.min()), "max_m": float(final.max()),
            "removed": ["Apeldoorns Kanaal (1829) + dijken", "jachthaven", "nevengeul Scheller/Oldeneler (RvdR)",
                        "kleiput uiterwaard midden", "tuinvijver binnen de muur"],
            "dug_1535": [ch[0] for ch in CHANNELS],
            "water_kept": [n for _, _, n in KEEP_WATER]}
    (OUT / "heightmap.json").write_text(json.dumps(meta, indent=2), encoding='utf-8')

    # voorbeeld
    gy, gx = np.gradient(final)
    shade = np.clip((-gx * 0.7 + gy * 0.7) / np.sqrt(gx**2 + gy**2 + 1) * 0.6 + 0.6, 0, 1)
    h = np.clip(final / 30.0, 0, 1)
    rgb = np.stack([0.35 + 0.6 * h, 0.55 + 0.25 * h, 0.35 + 0.1 * h], -1) * shade[..., None]
    rgb[water] = rgb[water] * 0.4 + np.array([0.1, 0.2, 0.5])
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype('u1')).save(OUT / "preview.png")
    print(f"Klaar: {final.min():.1f} .. {final.max():.1f} m, water {water.sum()} m2 -> {OUT}")


if __name__ == "__main__":
    main()
