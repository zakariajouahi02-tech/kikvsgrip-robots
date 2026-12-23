"""Dessins pour les videos Mexique et France : drapeau a 3 bandes qui tourne et se repeint, aigle du Mexique."""
import math

from PIL import Image, ImageDraw

WHITE = (255, 255, 255)

# Couleurs officielles (approximatives)
MX_GREEN, MX_RED = (0, 104, 71), (206, 17, 38)
IT_GREEN, IT_RED = (0, 146, 70), (206, 43, 55)
IE_GREEN, IE_ORANGE = (22, 155, 98), (255, 136, 62)
NG_GREEN = (0, 135, 81)
HU_RED, HU_GREEN = (205, 42, 62), (67, 111, 77)
FR_BLUE, FR_RED = (0, 35, 149), (237, 41, 57)
NL_RED, NL_BLUE = (174, 28, 40), (33, 70, 139)
LU_RED, LU_BLUE = (237, 41, 57), (0, 161, 222)
RO_BLUE, RO_YELLOW, RO_RED = (0, 43, 127), (252, 209, 22), (206, 17, 38)
TD_BLUE, TD_YELLOW, TD_RED = (0, 38, 100), (254, 203, 0), (198, 12, 48)


def lerp(a, b, k):
    k = min(1.0, max(0.0, k))
    return tuple(int(round(x + (y - x) * k)) for x, y in zip(a, b))


def _band_polys(W2, H2, angle):
    """Les 3 bandes (polygones) : angle 0 = verticales (bande 0 a gauche), 90 = horizontales (bande 0 en bas)."""
    a = math.radians(angle)
    s = math.sin(a) ** 2
    th = (W2 * (1 - s) + H2 * s) / 3
    L = 4 * max(W2, H2)
    dx, dy = math.sin(a), math.cos(a)
    nx, ny = math.cos(a), -math.sin(a)
    cx, cy = W2 / 2, H2 / 2

    def strip(o0, o1):
        return [(cx + dx * L / 2 + nx * o0, cy + dy * L / 2 + ny * o0),
                (cx + dx * L / 2 + nx * o1, cy + dy * L / 2 + ny * o1),
                (cx - dx * L / 2 + nx * o1, cy - dy * L / 2 + ny * o1),
                (cx - dx * L / 2 + nx * o0, cy - dy * L / 2 + ny * o0)]

    return [strip(-L, -th / 2), strip(-th / 2, th / 2), strip(th / 2, L)]


def draw_eagle(d, cx, cy, h):
    """Embleme du Mexique simplifie : aigle sur un cactus, sur un rocher, avec une demi-couronne."""
    s = h / 100.0
    brown, dark, beak = (122, 76, 32), (78, 46, 18), (240, 180, 40)
    cactus, rock, wreath, water = (46, 140, 60), (150, 120, 90), (40, 130, 60), (60, 140, 200)

    def P(pts):
        return [(cx + x * s, cy + y * s) for x, y in pts]

    # couronne (feuilles le long d'un arc sous l'aigle)
    for k in range(13):
        a = math.radians(200 + k * 11.7)
        r = 44
        x, y = math.cos(a) * r, -math.sin(a) * r + 8
        d.ellipse(P([(x - 5, y - 3)]) + P([(x + 5, y + 3)]), fill=wreath)
    d.rectangle(P([(-22, 48)]) + P([(22, 54)]), fill=water)
    # rocher et cactus
    d.polygon(P([(-18, 48), (-12, 38), (12, 38), (18, 48)]), fill=rock)
    for (x, y, rw, rh) in [(0, 26, 10, 14), (-12, 16, 8, 11), (12, 14, 8, 11), (-4, 6, 7, 9)]:
        d.ellipse(P([(x - rw, y - rh)]) + P([(x + rw, y + rh)]), fill=cactus)
    # ailes, corps, queue
    d.polygon(P([(-6, -6), (-40, -38), (-30, -12), (-36, -6), (-22, 2), (-8, 8)]), fill=dark)
    d.polygon(P([(6, -6), (34, -44), (30, -18), (38, -10), (22, 0), (8, 8)]), fill=dark)
    d.polygon(P([(-6, -24), (-38, -30), (-28, -10), (-8, 0)]), fill=brown)
    d.polygon(P([(6, -24), (32, -36), (26, -12), (8, 0)]), fill=brown)
    d.ellipse(P([(-11, -20)]) + P([(11, 14)]), fill=brown)
    d.polygon(P([(-8, 10), (0, 22), (8, 10)]), fill=dark)
    # tete tournee vers la gauche, bec et serpent
    d.ellipse(P([(-16, -34)]) + P([(-2, -20)]), fill=brown)
    d.polygon(P([(-16, -30), (-24, -26), (-15, -24)]), fill=beak)
    d.line(P([(-22, -25), (-26, -16), (-20, -10), (-26, -4)]), fill=(70, 150, 50), width=max(2, int(3 * s)))
    d.ellipse(P([(-13, -30)]) + P([(-10, -27)]), fill=(20, 20, 20))


