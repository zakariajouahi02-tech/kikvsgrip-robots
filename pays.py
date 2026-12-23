"""Kik vs Grip : 113 pays de plus (decor + drapeau), branches dans kikgrip.THEMES.

Chaque pays = un nom, un ciel, une pelouse, une meteo et une petite scene dessinee
avec les briques de pays_decors.py. Les drapeaux sont dans pays_drapeaux.py.
"""
import math

import pays_decors as D
import pays_drapeaux

GREEN = ((92, 180, 76), (80, 164, 66))
DRY = ((150, 176, 80), (136, 162, 70))
SAND = ((228, 194, 124), (216, 180, 108))
SNOWP = ((216, 239, 251), (200, 228, 246))
DEEP = ((62, 150, 70), (52, 136, 60))

DAY = ((90, 170, 250), (205, 235, 255))
CLEAR = ((70, 150, 245), (190, 228, 255))
WARM = ((255, 160, 90), (255, 225, 160))
HOT = ((80, 160, 245), (255, 220, 160))
GREY = ((130, 140, 156), (200, 208, 218))
NIGHT = ((8, 14, 40), (30, 50, 92))
PINK = ((255, 170, 180), (255, 228, 205))
TROP = ((40, 170, 240), (190, 240, 255))
DUSK = ((120, 90, 170), (255, 170, 120))
MIST = ((170, 200, 210), (225, 238, 236))

SEA = (40, 130, 200)
TURQ = (40, 190, 200)
WHITE = (250, 250, 250)

COUNTRIES = {}


def country(key, name, sky, pitch=GREEN, weather=None, hat=None, label=None, lines=(245, 250, 245)):
    def deco(fn):
        COUNTRIES[key] = dict(name=name, sky=sky, pitch=pitch, lines=lines, lm=fn, weather=weather, proc=True,
                              label=label or name.title(), **({"hat_grip": hat} if hat else {}))
        return fn
    return deco


# ================================================================== EUROPE
@country("italy", "ITALY", ((110, 175, 250), (255, 226, 190)))
def _(s, rng, img, k):
    D.sun(s, 200, 600, 60, (255, 226, 130))
    D.hills(s, (140, 170, 96), 790, amp=28)
    D.hills(s, (118, 152, 82), 822, amp=18, ph=1.4)
    for x in (70, 125, 180, 960, 1015):
        D.cypress(s, x, h=rng.uniform(170, 230))
    D.leaning_tower(s, 800, h=340)


@country("spain", "SPAIN", HOT)
def _(s, rng, img, k):
    D.sun(s, 170, 580, 80, (255, 220, 110), glow=(255, 236, 170))
    D.houses(s, rng, -10, 560, [(245, 236, 214), (236, 214, 170), (250, 246, 236)], hmin=50, hmax=110,
             roof="gable", roof_col=(196, 96, 60))
    D.spires(s, 820, h=400)
    for x in (600, 1040):
        D.palm(s, x, h=220, lean=0.15 if x < 900 else -0.2)


@country("germany", "GERMANY", ((140, 180, 230), (220, 230, 242)))
def _(s, rng, img, k):
    D.clouds(s, [(200, 560, 0.9), (880, 520, 0.7)])
    D.skyline(s, rng, -10, 1090, [(150, 150, 165), (170, 168, 180), (130, 132, 150)], hmin=60, hmax=150,
              win=(250, 236, 190))
    D.tv_tower(s, 150, h=380, col=(220, 220, 228), pod=(200, 200, 210))
    D.gate_columns(s, 760, w=330, h=150)


@country("netherlands", "NETHERLANDS", ((150, 190, 240), (228, 238, 248)))
def _(s, rng, img, k):
    D.clouds(s, [(520, 540, 0.8), (900, 600, 0.6)])
    D.field(s, 800, [(230, 50, 60), (250, 210, 50), (240, 120, 170), (230, 50, 60)])
    D.windmill(s, 170, base=810, h=280, ang=15)
    D.windmill(s, 880, base=805, h=240, ang=40, body=(140, 100, 70))


@country("belgium", "BELGIUM", ((150, 175, 215), (220, 228, 238)), weather="rain")
def _(s, rng, img, k):
    D.houses(s, rng, -10, 600, [(200, 160, 90), (176, 120, 80), (210, 190, 140)], hmin=110, hmax=170, roof="step",
             wmin=70, wmax=90)
    D.atomium(s, 840, sc=1.05)


@country("portugal", "PORTUGAL", ((100, 170, 250), (255, 232, 196)))
def _(s, rng, img, k):
    D.hills(s, (196, 170, 130), 740, amp=30)
    D.houses(s, rng, -10, 520, [(250, 210, 120), (240, 160, 140), (250, 246, 236), (150, 200, 230)], hmin=50,
             hmax=90, roof="gable", roof_col=(210, 110, 60), base=800, wmin=50, wmax=70)
    D.sea(s, rng, 800, SEA)
    D.sea_fort(s, 900, base=840, sc=1.6)


@country("switzerland", "SWITZERLAND", CLEAR)
def _(s, rng, img, k):
    D.mtn(s, 300, 600, 300, (140, 150, 170), (115, 125, 148), snow=(250, 252, 255))
    D.mtn(s, 820, 470, 230, (150, 158, 178), (120, 128, 150), snow=(250, 252, 255), skew=0.15)
    D.hills(s, (110, 180, 90), 815, amp=20)
    D.chalet(s, 160, base=850)
    for x in (300, 960, 1040):
        D.pine(s, x, h=140)


@country("austria", "AUSTRIA", DAY)
def _(s, rng, img, k):
    D.mtn(s, 220, 560, 330, (120, 140, 120), (100, 120, 104), snow=(248, 250, 252))
    D.mtn(s, 900, 520, 300, (130, 148, 128), (108, 126, 110), snow=(248, 250, 252))
    D.sea(s, rng, 820, (70, 150, 180))
    D.church_onion(s, 900, base=826, w=150, h=150, domes=((0, 1.4),), domec=(70, 80, 70))
    D.houses(s, rng, 60, 330, [(250, 240, 220), (240, 220, 190)], hmin=50, hmax=80, base=826, roof_col=(110, 90, 80))


@country("sweden", "SWEDEN", ((120, 180, 240), (220, 238, 250)))
def _(s, rng, img, k):
    D.ridge(s, rng, (60, 110, 80), 760, amp=40, n=12, jag=0.3)
    D.sea(s, rng, 820, (60, 120, 170))
    D.cabin(s, 180, base=826)
    D.cabin(s, 900, base=826, sc=0.8)
    for x in (40, 330, 1050):
        D.pine(s, x, h=170, base=826)


@country("norway", "NORWAY", NIGHT, pitch=SNOWP, weather="snow", hat="viking", lines=(84, 146, 214))
def _(s, rng, img, k):
    D.stars(s, rng, 70)
    D.aurora(img, k)
    D.mtn(s, 120, 560, 280, (40, 60, 90), (30, 46, 72), snow=(220, 235, 250))
    D.mtn(s, 960, 520, 260, (44, 64, 96), (32, 50, 78), snow=(220, 235, 250))
    D.sea(s, rng, 820, (30, 60, 100), glint=(120, 200, 180))
    D.cabin(s, 520, base=826, sc=0.7)


@country("denmark", "DENMARK", DAY)
def _(s, rng, img, k):
    D.houses(s, rng, -10, 1090, [(240, 170, 60), (220, 70, 60), (90, 150, 200), (250, 220, 120), (120, 180, 140)],
             hmin=90, hmax=140, roof="gable", roof_col=(130, 70, 50), base=812, wmin=55, wmax=75, gap=0)
    D.sea(s, rng, 812, (50, 110, 160))
    D.boat(s, 160, 852, sc=0.9, sail=True)
    D.boat(s, 960, 856, sc=0.8, hull=(40, 80, 130), sail=True)


