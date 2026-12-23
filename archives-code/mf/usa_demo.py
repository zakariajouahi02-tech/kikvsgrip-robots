#!/usr/bin/env python3
"""Exemple « chasse pure » : les drapeaux caches dans le drapeau des Etats-Unis, sans repeindre ni tourner.
On zoome sur un morceau du vrai drapeau et le morceau devient le drapeau trouve. Une seule triche a la fin.
Version sans voix (bulles + musique + bruitages) pour montrer l'idee avant de payer les voix."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/proto/ca")
import scene as S  # noqa: E402

kg, F = S.kg, S.F
SR = S.SR

RED, WHITE, BLUE = (178, 34, 52), (255, 255, 255), (60, 59, 110)
BW, NS = 840, 13
SH = 34                      # hauteur d'une rayure
BH = NS * SH                 # 442
CW, CH = int(BW * 0.4), 7 * SH   # canton
CY = 180 + BH / 2 + 10
FX0, FY0 = 540 - BW / 2, CY - BH / 2


def star(d, cx, cy, r, col=WHITE):
    pts = []
    for k in range(10):
        a = math.radians(-90 + 36 * k)
        rr = r if k % 2 == 0 else r * 0.40
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def usa(stars=1.0, ss=2):
    """stars = 1 : les 50 etoiles ; plus petit : 49 etoiles s'effacent, il en reste une (la triche Liberia)."""
    W2, H2 = BW * ss, BH * ss
    im = Image.new("RGB", (W2, H2), WHITE)
    d = ImageDraw.Draw(im)
    for i in range(0, NS, 2):
        d.rectangle((0, i * SH * ss, W2, (i + 1) * SH * ss), fill=RED)
    d.rectangle((0, 0, CW * ss, CH * ss), fill=BLUE)
    r = 0.0616 * CH / 2 * 1.9 * ss
    gx, gy = CW * ss / 12, CH * ss / 10
    n = 0
    for row in range(9):
        cols = range(6) if row % 2 == 0 else range(5)
        for c in cols:
            x = gx * (1 + 2 * c + (row % 2))
            y = gy * (1 + row)
            if n == 0:
                star(d, x, y, r)
            elif stars > 0.01:
                star(d, x, y, r * stars)
            n += 1
    return im.resize((BW, BH), Image.LANCZOS)


def liberia(w, h, ss=2):
    W2, H2 = w * ss, h * ss
    im = Image.new("RGB", (W2, H2), WHITE)
    d = ImageDraw.Draw(im)
    sh = H2 / 11
    for i in range(0, 11, 2):
        d.rectangle((0, i * sh, W2, (i + 1) * sh), fill=(191, 10, 48))
    d.rectangle((0, 0, 5 * sh, 5 * sh), fill=(0, 40, 104))
    star(d, 2.5 * sh, 2.5 * sh, 1.8 * sh)
    return im.resize((w, h), Image.LANCZOS)


# Les morceaux du vrai drapeau (x, y, l, h dans le drapeau de 840 x 442). Rayure i rouge si i pair.
CROPS = {
    "indonesia": (560, 8 * SH, 102, 2 * SH),   # rouge sur blanc
    "monaco": (720, 10 * SH, 102, 2 * SH),     # rouge sur blanc, ailleurs
    "poland": (420, 9 * SH, 102, 2 * SH),      # blanc sur rouge
    "austria": (600, 10 * SH, 153, 3 * SH),    # rouge-blanc-rouge
}

LINES = [
    ("Grip", "[smug] Kik. Find the flags hidden in the USA flag. No painting!"),
    ("Kik", "[curious] Zoom here... [excited] Indonesia! And Monaco!"),
    ("Grip", "[surprised] Wait... that's real."),
    ("Kik", "[excited] One stripe lower... Poland!"),
    ("Grip", "[annoyed] Okay. One more."),
    ("Kik", "[excited] Three stripes... Austria!"),
    ("Grip", "[surprised] Not bad!"),
    ("Kik", "[mischievously] Now remove 49 stars... Liberia!"),
    ("Grip", "[shouting] CHEATER! AND TWO STRIPES!"),
]
TIMING = [(0.0, 3.2), (3.4, 3.0), (6.6, 1.4), (8.2, 2.2), (10.6, 1.2), (12.0, 2.4), (14.6, 1.2), (16.0, 3.0),
          (19.2, 2.0)]


