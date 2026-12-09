"""Opstelling van de Markt van Hattem (1535): kramen en hun waren. Gedeeld door setup_hattem_market.py (plaatst de
kramen) en setup_npcs.py (kramers achter hun kraam, kopers ervoor). Geen `unreal`-import: ook buiten Unreal te gebruiken.
Afmetingen van de modellen uit Tools/Blender/generators/market_1535.py."""
import math

# Kramen: (asset, RD x, RD y, RD-hoek). Klantkant = lokale -Y van het model; RD-hoek 90 = klant aan de oostkant
# (west-rij, rug naar de huizen), -90 = klant aan de westkant (oost-rij). Lengte van de kraam ligt dan noord-zuid.
# Tafelhoogte per model (market_1535.py): A 0,88, B 0,86, C 0,87, Open 0,86, Schragentafel 0,85.
TABLE_H = {"Kraam_A": 0.88, "Kraam_B": 0.86, "Kraam_C": 0.87, "Kraam_Open": 0.86, "Schragentafel": 0.85, "Kraam_Haken": 0.85, "Kraam_Touw": 0.85}

# Waren per kraam: (asset, lokaal x, lokaal y, lokale draaiing, "tafel" | "grond" | hoogte in m)
# lokaal: +X langs de tafel, -Y = klantkant. Assets zonder pad-voorvoegsel zijn SM_Markt_*, "Prop_*" = SM_Prop_*.
GROENTE = [("Mand_Groente", -0.75, 0.05, 20, "tafel"), ("Mand_Groente", 0.35, -0.05, -35, "tafel"),
           ("Mand_Leeg", 1.0, 0.15, 0, "tafel"), ("Mand_Groente", 1.1, -0.95, 10, "grond"),
           ("Prop_Zak", -0.6, 0.95, 15, "grond"), ("Prop_Zak", -0.05, 1.0, -20, "grond")]
BROOD = [("Mand_Brood", -0.7, 0.0, 0, "tafel"), ("Mand_Brood", 0.15, 0.05, 40, "tafel"),
         ("Mand_Brood", 0.95, -0.05, 75, "tafel"), ("Mand_Leeg", -1.0, 0.9, 0, "grond"), ("Prop_Zak", 0.5, 0.95, 0, "grond")]
KAAS = [("Kaas_Stapel", 0.0, -1.05, 0, "grond"), ("Prop_Kan", -0.55, 0.05, 0, "tafel"), ("Prop_Kom", -0.2, -0.1, 0, "tafel"),
        ("Prop_Kom", 0.3, 0.1, 30, "tafel"), ("Prop_Kuip", 0.7, 0.85, 0, "grond")]
AARDEWERK = [("Aardewerk_Stapel", -0.45, 0.02, 0, "tafel"), ("Prop_Kruik", 0.35, -0.1, 0, "tafel"),
             ("Prop_Kan", 0.62, 0.12, 50, "tafel"), ("Prop_Grape", 0.78, -0.12, 0, "tafel"),
             # op de treden van het rek (y = 0,57 / 0,81 / 1,05 m, hoogte 0,95 / 1,18 / 1,41 m)
             ("Prop_Kruik", -0.75, 0.57, 0, 0.95), ("Prop_Kruik", -0.35, 0.57, 60, 0.95), ("Prop_Kom", 0.1, 0.57, 0, 0.95),
             ("Prop_Kom", 0.5, 0.57, 0, 0.95), ("Prop_Kan", -0.55, 0.81, 0, 1.18), ("Prop_Grape", 0.0, 0.81, 0, 1.18),
             ("Prop_Kan", 0.6, 0.81, 30, 1.18), ("Prop_Kom", -0.3, 1.05, 0, 1.41), ("Prop_Kruik", 0.35, 1.05, 0, 1.41)]
LAKEN = [("Kist_Laken", 0.7, 0.05, 0, "tafel"), ("Mand_Leeg", -0.5, 0.0, 0, "tafel"), ("Prop_Ton", -0.9, 0.95, 0, "grond")]
VIS = [("Visplank", -0.4, 0.0, 0, "tafel"), ("Mand_Leeg", 0.55, 0.05, 0, "tafel"), ("Haringvat", -1.35, -0.15, 0, "grond"), ("Haringvat", 1.4, -0.1, 0, "grond"),
       ("Haringvat", 1.45, 0.45, 0, "grond"), ("Prop_Kuip", -0.4, 0.95, 0, "grond")]

