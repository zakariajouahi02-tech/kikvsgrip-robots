"""Kik vs Grip : la tournee des Etats americains (« TODAY, KIK PLAYS IN TEXAS! »).

Chaque Etat = un decor dessine avec les briques de pays_decors.py, le drapeau americain
et une bouffe locale. Les Etats sont marques etat_usa=True dans kikgrip.THEMES :
le robot les utilise aux creneaux "creneaux_etats_usa" de robot/config.json.
"""
import pays
import pays_decors as D
import pays_drapeaux
import pays_local
from pays import CLEAR, DAY, DRY, DUSK, GREY, HOT, MIST, NIGHT, SAND, SNOWP, TROP, TURQ, WARM, DEEP, country

# cle : (nom a l'ecran, etiquette dans les textes, bouffe)
ETATS = {
    "new_york": ("NEW YORK", "New York", "PIZZA"),
    "california": ("CALIFORNIA", "California", "AVOCADO"),
    "texas": ("TEXAS", "Texas", "BBQ"),
    "florida": ("FLORIDA", "Florida", "ORANGE"),
    "hawaii": ("HAWAII", "Hawaii", "POKE"),
    "alaska": ("ALASKA", "Alaska", "SALMON"),
    "nevada": ("NEVADA", "Nevada", "BUFFET"),
    "washington": ("WASHINGTON", "Washington", "COFFEE"),
    "colorado": ("COLORADO", "Colorado", "GREEN CHILE"),
    "illinois": ("ILLINOIS", "Illinois", "DEEP DISH"),
    "arizona": ("ARIZONA", "Arizona", "CHIMICHANGA"),
    "louisiana": ("LOUISIANA", "Louisiana", "GUMBO"),
    "tennessee": ("TENNESSEE", "Tennessee", "HOT CHICKEN"),
    "pennsylvania": ("PENNSYLVANIA", "Pennsylvania", "CHEESESTEAK"),
    "michigan": ("MICHIGAN", "Michigan", "CONEY DOG"),
    "ohio": ("OHIO", "Ohio", "BUCKEYES"),
    "massachusetts": ("MASSACHUSETTS", "Massachusetts", "CHOWDER"),
    "oregon": ("OREGON", "Oregon", "HAZELNUT"),
    "utah": ("UTAH", "Utah", "FRY SAUCE"),
    "minnesota": ("MINNESOTA", "Minnesota", "HOTDISH"),
    "missouri": ("MISSOURI", "Missouri", "BBQ RIBS"),
    "north_carolina": ("NORTH CAROLINA", "North Carolina", "HUSHPUPPIES"),
    "wisconsin": ("WISCONSIN", "Wisconsin", "CHEESE CURDS"),
    "maine": ("MAINE", "Maine", "LOBSTER ROLL"),
}


def _etat(key, sky, **kw):
    name, label, _ = ETATS[key]
    return country(key, name, sky, label=label, **kw)


@_etat("new_york", ((110, 170, 240), (236, 226, 226)))
def _(s, rng, img, k):
    D.skyline(s, rng, 300, 1090, [(110, 120, 140), (92, 102, 122), (130, 138, 156)], hmin=170, hmax=380, base=812)
    D.twin_towers(s, 820, base=812, h=470, col=(176, 186, 204), shade=(132, 142, 162))
    D.sea(s, rng, 812, (46, 104, 156))
    D.liberty(s, 150, base=840, sc=1.0)


@_etat("california", DUSK)
def _(s, rng, img, k):
    D.sun(s, 540, 700, 110, (255, 196, 110), glow=(255, 220, 160))
    D.sea(s, rng, 770, (60, 90, 160), glint=(255, 200, 140))
    s.rect((-10, 828, 1090, 864), fill=(240, 214, 170))
    for (x, h, lean) in ((60, 330, 0.18), (170, 270, 0.10), (900, 300, -0.12), (1010, 350, -0.2)):
        D.palm(s, x, h=h, lean=lean)


@_etat("texas", HOT, pitch=DRY)
def _(s, rng, img, k):
    D.sun(s, 190, 590, 70, (255, 226, 130), glow=(255, 238, 180))
    D.flat_mountain(s, 520, 1100, 690, (196, 120, 80), shade=(168, 98, 64))
    D.flat_mountain(s, -20, 300, 740, (206, 134, 90), shade=(176, 108, 72))
    for (x, h) in ((90, 200), (380, 160), (700, 230), (990, 180)):
        D.cactus(s, x, h=h)