@country("finland", "FINLAND", ((170, 200, 230), (236, 244, 252)), pitch=SNOWP, weather="snow",
         lines=(84, 146, 214))
def _(s, rng, img, k):
    D.hills(s, (240, 246, 252), 790, amp=16)
    x = -20
    while x < 1100:
        D.pine(s, x + rng.uniform(-10, 10), h=rng.uniform(120, 200), col=(40, 90, 80), base=832)
        x += rng.uniform(50, 80)
    D.cabin(s, 540, base=840, sc=0.6, wall=(180, 60, 40))


@country("iceland", "ICELAND", ((110, 130, 160), (210, 215, 225)), hat="viking")
def _(s, rng, img, k):
    D.volcano(s, 820, 560, 300, col=(80, 76, 80), shade=(60, 58, 64), lava=(255, 120, 40))
    D.mtn(s, 160, 610, 260, (90, 110, 100), (70, 90, 82), snow=(240, 245, 250))
    D.hills(s, (70, 110, 80), 830, amp=12)
    D.waterfall(s, 220, 690, 30, 140)


@country("ireland", "IRELAND", GREY, pitch=DEEP, weather="rain")
def _(s, rng, img, k):
    D.hills(s, (80, 150, 80), 770, amp=34)
    D.hills(s, (60, 130, 66), 815, amp=20, ph=2.0)
    D.castle(s, 830, base=830, w=200, h=110, wall=(150, 150, 140), roof=(150, 150, 140), flag=(22, 155, 98))
    for (x, sc) in ((50, 1.4), (130, 1.2)):
        D.sheep(s, x, base=856, sc=sc)


@country("scotland", "SCOTLAND", GREY, weather="rain")
def _(s, rng, img, k):
    D.mtn(s, 200, 580, 320, (120, 100, 110), (100, 84, 96))
    D.mtn(s, 700, 620, 280, (110, 96, 106), (92, 80, 92))
    D.sea(s, rng, 820, (70, 100, 130))
    D.castle(s, 880, base=828, w=220, h=120, wall=(160, 150, 140), roof=(90, 90, 100), flag=(0, 94, 184))


@country("poland", "POLAND", DAY)
def _(s, rng, img, k):
    D.clouds(s, [(300, 560, 0.8)])
    D.houses(s, rng, -10, 1090, [(240, 200, 120), (230, 150, 120), (180, 210, 200), (250, 230, 190)], hmin=110,
             hmax=150, roof="flat", wmin=60, wmax=85, gap=0)
    D.gothic(s, 840, w=150, h=190, col=(176, 90, 70), roof=(60, 80, 70), spires=2, spire_h=280)


@country("ukraine", "UKRAINE", ((80, 150, 240), (210, 230, 250)))
def _(s, rng, img, k):
    D.field(s, 780, [(250, 214, 60), (240, 200, 40)])
    D.sunflowers(s, rng, 790)
    D.church_onion(s, 820, base=800, w=200, h=120, wall=(130, 180, 220), domes=((-60, 0.7), (0, 1.0), (60, 0.7)),
                   domec=(240, 196, 60))


@country("czechia", "CZECHIA", ((120, 170, 230), (230, 220, 210)))
def _(s, rng, img, k):
    D.hills(s, (120, 160, 100), 760, amp=20)
    D.castle(s, 200, base=780, w=260, h=90, wall=(230, 220, 200), roof=(80, 110, 90), flag=(215, 20, 26))
    D.gothic(s, 820, base=790, w=140, h=150, col=(120, 110, 110), roof=(70, 70, 80), spire_h=240)
    D.houses(s, rng, -10, 1090, [(245, 230, 200), (240, 210, 170)], hmin=40, hmax=70, roof_col=(196, 80, 50))


@country("croatia", "CROATIA", TROP)
def _(s, rng, img, k):
    D.sea(s, rng, 800, (30, 140, 200))
    D.walls(s, 520, 1090, 740, (226, 210, 180), base=820)
    D.houses(s, rng, 540, 1090, [(240, 228, 200), (230, 210, 180)], hmin=30, hmax=60, roof_col=(210, 100, 50),
             base=742, win=None, wmin=40, wmax=60)
    D.tower(s, 940, 560, 90, (226, 210, 180), base=820, win=(120, 90, 60))
    D.tower(s, 560, 600, 80, (226, 210, 180), roof=(210, 100, 50), base=820, win=(120, 90, 60))
    D.boat(s, 200, 850, sc=0.9, sail=True)


@country("greece", "GREECE", TROP)
def _(s, rng, img, k):
    D.sea(s, rng, 760, (20, 110, 200))
    D.white_village(s, rng, 470, 1080, 690)
    D.white_village(s, rng, -10, 260, 730)
    D.boat(s, 340, 840, sc=0.8, hull=(250, 250, 250), sail=True)


@country("turkey", "TURKEY", ((110, 160, 230), (250, 214, 190)))
def _(s, rng, img, k):
    D.sea(s, rng, 820, (40, 110, 170))
    D.mosque(s, 700, base=830, sc=1.45, wall=(214, 206, 196), domec=(130, 140, 160))
    D.tower(s, 120, 560, 80, (200, 190, 176), roof=(90, 100, 120), base=830, win=(90, 80, 70))
    for (x, y) in ((260, 600), (300, 630), (480, 560)):
        s.line([(x - 14, y), (x, y - 8), (x + 14, y)], fill=(250, 250, 250), width=4)


@country("hungary", "HUNGARY", ((130, 170, 230), (250, 220, 200)))
def _(s, rng, img, k):
    D.sea(s, rng, 815, (70, 120, 160))
    D.parliament(s, 640, base=820, sc=1.5)
    D.hills(s, (110, 150, 100), 820, amp=10, x0=-30, x1=200)


@country("romania", "ROMANIA", DAY)
def _(s, rng, img, k):
    D.mtn(s, 150, 600, 300, (70, 110, 80), (56, 92, 66))
    D.mtn(s, 950, 580, 280, (76, 116, 84), (60, 98, 70))
    D.citadel(s, 760, sc=0.9, col=(120, 110, 100), hill=(90, 130, 80))
    D.tower(s, 720, 520, 60, (230, 225, 210), roof=(170, 70, 50), base=640, win=(80, 60, 50))
    D.tower(s, 800, 560, 50, (230, 225, 210), roof=(170, 70, 50), base=640, win=(80, 60, 50))
    for x in (40, 320, 1050):
        D.pine(s, x, h=160)


@country("bulgaria", "BULGARIA", DAY)
def _(s, rng, img, k):
    D.mtn(s, 250, 600, 320, (110, 130, 140), (90, 110, 122), snow=(245, 248, 252))
    D.church_onion(s, 800, w=220, h=110, wall=(220, 214, 200), domes=((-70, 0.6), (0, 1.0), (70, 0.6)),
                   domec=(90, 150, 110))
    for x in (40, 450):
        D.round_tree(s, x, h=130)


@country("serbia", "SERBIA", ((120, 170, 230), (240, 224, 200)))
def _(s, rng, img, k):
    D.sea(s, rng, 820, (80, 130, 140))
    D.hills(s, (100, 150, 90), 760, amp=20, x0=400, x1=1110, base=826)
    D.walls(s, 520, 1090, 740, (176, 160, 140), base=826)
    D.tower(s, 940, 560, 90, (176, 160, 140), base=742, win=(90, 70, 60))
    D.basilica(s, 260, base=826, sc=1.2, col=(245, 242, 236), domec=(110, 160, 140))