class SilentTalk(S.Talk):
    """Meme interface que Talk, sans voix : phrases reparties sur la duree, bouche qui bouge en parlant."""

    def __init__(self, lines, timing, react=None):
        self.react = react or {}
        self.turns = []
        for i, ((ts, du), (who, raw)) in enumerate(zip(timing, lines)):
            clean, tags = S.parse(raw)
            ph = S.split_phrases(clean)
            tot = sum(len(p) for p in ph)
            starts, acc = [], 0
            for p in ph:
                starts.append(ts + du * acc / tot)
                acc += len(p)
            emo = []
            for pos, tg in tags:
                a, k = 0, 0
                for k, p in enumerate(ph):
                    if pos <= a + len(p):
                        break
                    a += len(p) + 1
                emo.append((ts if pos == 0 else starts[k], tg))
            self.turns.append(dict(i=i, who=who, ts=ts, du=du, text=clean, phrases=ph, starts=starts, emo=emo))
        self.total = timing[-1][0] + timing[-1][1] + 0.6
        self.voice = np.zeros(int(self.total * SR))

    def level(self, t):
        for tr in self.turns:
            if tr["ts"] <= t < tr["ts"] + tr["du"]:
                return (1, 3, 2, 3)[int(t * 11) % 4]
        return 0


TALK = SilentTalk(LINES, TIMING, react={1: "surprised", 3: "annoyed", 5: "surprised", 7: "annoyed", 8: "laugh"})
T = TALK.T
FINDS = [  # (temps ou le drapeau est trouve, morceau, nom)
    (T(1, "Indonesia"), "indonesia", "INDONESIA"),
    (T(1, "And Monaco"), "monaco", "MONACO"),
    (T(3, "Poland"), "poland", "POLAND"),
    (T(5, "Austria"), "austria", "AUSTRIA"),
]
LOOK = {"indonesia": T(1, "Zoom here"), "monaco": T(1, "Indonesia") + 0.6, "poland": T(3), "austria": T(5)}
T_STARS = T(7, "Now remove")
T_LIB = T(7, "Liberia")
RAGE = T(8) + 0.05
MW, MH, GAP = 180, 120, 12


def slot(i, n=5):
    x = 540 - (n * MW + (n - 1) * GAP) / 2 + i * (MW + GAP) + MW / 2
    return x, CY + BH / 2 + 110


def crop_img(key):
    x, y, w, h = CROPS[key]
    return S.cached(("crop", key), lambda: usa().crop((x, y, x + w, y + h)))