@_etat("florida", TROP)
def _(s, rng, img, k):
    D.clouds(s, [(300, 560, 0.7), (820, 610, 0.5)])
    D.sea(s, rng, 790, TURQ)
    s.rect((-10, 826, 1090, 864), fill=(246, 232, 196))
    D.lighthouse(s, 860, base=830, h=250)
    for (x, h, lean) in ((70, 300, 0.22), (200, 250, 0.12), (1010, 280, -0.2)):
        D.palm(s, x, h=h, lean=lean)


@_etat("hawaii", TROP, pitch=DEEP)
def _(s, rng, img, k):
    D.volcano(s, 640, 560, 330, col=(84, 96, 80), shade=(66, 76, 64), lava=(255, 120, 40))
    D.sea(s, rng, 800, TURQ)
    s.rect((-10, 836, 1090, 864), fill=(240, 226, 190))
    D.palm(s, 90, h=300, lean=0.25)
    D.palm(s, 990, h=270, lean=-0.25)
    D.boat(s, 300, 820, sc=0.8, hull=(200, 90, 60), sail=None)


@_etat("alaska", NIGHT, pitch=SNOWP, weather="snow", hat="tuque", lines=(84, 146, 214))
def _(s, rng, img, k):
    D.stars(s, rng, 70)
    D.aurora(img, k)
    D.mtn(s, 300, 520, 340, (50, 70, 100), (36, 54, 82), snow=(225, 238, 250))
    D.mtn(s, 880, 580, 280, (56, 76, 106), (40, 58, 88), snow=(225, 238, 250))
    for x in (60, 140, 960, 1040):
        D.pine(s, x, h=rng.uniform(150, 200), col=(30, 80, 70))


@_etat("nevada", NIGHT, pitch=DRY)
def _(s, rng, img, k):
    D.stars(s, rng, 60)
    D.dunes(s, [(170, 120, 90), (150, 104, 78)], y=800)
    D.skyline(s, rng, 200, 900, [(70, 50, 110), (90, 40, 120), (50, 60, 120)], hmin=150, hmax=330, base=812,
              win=(255, 210, 90))
    D.needle_tower(s, 820, base=812, h=420, col=(200, 120, 220), shade=(150, 80, 170))
    D.cactus(s, 90, h=170)


@_etat("washington", GREY, pitch=DEEP, weather="rain")
def _(s, rng, img, k):
    D.mtn(s, 300, 560, 320, (120, 130, 150), (100, 110, 130), snow=(245, 248, 252))
    D.skyline(s, rng, 420, 1000, [(110, 120, 136), (96, 106, 122)], hmin=90, hmax=200, base=812)
    D.needle_tower(s, 760, base=812, h=450, col=(210, 214, 222), shade=(160, 166, 178))
    for x in (40, 120, 1030):
        D.pine(s, x, h=rng.uniform(160, 210), col=(34, 86, 62))


@_etat("colorado", CLEAR)
def _(s, rng, img, k):
    D.mtn(s, 250, 500, 330, (96, 110, 140), (76, 90, 120), snow=(250, 252, 255))
    D.mtn(s, 820, 540, 310, (104, 118, 146), (84, 98, 126), snow=(250, 252, 255))
    D.hills(s, (70, 130, 80), 800, amp=16)
    for x in (40, 130, 210, 900, 990, 1060):
        D.pine(s, x, h=rng.uniform(130, 190))
    D.cabin(s, 560, base=826, sc=0.7, wall=(140, 90, 60))


@_etat("illinois", DAY)
def _(s, rng, img, k):
    D.clouds(s, [(260, 540, 0.6), (880, 590, 0.5)])
    D.skyline(s, rng, -10, 1090, [(70, 76, 92), (96, 104, 120), (124, 130, 146)], hmin=150, hmax=360, base=812,
              tops=False)
    D.twin_towers(s, 300, base=812, h=500, col=(40, 44, 54), shade=(26, 28, 36))
    D.sea(s, rng, 812, (60, 120, 170))