@country("estonia", "ESTONIA", DAY)
def _(s, rng, img, k):
    D.walls(s, -10, 1090, 760, (200, 190, 170))
    for x in (120, 320, 900):
        D.tower(s, x, 640, 70, (200, 190, 170), roof=(190, 70, 50), roof_h=110, win=(90, 70, 60))
    D.gothic(s, 650, w=110, h=140, col=(220, 216, 206), roof=(60, 90, 80), spires=1, spire_h=330)


@country("latvia", "LATVIA", DAY)
def _(s, rng, img, k):
    D.sea(s, rng, 826, (70, 110, 150))
    D.houses(s, rng, -10, 1090, [(240, 230, 200), (220, 200, 160), (180, 200, 220), (240, 210, 200)], hmin=90,
             hmax=140, roof="gable", roof_col=(150, 80, 60), base=826, wmin=60, wmax=80, gap=0)
    D.gothic(s, 860, base=826, w=120, h=160, col=(180, 100, 80), roof=(50, 90, 80), spires=1, spire_h=380)


@country("lithuania", "LITHUANIA", DAY)
def _(s, rng, img, k):
    D.sea(s, rng, 780, (60, 120, 170))
    D.hills(s, (90, 140, 80), 790, amp=8, x0=560, x1=1110, base=826)
    D.castle(s, 830, base=800, w=240, h=110, wall=(176, 80, 60), roof=(150, 60, 40), flag=(253, 185, 19))
    for x in (60, 160, 260):
        D.pine(s, x, h=150, base=790)


@country("georgia", "GEORGIA", CLEAR)
def _(s, rng, img, k):
    D.mtn(s, 300, 470, 380, (120, 130, 150), (98, 108, 130), snow=(250, 252, 255))
    D.mtn(s, 900, 560, 260, (130, 138, 158), (106, 114, 136), snow=(250, 252, 255))
    D.hills(s, (90, 150, 80), 770, amp=24)
    D.cone_church(s, 900, base=800, sc=1.4, col=(170, 150, 120), roof=(110, 100, 90))


@country("armenia", "ARMENIA", ((110, 170, 240), (240, 225, 205)))
def _(s, rng, img, k):
    D.mtn(s, 300, 500, 360, (170, 150, 140), (150, 130, 124), snow=(250, 250, 252))
    D.mtn(s, 560, 600, 180, (176, 156, 146), (156, 136, 130), snow=(250, 250, 252))
    D.hills(s, (150, 160, 90), 800, amp=16)
    D.cone_church(s, 920, sc=1.5, col=(200, 150, 120), roof=(150, 110, 90))
    for x in (60, 140):
        D.round_tree(s, x, h=120, col=(120, 160, 70))


@country("bosnia", "BOSNIA", DAY)
def _(s, rng, img, k):
    D.hills(s, (90, 140, 80), 720, amp=30)
    D.arch_bridge(s, 380, 700, 720, col=(210, 200, 180), water=(60, 160, 140))
    D.houses(s, rng, -10, 260, [(240, 236, 226), (230, 220, 200)], hmin=60, hmax=90, roof_col=(170, 90, 60),
             base=794)
    D.minaret(s, 900, 794, 220, (240, 236, 226), w=22)


@country("north_macedonia", "N. MACEDONIA", ((120, 170, 230), (250, 226, 200)), label="North Macedonia")
def _(s, rng, img, k):
    D.mtn(s, 200, 620, 300, (110, 130, 140), (90, 110, 122))
    D.mtn(s, 900, 640, 260, (116, 136, 146), (96, 116, 128))
    D.sea(s, rng, 800, (40, 120, 180))
    D.hills(s, (150, 130, 100), 790, amp=10, x0=640, x1=1110, base=826)
    D.cone_church(s, 930, base=790, sc=1.2, col=(200, 150, 110), roof=(170, 80, 60))


@country("malta", "MALTA", TROP)
def _(s, rng, img, k):
    D.sea(s, rng, 810, (20, 120, 200))
    D.walls(s, 420, 1090, 730, (230, 200, 140), base=812)
    D.houses(s, rng, 440, 1090, [(236, 210, 160), (226, 196, 146)], hmin=30, hmax=60, roof="flat", base=732,
             win=None, wmin=40, wmax=60)
    D.basilica(s, 760, base=732, sc=0.9, col=(236, 210, 160), domec=(170, 90, 70))
    D.boat(s, 200, 850, sc=0.9, hull=(240, 200, 60), sail=None)


# ================================================================== AMERIQUES
@country("usa", "USA", ((90, 160, 240), (230, 225, 230)), label="USA")
def _(s, rng, img, k):
    D.skyline(s, rng, 380, 1090, [(120, 130, 150), (100, 110, 130), (140, 148, 166)], hmin=140, hmax=330, base=812)
    D.needle_tower(s, 760, base=812, h=430, col=(170, 176, 196), shade=(130, 136, 156))
    D.sea(s, rng, 812, (50, 110, 160))
    D.liberty(s, 170, base=840, sc=1.05)


@country("mexico", "MEXICO", WARM, pitch=DRY, hat="sombrero")
def _(s, rng, img, k):
    D.sun(s, 200, 600, 70, (255, 230, 140))
    D.mtn(s, 900, 680, 240, (200, 140, 110), (176, 120, 96))
    D.step_pyramid(s, 600, w=560, h=330)
    for (x, h) in ((70, 210), (180, 150), (1010, 190)):
        D.cactus(s, x, h=h)


@country("argentina", "ARGENTINA", DAY)
def _(s, rng, img, k):
    D.skyline(s, rng, -10, 1090, [(210, 200, 190), (190, 180, 176), (230, 220, 206)], hmin=90, hmax=200, tops=False)
    D.houses(s, rng, -10, 360, [(240, 80, 70), (250, 210, 60), (60, 140, 200), (80, 170, 110)], hmin=60, hmax=90,
             roof="flat", wmin=55, wmax=75, gap=0)
    D.obelisk(s, 820, h=380)
    D.round_tree(s, 1010, h=150, col=(170, 120, 210))
    D.round_tree(s, 640, h=120, col=(170, 120, 210))


@country("colombia", "COLOMBIA", DAY)
def _(s, rng, img, k):
    D.hills(s, (60, 140, 80), 720, amp=50)
    D.hills(s, (80, 160, 90), 790, amp=30, ph=1.0)
    for x in (120, 210, 960):
        D.palm(s, x, h=360, lean=0.05, leaf=(60, 130, 70), leaf2=(46, 110, 58))
    D.houses(s, rng, 420, 760, [(250, 220, 80), (240, 110, 90), (90, 170, 220), (120, 200, 120)], hmin=60, hmax=90,
             roof="gable", roof_col=(180, 80, 50), wmin=55, wmax=70, gap=0)


@country("chile", "CHILE", CLEAR)
def _(s, rng, img, k):
    D.mtn(s, 300, 520, 360, (120, 120, 140), (100, 100, 122), snow=(250, 252, 255))
    D.mtn(s, 850, 560, 300, (126, 126, 146), (104, 104, 126), snow=(250, 252, 255))
    D.hills(s, (110, 160, 90), 820, amp=10)
    for (x, sc) in ((120, 1.0), (240, 0.9), (930, 1.0)):
        D.moai(s, x, base=850, sc=sc)


@country("peru", "PERU", MIST)
def _(s, rng, img, k):
    D.mtn(s, 760, 470, 200, (70, 120, 80), (56, 100, 66), skew=0.1)
    D.mtn(s, 300, 600, 320, (90, 130, 100), (74, 110, 84))
    D.terraces(s, 300, 1000, 720, [(110, 160, 90), (96, 146, 80)], n=5)
    D.houses(s, rng, 400, 720, [(150, 140, 130), (140, 130, 120)], hmin=30, hmax=50, roof="flat", base=830,
             win=None, wmin=40, wmax=60, gap=10)
    D.llama(s, 120, base=856, sc=1.5)
    D.llama(s, 980, base=858, sc=1.2, col=(170, 120, 80))