# stap 7a2 (2026-11-20, gebruiker: "diverser"): nieuwe waren
FRUIT = [("Mand_Appels", -0.7, 0.0, 0, "tafel"), ("Mand_Appels", 0.1, 0.05, 40, "tafel"), ("Mand_Groente", 0.8, -0.05, 0, "tafel"),
         ("Mand_Appels", 0.9, 0.95, 0, "grond"), ("Prop_Zak", -0.7, 0.95, 20, "grond")]
PLUIMVEE = [("Mand_Eieren", -0.6, 0.0, 0, "tafel"), ("Mand_Eieren", 0.2, -0.05, 60, "tafel"), ("Kippenkooi", -0.7, -1.05, 0, "grond"),
            ("Kippenkooi", 0.35, -1.1, 30, "grond"), ("Mand_Leeg", 0.9, 0.9, 0, "grond")]
KLOMPEN = [("Klompen", -0.45, 0.0, 0, "tafel"), ("Klompen", 0.55, 0.0, 0, "tafel"), ("Touw", 0.3, 0.95, 0, "grond")]
MANDEN = [("Manden_Stapel", -0.6, 0.0, 0, "tafel"), ("Mand_Leeg", 0.5, 0.0, 0, "tafel"), ("Manden_Stapel", -0.3, -1.0, 90, "grond"),
          ("Mand_Leeg", 0.7, -1.0, 0, "grond")]
KRUIDEN = [("Mand_Groente", -0.5, 0.05, 0, "tafel"), ("Prop_Kom", 0.1, -0.1, 0, "tafel"), ("Prop_Kruik", 0.45, 0.1, 0, "tafel")]
# touwslager (order 002 HQ01 S3): rollen hennep op de tafel, strengen aan de haken (SM_Markt_Kraam_Touw)
TOUWSLAGER = [("Prop_TouwRol", -0.5, -0.02, 0, "tafel"), ("Prop_TouwRol", 0.3, 0.02, 150, "tafel")]
TOUW = [("Touw", -0.45, 0.0, 0, "tafel"), ("Touw", 0.5, 0.0, 70, "tafel"), ("Prop_Ton", 0.9, 0.95, 0, "grond")]

STALLS = [
    # west-rij (x 201 371,8), van noord naar zuid; achter de rij ~5 m vrij tot de gevels
    ("Kraam_A", 201371.8, 498787.0, 90.0, GROENTE),
    ("Kraam_C", 201371.8, 498783.0, 90.0, KAAS),
    ("Kraam_Open", 201371.8, 498779.3, 90.0, AARDEWERK),
    ("Kraam_B", 201371.8, 498774.9, 90.0, LAKEN),
    ("Schragentafel", 201371.8, 498769.6, 90.0, VIS),
    # oost-rij (x 201 389,5), klant aan de westkant; middenpad ~15 m met de put erin
    ("Kraam_B", 201389.5, 498787.5, -90.0, FRUIT),
    ("Kraam_A", 201389.5, 498782.7, -90.0, BROOD),
    ("Kraam_Touw", 201389.5, 498778.6, -90.0, TOUWSLAGER),   # was Kraam_Haken met kruiden; touwslager HQ01
    # stap 7a (2026-11-20): oost-rij naar het zuiden verlengd en een derde rij aan de oostkant (klant aan de westkant,
    # ~4,5 m vrij tot de gevels); het plein was een kale keienvlakte (opnames sessie 36)
    ("Schragentafel", 201389.5, 498774.4, -90.0, KAAS),
    ("Kraam_A", 201389.5, 498769.8, -90.0, VIS),
    ("Kraam_B", 201401.5, 498786.0, -90.0, PLUIMVEE),
    ("Kraam_C", 201401.5, 498781.6, -90.0, BROOD),
    ("Kraam_Open", 201401.5, 498777.3, -90.0, AARDEWERK),
    ("Schragentafel", 201401.5, 498772.9, -90.0, KLOMPEN),
    # zuid-rij voor de kerk (klant aan de noordkant), links en rechts van de waag; ~5 m vrij tot de kerkmuur
    ("Kraam_C", 201372.6, 498751.6, 180.0, KAAS),
    ("Schragentafel", 201377.0, 498751.6, 180.0, MANDEN),
    ("Kraam_B", 201390.2, 498751.4, 180.0, VIS),
    ("Kraam_A", 201394.6, 498751.2, 180.0, BROOD),
    ("Kraam_C", 201399.0, 498751.0, 180.0, TOUW),
]