@_etat("arizona", WARM, pitch=SAND, weather="sand", lines=(255, 252, 240))
def _(s, rng, img, k):
    D.sun(s, 860, 590, 70, (255, 236, 160))
    D.ridge(s, rng, (196, 104, 70), 700, amp=50, n=6, jag=0.2)
    D.flat_mountain(s, -20, 520, 730, (210, 120, 80), shade=(178, 96, 62))
    for (x, h) in ((110, 240), (640, 190), (980, 260)):
        D.cactus(s, x, h=h)


@_etat("louisiana", MIST, pitch=DEEP)
def _(s, rng, img, k):
    D.houses(s, rng, -10, 700, [(240, 180, 190), (170, 210, 200), (250, 220, 150), (200, 190, 230)], hmin=110,
             hmax=170, roof="flat", wmin=80, wmax=110)
    D.sea(s, rng, 820, (100, 130, 110))
    D.round_tree(s, 860, h=230, col=(70, 110, 70))
    D.round_tree(s, 1010, h=190, col=(80, 120, 76))
    D.boat(s, 700, 840, sc=0.9, hull=(240, 240, 236), sail=None)


@_etat("tennessee", DAY)
def _(s, rng, img, k):
    D.hills(s, (80, 140, 96), 740, amp=40)
    D.hills(s, (70, 126, 84), 790, amp=26, ph=1.7)
    D.houses(s, rng, 300, 800, [(170, 90, 70), (196, 120, 90), (150, 80, 66)], hmin=80, hmax=140, roof="flat",
             wmin=70, wmax=100)
    for x in (100, 200, 930, 1030):
        D.round_tree(s, x, h=rng.uniform(120, 170))


@_etat("pennsylvania", DAY)
def _(s, rng, img, k):
    D.skyline(s, rng, 560, 1090, [(120, 130, 150), (104, 114, 134)], hmin=150, hmax=320, base=812)
    D.clock_tower(s, 330, base=830, h=330, col=(176, 80, 60), roof=(240, 240, 236))
    D.houses(s, rng, -10, 260, [(176, 86, 66), (160, 76, 60)], hmin=80, hmax=120, roof="flat", wmin=60, wmax=80,
             base=830)
    for x in (520, 600):
        D.round_tree(s, x, h=130)


@_etat("michigan", CLEAR)
def _(s, rng, img, k):
    D.clouds(s, [(280, 560, 0.6), (860, 600, 0.5)])
    D.sea(s, rng, 790, (60, 120, 180))
    s.rect((-10, 830, 1090, 864), fill=(226, 214, 180))
    D.lighthouse(s, 840, base=834, h=240, c2=(200, 40, 40))
    for x in (40, 120, 200):
        D.pine(s, x, h=rng.uniform(150, 200))


@_etat("ohio", DAY)
def _(s, rng, img, k):
    D.hills(s, (110, 160, 90), 760, amp=30)
    D.field(s, 800, [(200, 180, 90), (150, 170, 80)], rng=rng)
    D.houses(s, rng, 380, 700, [(176, 50, 40), (240, 236, 226)], hmin=80, hmax=120, roof="gable", wmin=90,
             wmax=120)
    for x in (90, 190, 880, 990):
        D.round_tree(s, x, h=rng.uniform(130, 180))


@_etat("massachusetts", DAY)
def _(s, rng, img, k):
    D.skyline(s, rng, 420, 1090, [(120, 130, 150), (98, 108, 128), (140, 146, 160)], hmin=140, hmax=330, base=812)
    D.clock_tower(s, 250, base=812, h=320, col=(170, 80, 60), roof=(60, 110, 90))
    D.sea(s, rng, 812, (50, 100, 150))
    D.boat(s, 700, 832, sc=0.8, hull=(240, 240, 236), sail=True)


@_etat("oregon", GREY, pitch=DEEP, weather="rain")
def _(s, rng, img, k):
    D.mtn(s, 640, 520, 330, (110, 120, 140), (90, 100, 120), snow=(248, 250, 255))
    for x in range(-20, 1120, 70):
        D.pine(s, x, h=rng.uniform(140, 230), col=(28, 76, 56))