@country("uruguay", "URUGUAY", DAY)
def _(s, rng, img, k):
    D.sea(s, rng, 812, (90, 140, 170))
    D.skyline(s, rng, 300, 1090, [(220, 214, 200), (200, 196, 186)], hmin=60, hmax=140, base=812, tops=False)
    D.clock_tower(s, 760, base=812, h=380, col=(210, 196, 170), roof=(100, 110, 100))
    D.palm(s, 120, h=240, lean=0.2)


@country("paraguay", "PARAGUAY", HOT)
def _(s, rng, img, k):
    D.hills(s, (70, 140, 70), 760, amp=30)
    D.sea(s, rng, 820, (110, 140, 120))
    D.church_onion(s, 880, base=826, w=200, h=170, wall=(250, 246, 236), domes=((0, 1.2),), domec=(250, 246, 236))
    for x in (100, 220, 1040):
        D.palm(s, x, h=250, lean=0.12)


@country("bolivia", "BOLIVIA", ((70, 140, 230), (190, 220, 250)))
def _(s, rng, img, k):
    D.mtn(s, 250, 540, 360, (150, 130, 140), (130, 110, 120), snow=(250, 250, 252))
    D.mtn(s, 850, 580, 320, (156, 136, 146), (136, 116, 126), snow=(250, 250, 252))
    s.rect((-10, 790, 1090, 864), fill=(225, 236, 248))
    for _ in range(30):
        x, y = rng.uniform(0, 1080), rng.uniform(796, 860)
        s.line([(x, y), (x + rng.uniform(30, 70), y + rng.uniform(-6, 6))], fill=(200, 215, 230), width=3)
    D.llama(s, 110, base=856, sc=1.4)
    D.llama(s, 970, base=858, sc=1.3)


@country("ecuador", "ECUADOR", MIST)
def _(s, rng, img, k):
    D.volcano(s, 780, 520, 300, col=(110, 110, 120), shade=(90, 90, 100), smoke=False, snow=(250, 250, 255))
    D.hills(s, (120, 160, 80), 800, amp=20)
    D.llama(s, 100, base=856, sc=1.4)
    D.llama(s, 980, base=858, sc=1.2, col=(170, 120, 80))


@country("venezuela", "VENEZUELA", MIST)
def _(s, rng, img, k):
    D.flat_mountain(s, 520, 1100, 520, (140, 100, 90), (120, 86, 78))
    D.waterfall(s, 760, 520, 24, 300)
    D.hills(s, (40, 120, 60), 800, amp=30)
    for x in (80, 200, 330):
        D.palm(s, x, h=220, lean=0.1)


@country("cuba", "CUBA", TROP)
def _(s, rng, img, k):
    D.houses(s, rng, -10, 1090, [(250, 200, 100), (120, 200, 200), (240, 150, 150), (250, 240, 220)], hmin=100,
             hmax=150, roof="flat", wmin=70, wmax=100, gap=0)
    D.palm(s, 70, h=300, lean=0.12)
    D.palm(s, 1010, h=280, lean=-0.15)
    D.car(s, 820, base=860, sc=1.1, col=(220, 70, 90))
    D.car(s, 300, base=860, sc=0.9, col=(80, 170, 200))


@country("jamaica", "JAMAICA", TROP)
def _(s, rng, img, k):
    D.mtn(s, 300, 640, 380, (60, 110, 100), (48, 92, 84))
    D.mtn(s, 860, 660, 320, (66, 116, 106), (52, 98, 90))
    D.sea(s, rng, 800, TURQ)
    s.rect((-10, 836, 1090, 864), fill=(246, 230, 190))
    D.palm(s, 90, h=290, lean=0.25)
    D.palm(s, 990, h=260, lean=-0.25)


@country("costa_rica", "COSTA RICA", MIST, pitch=DEEP, label="Costa Rica")
def _(s, rng, img, k):
    D.volcano(s, 780, 540, 280, col=(70, 110, 80), shade=(56, 92, 66))
    D.hills(s, (40, 120, 60), 780, amp=26)
    D.bush_row(s, rng, 820, (30, 100, 50))
    for x in (100, 260):
        D.palm(s, x, h=240, lean=0.1, leaf=(40, 120, 60))


@country("panama", "PANAMA", TROP)
def _(s, rng, img, k):
    D.skyline(s, rng, 400, 1090, [(170, 190, 210), (140, 160, 186), (200, 210, 226)], hmin=150, hmax=330, base=808)
    D.sea(s, rng, 808, (40, 120, 160))
    D.ship(s, 260, 856, sc=0.9)


@country("honduras", "HONDURAS", MIST, pitch=DEEP)
def _(s, rng, img, k):
    D.hills(s, (40, 110, 60), 740, amp=30)
    D.step_pyramid(s, 860, w=380, h=300, col=(150, 150, 130), shade=(120, 120, 104))
    D.bush_row(s, rng, 830, (40, 110, 50))
    D.palm(s, 120, h=260, lean=0.15)


@country("guatemala", "GUATEMALA", ((120, 170, 230), (230, 230, 220)))
def _(s, rng, img, k):
    D.volcano(s, 250, 590, 280, col=(80, 110, 110), shade=(64, 92, 92), smoke=False)
    D.volcano(s, 560, 640, 220, col=(90, 120, 116), shade=(72, 100, 98), smoke=True)
    D.sea(s, rng, 800, (50, 120, 170))
    D.steep_pyramid(s, 880, base=840, w=200, h=320)


@country("el_salvador", "EL SALVADOR", TROP, label="El Salvador")
def _(s, rng, img, k):
    D.volcano(s, 700, 570, 320, col=(90, 120, 100), shade=(72, 100, 84))
    D.sea(s, rng, 810, (30, 140, 200))
    for i in range(4):
        s.arc((150 + i * 220, 790, 330 + i * 220, 850), 200, 340, fill=(240, 250, 255), width=6)
    D.palm(s, 80, h=260, lean=0.2)
    D.palm(s, 1020, h=230, lean=-0.2)


@country("dominican_rep", "DOMINICAN REP.", TROP, label="Dominican Republic")
def _(s, rng, img, k):
    D.sea(s, rng, 780, TURQ)
    s.rect((-10, 820, 1090, 864), fill=(248, 234, 196))
    for (x, ln) in ((80, 0.3), (180, 0.2), (900, -0.25), (1020, -0.3)):
        D.palm(s, x, h=rng.uniform(240, 320), lean=ln)
    D.boat(s, 540, 806, sc=0.8, hull=(250, 250, 250), sail=True)


@country("haiti", "HAITI", TROP)
def _(s, rng, img, k):
    D.citadel(s, 780, sc=1.0, col=(140, 120, 100), hill=(60, 120, 70))
    D.hills(s, (70, 130, 80), 800, amp=20)
    D.palm(s, 100, h=280, lean=0.15)
    D.palm(s, 230, h=230, lean=0.25)


@country("trinidad", "TRINIDAD", TROP, label="Trinidad and Tobago")
def _(s, rng, img, k):
    D.hills(s, (60, 130, 80), 720, amp=40)
    D.sea(s, rng, 790, TURQ)
    s.rect((-10, 830, 1090, 864), fill=(246, 230, 190))
    D.palm(s, 120, h=280, lean=0.2)
    D.palm(s, 960, h=300, lean=-0.18)
    D.boat(s, 560, 818, sc=0.7, hull=(220, 60, 60))