def draw(img, t, shake):
    c = S.cached(("chip",), lambda: kg.tag_chip("FIND THE FLAGS IN THE USA"))
    kg.place(img, c, (c.width / 2, c.height / 2), (540 + shake, 92), 1.45)
    st = 1.0 - (min(1.0, max(0.0, (t - T_STARS) / 0.8)) if t >= T_STARS else 0.0)
    fl = S.cached(("usa", round(st, 2)), lambda: F.card(usa(st)))
    kg.place(img, fl, (fl.width / 2, fl.height / 2), (540 + shake, CY))
    # projecteur : le reste du drapeau s'assombrit, le morceau reste allume avec un cadre jaune
    active = None
    for key, t0 in LOOK.items():
        tf = [f[0] for f in FINDS if f[1] == key][0]
        if t0 <= t < tf + 0.9:
            active = (key, t0, tf)
    if active:
        key, t0, tf = active
        k = min(1.0, (t - t0) / 0.25)
        x, y, w, h = CROPS[key]
        ov = Image.new("RGBA", (BW, BH), (10, 16, 40, int(170 * k)))
        ImageDraw.Draw(ov).rectangle((x, y, x + w, y + h), fill=(0, 0, 0, 0))
        img.paste(ov, (int(FX0 + shake), int(FY0)), ov)
        d = ImageDraw.Draw(img)
        pad = 6
        d.rounded_rectangle((FX0 + x - pad + shake, FY0 + y - pad, FX0 + x + w + pad + shake, FY0 + y + h + pad), 8,
                            outline=kg.YELLOW, width=7)
        # loupe
        lx, ly = FX0 + x + w + 30 + shake, FY0 + y - 26
        if t < tf:
            d.ellipse((lx - 26, ly - 26, lx + 26, ly + 26), outline=(40, 40, 40), width=9)
            d.ellipse((lx - 22, ly - 22, lx + 22, ly + 22), outline=(255, 255, 255), width=3)
            d.line((lx + 18, ly + 18, lx + 46, ly + 46), fill=(120, 70, 30), width=14)
    # les drapeaux trouves : le vrai morceau sort du drapeau et va se ranger en bas
    order = ["indonesia", "monaco", "poland", "austria"]
    for tf, key, label in FINDS:
        if t < tf:
            continue
        i = order.index(key)
        x, y, w, h = CROPS[key]
        k = kg.ease_in_out(min(1.0, (t - tf) / 0.55))
        sx, sy = FX0 + x + w / 2, FY0 + y + h / 2
        ex, ey = slot(i)
        px, py = sx + (ex - sx) * k, sy + (ey - sy) * k - 120 * math.sin(math.pi * k)
        sc = (w + (MW - w) * k) / MW
        mf = S.cached(("mini", key), lambda: F.card(crop_img(key).resize((MW, MH), Image.LANCZOS), pad=6, r=12))
        kg.place(img, mf, (mf.width / 2, mf.height / 2), (px, py), max(0.05, sc))
        if k >= 1:
            lb = S.txt(label, 34, kg.WHITE, 8)
            kg.place(img, lb, (lb.width / 2, lb.height / 2), (ex, ey + 90), min(1.0, (MW + GAP - 8) / lb.width))
    # la triche : Liberia, puis le X rouge quand Grip le pogne
    if t >= T_LIB:
        ex, ey = slot(4)
        s = kg.ease_out_back(min(1.0, (t - T_LIB) / 0.3))
        mf = S.cached(("mini", "lib"), lambda: F.card(liberia(MW, MH), pad=6, r=12))
        kg.place(img, mf, (mf.width / 2, mf.height / 2), (ex, ey), max(0.01, s))
        lb = S.txt("LIBERIA", 34, kg.WHITE, 8)
        kg.place(img, lb, (lb.width / 2, lb.height / 2), (ex, ey + 90), max(0.01, s * min(1.0, (MW + GAP - 8) / lb.width)))
        if t >= RAGE + 0.25:
            kx = kg.ease_out_back(min(1.0, (t - RAGE - 0.25) / 0.3))
            d = ImageDraw.Draw(img)
            r = 80 * kx
            d.line((ex - r, ey - r * 0.75, ex + r, ey + r * 0.75), fill=(225, 30, 40), width=16)
            d.line((ex - r, ey + r * 0.75, ex + r, ey - r * 0.75), fill=(225, 30, 40), width=16)
            if kx > 0.5:
                ch = S.txt("CHEAT!", 46, (255, 70, 70), 9)
                kg.place(img, ch, (ch.width / 2, ch.height / 2), (ex, ey + 2), 1.0)
    # pastille « NO PAINTING » pendant la premiere replique
    if TIMING[0][0] + 1.2 <= t < TIMING[1][0] + 0.8:
        k = kg.ease_out_back(min(1.0, (t - TIMING[0][0] - 1.2) / 0.3))
        np_ = S.cached(("nopaint",), lambda: kg.tag_chip("NO PAINTING! NO TURNING!"))
        kg.place(img, np_, (np_.width / 2, np_.height / 2), (540, CY + BH / 2 + 95), max(0.01, k * 1.1))


def sounds():
    s = [(RAGE, F.buzzer(), 0.6), (RAGE, "scratch", 0.4), (T_STARS, "whoosh", 0.5), (T_LIB, "pop", 0.4),
         (RAGE + 0.25, "pop", 0.5)]
    for key, t0 in LOOK.items():
        s.append((t0, F.blip(), 0.35))
    for tf, _, _ in FINDS:
        s += [(tf, F.coin(), 0.55), (tf + 0.02, "whoosh", 0.25)]
    return s


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "usa_demo.mp4"
    vid, nf = S.render(out, TALK, draw, hook=("HOW MANY FLAGS", "CAN YOU FIND?"), hook_end=T(1),
                       rage=(RAGE, TALK.total), kik_look_up=lambda t: True, grip_look_up=lambda t: True)
    if os.environ.get("STILLS"):
        sys.exit(0)
    S.mix(out, vid, TALK, nf, sounds())
    print("OK", out, round(TALK.total, 2))
