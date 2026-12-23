"""Image d'essai : reel de couple « The Rope » (Red Kop, bleu nuit p1). Une seule image, l'accroche."""
import math
import os

os.environ.setdefault("THEME", "p1")
import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import adulte as D
from adulte import fig, pose, label, tagbox, line, circle, rr, rgb, P, ACC

W, H = 1080, 1920
TOP = 600        # dessus de la falaise (SUCCESS)
GY = 1500        # sol en bas (elle)
FACE = 520       # paroi de la falaise
GOLD = P["gold"]
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"


def ciel(c):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *P["sky0"])
    g.add_color_stop_rgba(1, *P["sky1"])
    c.set_source(g)
    c.paint()
    rs = np.random.RandomState(7)
    for _ in range(90):
        circle(c, rs.uniform(0, W), rs.uniform(380, 1400), rs.uniform(1.2, 3.0), (1, 1, 1, rs.uniform(0.15, 0.5)))
    D._moon(c, 930, 560, 30)


def falaise(c):
    pts = [(0, TOP), (FACE + 40, TOP), (FACE + 10, TOP + 120), (FACE + 35, TOP + 260), (FACE - 5, TOP + 420),
           (FACE + 25, TOP + 560), (FACE - 10, TOP + 700), (FACE + 15, GY - 60), (FACE, GY + 60), (0, GY + 60)]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgba(*P["prop"])
    c.fill_preserve()
    c.set_source_rgba(*P["propline"])
    c.set_line_width(4)
    c.stroke()
    line(c, [(0, TOP), (FACE + 40, TOP)], 6, GOLD[:3] + (0.9,))
    # paliers sur la paroi
    for y, s, col in ((GY - 140, "WORK", P["label"]), (GY - 400, "BUSINESS", P["label"]),
                      (TOP + 330, "PROMOTION", P["label"])):
        line(c, [(FACE - 60, y), (FACE + 8, y)], 5, P["propline"])
        D.text(c, s, FACE - 200, y, 34, col, spacing=7)
    # sol de droite (elle)
    c.rectangle(FACE, GY, W - FACE, H - GY)
    c.set_source_rgba(*P["ground"])
    c.fill()
    line(c, [(FACE, GY), (W, GY)], 5, P["gline"])
    c.rectangle(0, GY + 60, FACE, H)
    c.set_source_rgba(*P["ground2"])
    c.fill()


def sommet(c):
    # lueur doree du succes
    g = cairo.RadialGradient(270, TOP - 70, 20, 270, TOP - 70, 360)
    g.add_color_stop_rgba(0, *GOLD[:3], 0.40)
    g.add_color_stop_rgba(1, *GOLD[:3], 0)
    c.set_source(g)
    c.arc(270, TOP - 70, 360, 0, 2 * math.pi)
    c.fill()
    # maison
    c.move_to(130, TOP)
    c.line_to(130, TOP - 110)
    c.line_to(205, TOP - 175)
    c.line_to(280, TOP - 110)
    c.line_to(280, TOP)
    c.close_path()
    c.set_source_rgba(*P["prop2"])
    c.fill_preserve()
    c.set_source_rgba(*GOLD[:3], 0.8)
    c.set_line_width(4)
    c.stroke()
    rr(c, 160, TOP - 95, 34, 34, 4, GOLD[:3] + (0.9,))
    rr(c, 215, TOP - 95, 34, 34, 4, GOLD[:3] + (0.9,))
    # sac d'argent
    circle(c, 360, TOP - 38, 38, GOLD)
    D.text(c, "$", 360, TOP - 36, 40, rgb("#0B0E16"))
    D.text(c, "SUCCESS", 270, TOP - 230, 46, GOLD, spacing=10)


def main():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    ciel(c)
    falaise(c)
    sommet(c)
    anchor = (FACE + 30, TOP + 6)
    # lui : accroche a la paroi, il grimpe (heros bleu)
    climb = pose(hip=(-0.15, -3.3), neck=(0.15, -5.6), hd=(0.12, -0.05), f1=(0.75, -0.1), f2=(0.6, -1.2),
                 h1=(0.9, -7.0), h2=(1.05, -4.9), kb=-1, eb=1)
    belay = pose(hip=(0.0, -3.4), neck=(-0.6, -5.6), hd=(-0.05, 0.0), f1=(0.55, 0), f2=(-0.3, 0),
                 h1=(0.85, -4.3), h2=(1.15, -4.9), kb=1, eb=-1)
    kw_him = dict(hero=True, s=0.74, flip=True, mature=True)
    kw_her = dict(s=0.72, flip=True, dress=True, hair=True, mature=True)
    # positions d'abord (brouillon), pour mettre la corde derriere les bonhommes
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H))
    him = fig(tmp, FACE + 62, GY - 330, climb, **kw_him)
    her = fig(tmp, 900, GY, belay, **kw_her)
    rope = rgb("#E9EDF6")
    line(c, [anchor, him["hip"]], 4, rope)
    hx, hy = her["hand2"]
    lx, ly = her["hand1"]
    line(c, [anchor, (hx, hy), (lx, ly)], 4, rope)
    line(c, [(lx, ly), (lx - 18, ly + 140), (lx - 30, GY - 5), (lx - 120, GY - 5)], 4, rope)
    fig(c, FACE + 62, GY - 330, climb, **kw_him)
    fig(c, 900, GY, belay, **kw_her)
    circle(c, *anchor, 9, GOLD)
    # compteur sous elle
    tagbox(c, 880, GY + 110, "10 YEARS", bg=GOLD, fg=rgb("#0B0E16"), size=38)
    tagbox(c, W / 2, 1780, "DOES SHE DESERVE HALF?", size=46)

    # titre en haut (Anton, ligne 2 en bleu avec halo)
    base = Image.fromarray(cv2.cvtColor(D._to_bgr(s), cv2.COLOR_BGR2RGB)).convert("RGBA")
    im = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    acc = tuple(int(v * 255) for v in ACC[:3])
    for txt_, y, size, col in (("SHE HELD THE ROPE", 95, 104, (255, 255, 255)), ("FOR 10 YEARS.", 225, 124, acc)):
        f = ImageFont.truetype(ANTON, size)
        while d.textlength(txt_, font=f) > 980:
            size -= 6
            f = ImageFont.truetype(ANTON, size)
        d.text((W // 2, y), txt_, font=f, fill=col + (255,), anchor="mm", stroke_width=7, stroke_fill=(10, 12, 30, 255))
    g = im.split()[3].filter(ImageFilter.GaussianBlur(14))
    glow = Image.new("RGBA", im.size, acc + (0,))
    glow.putalpha(g.point(lambda v: min(255, int(v * 0.5))))
    head = Image.alpha_composite(glow, im)
    base.alpha_composite(head, (0, 60))
    os.makedirs("sortie", exist_ok=True)
    base.convert("RGB").save("sortie/rope_still.jpg", quality=92)
    print("ok")


if __name__ == "__main__":
    main()