@country("puerto_rico", "PUERTO RICO", TROP, label="Puerto Rico")
def _(s, rng, img, k):
    D.sea(s, rng, 800, (30, 120, 190))
    D.houses(s, rng, -10, 420, [(250, 200, 80), (80, 170, 210), (240, 130, 140), (130, 200, 140)], hmin=60,
             hmax=100, roof="flat", base=826, wmin=60, wmax=80, gap=0)
    D.sea_fort(s, 840, base=830, sc=1.1, col=(220, 200, 170))
    D.palm(s, 520, h=240, lean=0.1)


@country("bahamas", "BAHAMAS", TROP)
def _(s, rng, img, k):
    D.sea(s, rng, 770, (40, 200, 210))
    s.rect((-10, 820, 1090, 864), fill=(250, 220, 210))
    D.lighthouse(s, 860, base=828, h=280)
    for (x, ln) in ((80, 0.3), (200, 0.15), (1030, -0.2)):
        D.palm(s, x, h=260, lean=ln)


@country("nicaragua", "NICARAGUA", DAY)
def _(s, rng, img, k):
    D.volcano(s, 300, 600, 260, col=(80, 120, 100), shade=(64, 100, 84), smoke=True)
    D.volcano(s, 640, 660, 200, col=(90, 128, 108), shade=(72, 108, 92), smoke=False)
    D.sea(s, rng, 800, (60, 130, 170))
    D.church_onion(s, 900, base=830, w=150, h=120, wall=(246, 206, 90), domes=((0, 0.6),), domec=(200, 80, 60))


# ================================================================== AFRIQUE
@country("nigeria", "NIGERIA", HOT)
def _(s, rng, img, k):
    D.skyline(s, rng, 480, 1090, [(190, 196, 206), (160, 170, 186), (210, 212, 220)], hmin=120, hmax=280,
              base=820)
    D.sea(s, rng, 820, (60, 120, 150))
    s.ell((-60, 640, 420, 900), fill=(120, 110, 100))
    s.ell((40, 660, 300, 820), fill=(140, 128, 116))
    for x in (380, 450):
        D.palm(s, x, h=230, lean=0.1)


@country("senegal", "SENEGAL", WARM, pitch=DRY)
def _(s, rng, img, k):
    D.sea(s, rng, 760, (240, 150, 170), glint=(255, 200, 210))
    s.rect((-10, 830, 1090, 864), fill=(220, 190, 130))
    D.baobab(s, 150, h=260)
    D.baobab(s, 930, h=230)
    D.boat(s, 520, 822, sc=0.9, hull=(40, 150, 90))


@country("ghana", "GHANA", TROP)
def _(s, rng, img, k):
    D.sea(s, rng, 790, (40, 130, 180))
    s.rect((-10, 830, 1090, 864), fill=(236, 210, 160))
    D.walls(s, 560, 1060, 720, (250, 248, 242), base=830)
    D.tower(s, 640, 620, 80, (250, 248, 242), base=830, win=(70, 60, 60))
    D.tower(s, 980, 650, 70, (250, 248, 242), base=830, win=(70, 60, 60))
    D.palm(s, 120, h=280, lean=0.15)
    D.boat(s, 360, 840, sc=0.8, hull=(230, 180, 50))


@country("cameroon", "CAMEROON", MIST, pitch=DEEP)
def _(s, rng, img, k):
    D.volcano(s, 650, 520, 420, col=(80, 110, 90), shade=(64, 92, 74), smoke=False)
    D.hills(s, (40, 110, 60), 780, amp=30)
    D.bush_row(s, rng, 820, (30, 96, 50))
    D.huts(s, 180, base=850)
    D.huts(s, 300, base=856, sc=0.85)


@country("ivory_coast", "IVORY COAST", TROP, label="Ivory Coast")
def _(s, rng, img, k):
    D.hills(s, (70, 140, 70), 790, amp=12)
    D.basilica(s, 700, base=830, sc=1.15)
    for (x, ln) in ((100, 0.2), (220, 0.1), (1030, -0.2)):
        D.palm(s, x, h=270, lean=ln)


@country("south_africa", "SOUTH AFRICA", DAY, label="South Africa")
def _(s, rng, img, k):
    D.table_mountain(s, 200, 1000, 600)
    D.skyline(s, rng, 160, 760, [(230, 230, 236), (210, 214, 222)], hmin=50, hmax=130, base=820, tops=False)
    D.sea(s, rng, 820, (40, 110, 170))
    D.lighthouse(s, 900, base=840, h=220)


@country("kenya", "KENYA", ((255, 140, 80), (255, 214, 150)), pitch=DRY)
def _(s, rng, img, k):
    D.sun(s, 540, 700, 110, (255, 220, 120), glow=(255, 196, 120))
    D.mtn(s, 860, 610, 260, (120, 110, 130), (100, 92, 112), snow=(250, 246, 240))
    D.hills(s, (190, 160, 90), 820, amp=8)
    D.acacia(s, 960, h=230)
    D.acacia(s, 420, h=150)
    D.giraffe(s, 110, base=856, sc=1.5)


@country("tanzania", "TANZANIA", ((120, 170, 230), (250, 220, 170)), pitch=DRY)
def _(s, rng, img, k):
    D.flat_mountain(s, 380, 1000, 590, (120, 100, 110), (100, 84, 94))
    s.poly([(560, 600), (820, 600), (760, 640), (700, 620), (640, 645)], fill=(250, 250, 252))
    D.hills(s, (196, 170, 100), 820, amp=8)
    D.acacia(s, 120, h=200)
    D.elephant(s, 970, base=858, sc=1.3)


@country("ethiopia", "ETHIOPIA", DAY)
def _(s, rng, img, k):
    D.flat_mountain(s, -60, 520, 640, (120, 140, 90), (100, 120, 76))
    D.flat_mountain(s, 600, 1150, 600, (130, 150, 96), (110, 130, 82))
    D.hills(s, (110, 150, 80), 810, amp=12)
    D.rock_church(s, 960, base=860, sc=1.1)
    D.acacia(s, 160, h=170)


@country("algeria", "ALGERIA", HOT, pitch=SAND, weather="sand")
def _(s, rng, img, k):
    D.sun(s, 220, 590, 70, (255, 236, 170))
    D.dunes(s, ((236, 190, 120), (226, 176, 104)), y=780)
    D.houses(s, rng, 560, 1090, [(250, 248, 240), (240, 236, 226)], hmin=50, hmax=110, roof="flat", base=830,
             win=(80, 120, 160), wmin=50, wmax=70, gap=0)
    D.palm(s, 420, h=230, lean=0.1)
    D.palm(s, 80, h=200, lean=0.2)


@country("tunisia", "TUNISIA", TROP)
def _(s, rng, img, k):
    D.sea(s, rng, 780, (30, 120, 200))
    D.white_village(s, rng, 420, 1090, 700, blue=(40, 110, 200))
    for i in range(5):
        x = 30 + i * 60
        s.rrect((x, 720, x + 46, 830), 22, fill=(214, 180, 130))
        s.rrect((x + 12, 760, x + 34, 830), 10, fill=(160, 120, 80))
    s.rect((20, 700, 330, 724), fill=(214, 180, 130))


@country("mali", "MALI", HOT, pitch=SAND, weather="sand")
def _(s, rng, img, k):
    D.dunes(s, ((230, 180, 110), (220, 166, 96)), y=800)
    D.mud_mosque(s, 700, base=836, sc=1.5)
    D.palm(s, 100, h=220, lean=0.15)


@country("guinea", "GUINEA", MIST, pitch=DEEP)
def _(s, rng, img, k):
    D.flat_mountain(s, 400, 1150, 560, (110, 120, 90), (92, 100, 74))
    D.waterfall(s, 720, 560, 40, 250)
    D.hills(s, (40, 120, 60), 800, amp=26)
    D.palm(s, 140, h=260, lean=0.12)