# --- mensen op de Markt (roadmap "Markt mooier", 2026-11-23) -----------------------------------------------------
# Afmetingen per model (lengte L langs lokaal X, diepte D langs lokaal Y), market_1535.py.
SIZE = {"Kraam_A": (2.6, 0.95), "Kraam_B": (3.0, 1.0), "Kraam_C": (2.0, 0.85), "Kraam_Open": (2.2, 0.9),
        "Schragentafel": (2.0, 0.8), "Kraam_Haken": (2.0, 0.8), "Kraam_Touw": (2.0, 0.8)}

# Kramers: (naam, uiterlijk, index in STALLS, lokale plek (x, y)). Achter de tafel (y > 0) waar dat kan: A en C hebben
# achterpalen op y = D/2 + 0,14..0,16 en een achterbord, de kramer staat daarachter op ~0,9 m, tussen de grondwaren door.
# Kraam_B (achterkleed op 0,83 m, 33 cm achter de tafel: te krap) en Kraam_Open (rek achter de tafel) -> naast de tafel,
# aan de kant waar de rij ophoudt of de ruimte het grootst is.
VENDORS = [
    ("Marktvrouw", "Ada", 5, (-1.95, -0.1)),     # oost-rij noord, fruit (Kraam_B): noordkant, einde van de rij
    ("Groenteboerin", "Ada", 0, (0.6, 0.95)),    # west-rij noord, groente (Kraam_A); zakken op x -0,6 / -0,05
    ("Kaasboer", "Taro", 1, (-0.3, 0.9)),        # west-rij, kaas (Kraam_C); kuip op x 0,7
    ("Pottenbakker", "Taro", 2, (-1.55, -0.05)), # west-rij, aardewerk (Kraam_Open, rek erachter): zuidkant
    ("Visvrouw", "Ada", 4, (0.35, 0.85)),        # west-rij zuid, vis (schragentafel); kuip op x -0,4
    ("Bakker", "Taro", 6, (-0.2, 0.95)),         # oost-rij, brood (Kraam_A); mand -1,0 / zak 0,5
    ("Eierboerin", "Ada", 10, (-1.95, -0.1)),    # derde rij noord, pluimvee (Kraam_B): noordkant, einde van de rij
]
# Kopers staan 0,6 m voor de tafel. Lokale x per kraam (twee plekken); kraam weg = geen kopers (waren op de grond ervoor).
_CUST_X = {1: (-0.75, 0.75), 8: (-0.75, 0.75), 14: (-0.75, 0.75),     # kaas: stapel kazen midden voor de tafel
           0: (-0.5, 0.3),                                            # groente: mand op de grond rechtsvoor
           10: None, 15: None}                                         # kippenkooien / manden voor de tafel


def rel(cx, cy, ang_deg, lx, ly):
    """Lokaal punt van een kraam (lx langs de tafel, ly naar achteren) naar RD-meters."""
    a = math.radians(ang_deg)
    c, s = math.cos(a), math.sin(a)
    return cx + lx * c - ly * s, cy + lx * s + ly * c


def vendor_spots():
    """[(naam, uiterlijk, plek RD, kijkpunt RD, stallindex)]: kramer en het punt in het gangpad waar hij naar kijkt."""
    out = []
    for name, look, i, (lx, ly) in VENDORS:
        model, cx, cy, ang, _ = STALLS[i]
        out.append((name, look, rel(cx, cy, ang, lx, ly), rel(cx, cy, ang, lx * 0.5, -2.2), i))
    return out


def customer_slots():
    """[(plek RD, kijkpunt RD = midden van het tafelblad voor hem, stallindex)]."""
    out = []
    for i, (model, cx, cy, ang, _) in enumerate(STALLS):
        xs = _CUST_X.get(i, (-0.5, 0.5))
        if xs is None:
            continue
        d = SIZE[model][1]
        for lx in xs:
            out.append((rel(cx, cy, ang, lx, -(d / 2 + 0.6)), rel(cx, cy, ang, lx * 0.7, 0.0), i))
    return out