def tricolor(w, h, cols, angle=0.0, wipe=None, eagle=0.0, ss=2):
    """cols = 3 couleurs (bande 0 = cote du mat) ; wipe = (bande, nouvelle couleur, part peinte de haut en bas) ;
    eagle = taille de l'aigle (0 a 1)."""
    W2, H2 = w * ss, h * ss
    im = Image.new("RGB", (W2, H2), cols[0])
    d = ImageDraw.Draw(im)
    polys = _band_polys(W2, H2, angle)
    for p, c in zip(polys, cols):
        d.polygon(p, fill=c)
    if wipe and wipe[2] > 0.001:
        band, col, k = wipe
        m = Image.new("L", (W2, H2), 0)
        ImageDraw.Draw(m).polygon(polys[band], fill=255)
        ImageDraw.Draw(m).rectangle((0, int(H2 * min(1.0, k)), W2, H2), fill=0)
        im.paste(Image.new("RGB", (W2, H2), col), (0, 0), m)
    if eagle > 0.01:
        draw_eagle(d, W2 / 2, H2 / 2, H2 * 0.62 * eagle)
    return im.resize((w, h), Image.LANCZOS)


def mexico(w, h):
    return tricolor(w, h, [MX_GREEN, WHITE, MX_RED], eagle=1)


def italy(w, h):
    return tricolor(w, h, [IT_GREEN, WHITE, IT_RED])


def ireland(w, h):
    return tricolor(w, h, [IE_GREEN, WHITE, IE_ORANGE])


def hungary(w, h):
    return tricolor(w, h, [HU_GREEN, WHITE, HU_RED], angle=90)


def nigeria(w, h):
    return tricolor(w, h, [NG_GREEN, WHITE, NG_GREEN])


def france(w, h):
    return tricolor(w, h, [FR_BLUE, WHITE, FR_RED])


def netherlands(w, h):
    return tricolor(w, h, [NL_BLUE, WHITE, NL_RED], angle=90)


def luxembourg(w, h):
    return tricolor(w, h, [LU_BLUE, WHITE, LU_RED], angle=90)


def romania(w, h):
    return tricolor(w, h, [RO_BLUE, RO_YELLOW, RO_RED])


def chad(w, h):
    return tricolor(w, h, [TD_BLUE, TD_YELLOW, TD_RED])


if __name__ == "__main__":
    sheet = Image.new("RGB", (1320, 760), (120, 180, 240))
    fns = [mexico, italy, ireland, nigeria, france, netherlands, luxembourg, romania, chad]
    for k, fn in enumerate(fns):
        im = fn(300, 170) if fn is not mexico else fn(420, 240)
        sheet.paste(im, (20 + (k % 4) * 325, 20 + (k // 4) * 250))
    for k, ang in enumerate((15, 45, 75)):
        im = tricolor(200, 110, [FR_BLUE, WHITE, FR_RED], angle=ang)
        sheet.paste(im, (680 + k * 210, 540))
    big = mexico(840, 420)
    big.crop((260, 60, 580, 360)).save("/tmp/mf_eagle.jpg", quality=90)
    sheet.save("/tmp/mf_art.jpg", quality=88)
    print("ok")