@country("burkina_faso", "BURKINA FASO", WARM, pitch=DRY, label="Burkina Faso")
def _(s, rng, img, k):
    D.hills(s, (196, 160, 100), 800, amp=10)
    for (x, sc) in ((80, 1.5), (220, 1.2), (900, 1.4), (1030, 1.1)):
        D.huts(s, x, base=856, sc=sc, wall=(190, 120, 80), roof=(210, 180, 110))
    D.baobab(s, 560, h=300)


@country("dr_congo", "DR CONGO", MIST, pitch=DEEP, label="DR Congo")
def _(s, rng, img, k):
    D.hills(s, (40, 100, 60), 730, amp=30)
    D.bush_row(s, rng, 770, (30, 90, 50), r=(24, 40))
    D.sea(s, rng, 800, (120, 110, 80), glint=(170, 160, 120))
    D.boat(s, 360, 846, sc=1.0, hull=(110, 70, 40))
    D.palm(s, 960, h=280, lean=-0.1)


@country("congo", "CONGO", MIST, pitch=DEEP)
def _(s, rng, img, k):
    D.hills(s, (50, 110, 60), 760, amp=30)
    D.bush_row(s, rng, 800, (36, 96, 50), r=(26, 42))
    D.basilica(s, 780, base=840, sc=0.6, col=(200, 170, 140), domec=(60, 140, 100))
    for x in (90, 220):
        D.palm(s, x, h=260, lean=0.1)


@country("gabon", "GABON", TROP)
def _(s, rng, img, k):
    D.bush_row(s, rng, 760, (30, 100, 60), r=(30, 46))
    D.sea(s, rng, 790, (40, 130, 180))
    s.rect((-10, 830, 1090, 864), fill=(236, 214, 170))
    D.elephant(s, 960, base=856, sc=1.2)
    D.palm(s, 140, h=270, lean=0.2)


@country("rwanda", "RWANDA", MIST, pitch=DEEP)
def _(s, rng, img, k):
    for i, (y, c) in enumerate(((700, (90, 150, 90)), (740, (70, 140, 76)), (790, (56, 126, 64)))):
        D.hills(s, c, y, amp=40, ph=i * 1.3, f1=120, f2=70)
    for i in range(6):
        s.arc((-100 + i * 220, 760, 160 + i * 220, 900), 200, 340, fill=(40, 110, 50), width=6)
    D.huts(s, 110, base=856, sc=1.3, wall=(180, 130, 90), roof=(150, 120, 80))
    D.round_tree(s, 960, h=220, col=(50, 120, 60))


@country("madagascar", "MADAGASCAR", ((255, 130, 90), (255, 210, 150)), pitch=DRY)
def _(s, rng, img, k):
    D.sun(s, 540, 760, 90, (255, 220, 140))
    D.hills(s, (170, 140, 90), 830, amp=6)
    for (x, h) in ((80, 330), (230, 380), (850, 370), (1010, 320)):
        D.baobab(s, x, h=h, col=(130, 100, 90), leaf=(70, 100, 60))


@country("botswana", "BOTSWANA", ((120, 180, 240), (250, 230, 180)), pitch=DRY)
def _(s, rng, img, k):
    D.sea(s, rng, 800, (70, 140, 160))
    for _ in range(40):
        x = rng.uniform(0, 1080)
        s.line([(x, 812), (x + rng.uniform(-6, 6), 780)], fill=(120, 150, 70), width=4)
    D.elephant(s, 100, base=856, sc=1.3)
    D.acacia(s, 940, h=230)
    D.acacia(s, 520, h=150)


@country("namibia", "NAMIBIA", CLEAR, pitch=SAND, weather="sand")
def _(s, rng, img, k):
    s.poly([(-20, 864), (300, 600), (600, 864)], fill=(220, 100, 50))
    s.poly([(300, 600), (600, 864), (380, 864)], fill=(180, 70, 40))
    s.poly([(420, 864), (820, 640), (1110, 864)], fill=(230, 120, 60))
    s.poly([(820, 640), (1110, 864), (900, 864)], fill=(190, 84, 44))
    s.rect((-10, 836, 1090, 864), fill=(240, 226, 200))
    for (x, h) in ((160, 140), (700, 120)):
        s.line([(x, 860), (x, 860 - h), (x - 40, 860 - h - 40)], fill=(50, 34, 26), width=8)
        s.line([(x, 860 - h * 0.6), (x + 50, 860 - h - 10)], fill=(50, 34, 26), width=6)


@country("benin", "BENIN", TROP)
def _(s, rng, img, k):
    D.sea(s, rng, 790, (80, 140, 150))
    for (x, sc) in ((140, 1.0), (330, 0.8), (820, 1.0), (980, 0.85)):
        for dx in (-30, 30):
            s.line([(x + dx * sc, 864), (x + dx * sc, 800)], fill=(90, 60, 40), width=6)
        D.huts(s, x, base=804, sc=sc, wall=(170, 120, 70), roof=(200, 170, 100))
    D.boat(s, 580, 846, sc=0.8, hull=(110, 70, 40))


@country("sierra_leone", "SIERRA LEONE", TROP, label="Sierra Leone")
def _(s, rng, img, k):
    D.hills(s, (50, 120, 70), 700, amp=50)
    D.sea(s, rng, 800, (40, 140, 190))
    s.rect((-10, 836, 1090, 864), fill=(246, 230, 196))
    D.round_tree(s, 860, base=836, h=300, col=(60, 120, 60))
    D.palm(s, 120, h=260, lean=0.2)


@country("gambia", "GAMBIA", HOT)
def _(s, rng, img, k):
    D.sea(s, rng, 790, (80, 130, 160))
    D.bush_row(s, rng, 790, (40, 110, 70), r=(20, 34))
    D.boat(s, 300, 846, sc=1.1, hull=(60, 120, 200))
    D.boat(s, 760, 852, sc=0.9, hull=(220, 70, 60))
    D.palm(s, 980, h=270, lean=-0.15)


@country("cape_verde", "CAPE VERDE", TROP, label="Cape Verde")
def _(s, rng, img, k):
    D.volcano(s, 640, 560, 360, col=(110, 96, 90), shade=(90, 78, 74), smoke=False)
    D.sea(s, rng, 800, (30, 120, 200))
    D.houses(s, rng, -10, 360, [(250, 200, 80), (240, 120, 120), (100, 180, 220), (250, 246, 236)], hmin=40,
             hmax=80, roof="flat", base=830, wmin=45, wmax=60, gap=0)


@country("mauritania", "MAURITANIA", HOT, pitch=SAND, weather="sand")
def _(s, rng, img, k):
    D.dunes(s, ((232, 186, 116), (222, 172, 100)), y=790)
    D.houses(s, rng, 620, 1060, [(196, 150, 100), (186, 140, 92)], hmin=40, hmax=80, roof="flat", base=836,
             win=None, wmin=50, wmax=70, gap=0)
    D.minaret(s, 840, 836, 170, (196, 150, 100), cap=(196, 150, 100), w=34)
    D.camel(s, 100, base=856, sc=1.4)
    D.camel(s, 990, base=852, sc=1.1)


@country("liberia", "LIBERIA", TROP)
def _(s, rng, img, k):
    D.hills(s, (50, 120, 70), 740, amp=30)
    D.sea(s, rng, 800, (40, 130, 180))
    s.rect((-10, 836, 1090, 864), fill=(240, 222, 186))
    for (x, ln) in ((90, 0.2), (960, -0.2), (1050, -0.1)):
        D.palm(s, x, h=270, lean=ln)
    D.boat(s, 500, 830, sc=0.8, hull=(40, 80, 160))