@_etat("utah", WARM, pitch=DRY)
def _(s, rng, img, k):
    D.sun(s, 860, 580, 70, (255, 232, 150))
    D.flat_mountain(s, -20, 420, 690, (200, 100, 60), shade=(170, 80, 48))
    D.flat_mountain(s, 620, 1100, 720, (210, 112, 70), shade=(180, 90, 56))
    # arche de pierre
    s.ell((420, 640, 640, 860), fill=(190, 94, 58))
    s.ell((470, 690, 590, 880), fill=(255, 214, 160))
    s.rect((400, 812, 660, 870), fill=(196, 150, 100))


@_etat("minnesota", NIGHT, pitch=SNOWP, weather="snow", hat="tuque", lines=(84, 146, 214))
def _(s, rng, img, k):
    D.stars(s, rng, 60)
    D.aurora(img, k)
    D.sea(s, rng, 790, (40, 70, 110))
    D.cabin(s, 520, base=830, sc=0.7)
    for x in (60, 150, 900, 1000):
        D.pine(s, x, h=rng.uniform(150, 210), col=(30, 80, 70))


@_etat("missouri", CLEAR)
def _(s, rng, img, k):
    D.skyline(s, rng, -10, 1090, [(120, 126, 140), (100, 108, 124)], hmin=90, hmax=220, base=812)
    # arche de Saint-Louis
    cx, base, hw, h = 540, 812, 230, 420
    pts = [(cx + hw * (i / 40.0 * 2 - 1), base - h * (1 - (i / 40.0 * 2 - 1) ** 2)) for i in range(41)]
    s.line(pts, fill=(205, 212, 222), width=26)
    s.line(pts, fill=(236, 240, 246), width=8)
    D.sea(s, rng, 824, (90, 110, 100))


@_etat("north_carolina", TROP)
def _(s, rng, img, k):
    D.clouds(s, [(300, 560, 0.6), (820, 600, 0.5)])
    D.sea(s, rng, 790, (40, 110, 160))
    D.dunes(s, [(236, 218, 176), (222, 202, 160)], y=820)
    D.lighthouse(s, 780, base=836, h=280, c1=(245, 245, 245), c2=(30, 30, 34))


@_etat("wisconsin", DAY)
def _(s, rng, img, k):
    D.hills(s, (100, 156, 90), 750, amp=34)
    D.field(s, 800, [(120, 170, 80), (100, 150, 70)], rng=rng)
    D.houses(s, rng, 300, 600, [(176, 40, 36)], hmin=110, hmax=140, roof="gable", wmin=150, wmax=180)
    for x in (100, 820, 930, 1030):
        D.round_tree(s, x, h=rng.uniform(130, 180))


@_etat("maine", MIST, pitch=DEEP)
def _(s, rng, img, k):
    D.sea(s, rng, 780, (60, 100, 130))
    D.ridge(s, rng, (110, 110, 116), 820, amp=20, n=8, jag=0.6)
    D.lighthouse(s, 820, base=830, h=230)
    for x in (40, 120, 200, 280):
        D.pine(s, x, h=rng.uniform(160, 220), col=(30, 78, 60))


# Fuseau de chaque Etat : "est" (heure de l'Est et du Centre) ou "ouest" (Rocheuses, Pacifique, Alaska, Hawai).
# Le robot YouTube publie chaque Etat dans le creneau de soiree de son fuseau.
ZONES = {
    "new_york": "est", "florida": "est", "pennsylvania": "est", "michigan": "est", "ohio": "est",
    "massachusetts": "est", "north_carolina": "est", "maine": "est",
    "texas": "est", "illinois": "est", "louisiana": "est", "tennessee": "est", "minnesota": "est",
    "missouri": "est", "wisconsin": "est",
    "colorado": "ouest", "utah": "ouest", "arizona": "ouest", "california": "ouest", "nevada": "ouest",
    "washington": "ouest", "oregon": "ouest", "alaska": "ouest", "hawaii": "ouest",
}

for _k, (_n, _l, _food) in ETATS.items():
    pays.COUNTRIES[_k]["etat_usa"] = True
    pays.COUNTRIES[_k]["zone"] = ZONES.get(_k, "est")
    pays_drapeaux.FLAGS[_k] = pays_drapeaux.FLAGS["usa"]
    pays_local.LOCAL[_k] = _food
    pays_local.ISO[_k] = "US"