# ================================================================== ASIE
@country("china", "CHINA", ((150, 190, 230), (240, 228, 214)))
def _(s, rng, img, k):
    D.mtn(s, 160, 600, 300, (110, 140, 110), (90, 120, 94))
    D.mtn(s, 900, 590, 280, (116, 146, 116), (96, 126, 100))
    D.hills(s, (100, 150, 90), 790, amp=40)
    D.great_wall(s, rng, y=770, amp=50)
    D.lanterns(s, -20, 1100, 500, n=8, sag=50)


@country("india", "INDIA", ((255, 170, 110), (255, 228, 190)))
def _(s, rng, img, k):
    D.sun(s, 180, 600, 60, (255, 236, 180))
    D.taj(s, 640, base=830, sc=1.25)
    s.rect((560, 830, 720, 864), fill=(110, 170, 210))
    for x in (60, 1020):
        D.cypress(s, x, h=200, col=(50, 110, 60))


@country("south_korea", "SOUTH KOREA", ((150, 190, 240), (255, 232, 238)), weather="petals",
         label="South Korea")
def _(s, rng, img, k):
    D.mtn(s, 250, 620, 320, (100, 140, 120), (84, 120, 104))
    D.hills(s, (110, 150, 110), 780, amp=30, x0=600)
    D.tv_tower(s, 900, base=760, h=260, col=(240, 240, 244), pod=(220, 220, 226))
    D.hanok_gate(s, 420, base=850, sc=1.0)
    D.round_tree(s, 80, h=170, col=(255, 180, 205))
    D.round_tree(s, 1010, h=150, col=(255, 180, 205))


@country("thailand", "THAILAND", HOT)
def _(s, rng, img, k):
    D.wat(s, 700, base=840, sc=1.2)
    D.stupa(s, 300, base=840, sc=1.0)
    for (x, ln) in ((80, 0.15), (1020, -0.15)):
        D.palm(s, x, h=270, lean=ln)


@country("vietnam", "VIETNAM", MIST, hat="conical")
def _(s, rng, img, k):
    D.sea(s, rng, 760, (60, 140, 150))
    for (x, h, w) in ((120, 260, 130), (300, 180, 100), (760, 300, 140), (960, 220, 120), (560, 150, 90)):
        D.karst(s, x, base=800, h=h, w=w)
    s.rect((-10, 800, 1090, 864), fill=(60, 140, 150))
    D.boat(s, 420, 846, sc=1.1, hull=(120, 70, 40), sail=True, sail_col=(200, 70, 50), junk=True)


@country("indonesia", "INDONESIA", MIST)
def _(s, rng, img, k):
    D.volcano(s, 820, 560, 300, col=(90, 110, 110), shade=(72, 92, 92))
    D.terraces(s, -100, 600, 760, [(120, 180, 80), (100, 160, 70)], n=4)
    D.stupa(s, 560, base=850, sc=1.3, col=(140, 130, 120))
    D.palm(s, 80, h=240, lean=0.2)


@country("philippines", "PHILIPPINES", TROP)
def _(s, rng, img, k):
    for (x, r) in ((560, 80), (700, 100), (860, 70), (990, 90), (430, 60)):
        s.chord((x - r, 830 - r * 1.2, x + r, 830 + r * 1.2), 180, 360, fill=(140, 110, 70))
    D.sea(s, rng, 820, TURQ)
    D.palm(s, 100, h=280, lean=0.2)
    D.palm(s, 230, h=230, lean=0.3)


@country("malaysia", "MALAYSIA", HOT)
def _(s, rng, img, k):
    D.skyline(s, rng, -10, 1090, [(170, 180, 196), (196, 204, 216)], hmin=80, hmax=200)
    D.twin_towers(s, 760, h=430)
    D.palm(s, 120, h=260, lean=0.12)


@country("singapore", "SINGAPORE", ((80, 150, 230), (250, 210, 190)))
def _(s, rng, img, k):
    D.skyline(s, rng, -10, 1090, [(150, 166, 190), (176, 188, 206), (120, 136, 160)], hmin=120, hmax=300, base=800)
    D.marina_bay(s, 740, base=800, sc=1.1)
    D.sea(s, rng, 800, (40, 100, 150))


@country("uae", "UAE", HOT, pitch=SAND, weather="sand", label="UAE")
def _(s, rng, img, k):
    D.dunes(s, ((236, 196, 130), (226, 182, 112)), y=800)
    D.skyline(s, rng, 520, 1090, [(170, 190, 210), (200, 210, 224)], hmin=100, hmax=230, base=820)
    D.needle_tower(s, 820, base=820, h=470, col=(200, 214, 230), shade=(160, 176, 196))
    D.camel(s, 180, base=850, sc=1.1)


@country("qatar", "QATAR", HOT)
def _(s, rng, img, k):
    D.skyline(s, rng, 300, 1090, [(170, 186, 206), (196, 206, 220)], hmin=120, hmax=260, base=812)
    D.doha_tower(s, 900, base=812, h=380)
    D.sea(s, rng, 812, (40, 130, 170))
    D.dhow(s, 180, 856, sc=1.0)


@country("iran", "IRAN", DAY, pitch=DRY)
def _(s, rng, img, k):
    D.mtn(s, 300, 520, 420, (150, 140, 132), (126, 118, 112), snow=(250, 250, 252))  # Damavand, Alborz
    D.mtn(s, 760, 610, 330, (164, 154, 144), (140, 132, 124), snow=(246, 246, 250))
    D.skyline(s, rng, -10, 1090, [(196, 186, 170), (214, 204, 188), (180, 170, 156)], hmin=50, hmax=150, base=812)
    D.needle_tower(s, 900, base=812, h=420, col=(196, 204, 214), shade=(150, 160, 176))  # tour Milad
    # tour Azadi : grande arche blanche
    x, b, h = 330, 830, 300
    s.poly([(x - 150, b), (x - 60, b - h), (x + 60, b - h), (x + 150, b)], fill=(236, 230, 216))
    s.poly([(x + 60, b - h), (x + 150, b), (x + 100, b)], fill=(212, 204, 190))
    s.poly([(x - 62, b), (x - 30, b - h * 0.52), (x, b - h * 0.64), (x + 30, b - h * 0.52), (x + 62, b)],
           fill=(140, 150, 168))
    s.rect((x - 66, b - h - 26, x + 66, b - h), fill=(236, 230, 216))
    s.rect((x - 30, b - h - 44, x + 30, b - h - 26), fill=(222, 214, 200))


@country("jordan", "JORDAN", HOT, pitch=DRY)
def _(s, rng, img, k):
    D.petra(s, 400, 1100, 520)
    D.camel(s, 180, base=852, sc=1.1)


@country("kuwait", "KUWAIT", HOT)
def _(s, rng, img, k):
    D.skyline(s, rng, -10, 560, [(176, 190, 206), (200, 210, 222)], hmin=80, hmax=200, base=812)
    D.sea(s, rng, 812, (40, 120, 170))
    D.kuwait_towers(s, 780, base=830, h=400)


@country("bahrain", "BAHRAIN", HOT)
def _(s, rng, img, k):
    D.dunes(s, ((236, 200, 140), (226, 188, 124)), y=820)
    D.skyline(s, rng, -10, 460, [(176, 190, 206), (200, 210, 222)], hmin=80, hmax=180, base=820)
    D.wtc_bahrain(s, 780, base=830, h=380)


@country("lebanon", "LEBANON", DAY)
def _(s, rng, img, k):
    D.mtn(s, 300, 580, 340, (140, 140, 130), (120, 120, 112), snow=(250, 250, 252))
    D.sea(s, rng, 800, (30, 110, 190))
    s.poly([(760, 864), (790, 740), (860, 720), (900, 770), (920, 864)], fill=(200, 180, 150))
    s.rrect((812, 790, 858, 864), 20, fill=(30, 110, 190))
    for (x, h) in ((100, 200), (220, 170)):
        D.cedar(s, x, h=h)


@country("pakistan", "PAKISTAN", CLEAR)
def _(s, rng, img, k):
    D.mtn(s, 200, 480, 300, (130, 136, 150), (106, 112, 128), snow=(250, 252, 255), skew=0.1)
    D.mtn(s, 520, 600, 240, (136, 142, 156), (112, 118, 134), snow=(250, 252, 255))
    D.hills(s, (100, 150, 90), 800, amp=16)
    D.faisal(s, 820, base=830, sc=1.3)


@country("bangladesh", "BANGLADESH", MIST, pitch=DEEP)
def _(s, rng, img, k):
    D.field(s, 740, [(120, 190, 80), (100, 176, 70)])
    D.sea(s, rng, 780, (110, 150, 150))
    for (x, c) in ((120, (220, 60, 60)), (540, (60, 160, 90)), (970, (240, 190, 50))):
        D.boat(s, x, 852, sc=1.4, hull=c, sail=True, sail_col=(240, 230, 200))
    for x in (300, 780):
        D.palm(s, x, base=780, h=250, lean=0.1 if x < 500 else -0.1)


@country("uzbekistan", "UZBEKISTAN", HOT)
def _(s, rng, img, k):
    D.registan(s, 560, base=850, sc=1.25)


@country("kazakhstan", "KAZAKHSTAN", CLEAR)
def _(s, rng, img, k):
    D.mtn(s, 200, 620, 300, (130, 140, 160), (106, 116, 138), snow=(250, 252, 255))
    D.skyline(s, rng, 420, 1090, [(180, 196, 214), (206, 214, 226)], hmin=80, hmax=200, base=830)
    D.baiterek(s, 800, base=840, h=420)
    D.hills(s, (170, 170, 100), 840, amp=6)


@country("mongolia", "MONGOLIA", CLEAR, pitch=DRY)
def _(s, rng, img, k):
    D.hills(s, (140, 160, 90), 720, amp=40)
    D.hills(s, (160, 176, 100), 790, amp=20, ph=2.0)
    for (x, sc) in ((180, 1.0), (330, 0.8), (850, 1.1), (990, 0.8)):
        D.yurt(s, x, base=846, sc=sc)


@country("kyrgyzstan", "KYRGYZSTAN", CLEAR)
def _(s, rng, img, k):
    D.mtn(s, 250, 520, 360, (110, 120, 150), (90, 100, 130), snow=(250, 252, 255))
    D.mtn(s, 860, 560, 300, (116, 126, 156), (96, 106, 136), snow=(250, 252, 255))
    D.sea(s, rng, 790, (40, 120, 190))
    D.hills(s, (110, 160, 90), 830, amp=10)
    D.yurt(s, 760, base=850, sc=0.9, trim=(232, 17, 45))
    D.yurt(s, 900, base=852, sc=0.7, trim=(232, 17, 45))


@country("cambodia", "CAMBODIA", WARM)
def _(s, rng, img, k):
    D.angkor(s, 620, base=820, sc=1.15)
    D.sea(s, rng, 820, (90, 140, 140))
    for x in (60, 170):
        D.palm(s, x, h=290, lean=0.05)


@country("laos", "LAOS", HOT)
def _(s, rng, img, k):
    D.hills(s, (70, 130, 80), 720, amp=30)
    D.stupa(s, 640, base=830, sc=1.6)
    D.sea(s, rng, 830, (150, 130, 90), glint=(190, 170, 130))
    D.palm(s, 120, h=260, lean=0.15)


@country("myanmar", "MYANMAR", ((255, 170, 110), (255, 226, 180)), pitch=DRY)
def _(s, rng, img, k):
    D.sun(s, 540, 690, 90, (255, 230, 160))
    for (x, sc) in ((120, 0.8), (300, 1.1), (700, 0.7), (880, 1.0), (1010, 0.6), (480, 0.55)):
        D.stupa(s, x, base=850, sc=sc, col=(190, 110, 80))
    for (x, y, c) in ((240, 560, (220, 80, 60)), (620, 600, (240, 180, 60)), (920, 540, (210, 90, 70))):
        D.balloon(s, x, y, sc=0.8, col=c)


# ================================================================== OCEANIE
@country("australia", "AUSTRALIA", TROP)
def _(s, rng, img, k):
    D.skyline(s, rng, -10, 1090, [(180, 196, 214), (206, 214, 226)], hmin=60, hmax=170, base=790)
    D.harbour_bridge(s, -40, 420, 770)
    D.sea(s, rng, 790, (30, 110, 180))
    D.opera(s, 780, base=846, sc=1.1)


@country("new_zealand", "NEW ZEALAND", CLEAR, label="New Zealand")
def _(s, rng, img, k):
    D.mtn(s, 300, 540, 340, (90, 110, 130), (74, 92, 112), snow=(250, 252, 255))
    D.mtn(s, 850, 580, 300, (96, 116, 136), (78, 98, 118), snow=(250, 252, 255))
    D.sea(s, rng, 780, (50, 150, 190))
    D.hills(s, (100, 170, 80), 810, amp=20)
    for (x, sc) in ((60, 1.4), (150, 1.2), (930, 1.3), (1030, 1.4)):
        D.sheep(s, x, base=856, sc=sc)


@country("fiji", "FIJI", TROP)
def _(s, rng, img, k):
    D.sea(s, rng, 760, (30, 170, 210))
    for (x, r) in ((300, 120), (800, 160)):
        s.chord((x - r, 760 - r * 0.6, x + r, 760 + r * 0.6), 180, 360, fill=(60, 140, 80))
        D.palm(s, x, base=740, h=120, lean=0.1)
    s.rect((-10, 830, 1090, 864), fill=(250, 236, 200))
    D.fale(s, 900, base=840)
    D.palm(s, 120, h=260, lean=0.2)


@country("samoa", "SAMOA", TROP)
def _(s, rng, img, k):
    D.hills(s, (50, 130, 70), 720, amp=40)
    D.sea(s, rng, 790, (30, 170, 200))
    s.rect((-10, 830, 1090, 864), fill=(246, 232, 196))
    D.fale(s, 260, base=840)
    D.fale(s, 800, base=842, sc=0.8)
    D.palm(s, 1010, h=270, lean=-0.2)


@country("tonga", "TONGA", TROP)
def _(s, rng, img, k):
    D.sea(s, rng, 770, (30, 160, 200))
    D.volcano(s, 820, 650, 180, col=(70, 120, 80), shade=(56, 100, 66), smoke=False, base=780)
    s.rect((-10, 820, 1090, 864), fill=(246, 232, 196))
    for (x, ln) in ((100, 0.2), (240, 0.1), (500, -0.1)):
        D.palm(s, x, h=260, lean=ln)


# ------------------------------------------------------------------ branchement dans le moteur
def _confetti(key):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (60, 40), (0, 0, 0))
    pays_drapeaux.draw(key, ImageDraw.Draw(im), 60, 40)
    cols = sorted(im.getcolors(4000) or [], reverse=True)
    out = []
    for n, c in cols:
        if n < 40:
            break
        if all(sum(abs(a - b) for a, b in zip(c, o)) > 60 for o in out):
            out.append(c)
        if len(out) == 4:
            break
    return out or [(255, 255, 255), (255, 210, 63)]


def register(themes, engine):
    D.E.update(cloud=engine["cloud"], palm=engine["palm"], pine=engine["pine"], SD=engine["SD"])
    for key, th in COUNTRIES.items():
        if key in themes:
            continue
        th = dict(th)
        th["confetti"] = _confetti(key)
        themes[key] = th
    return themes
