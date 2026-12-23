#!/usr/bin/env python3
"""Banniere YouTube (2560 x 1440, zone sure au centre 1546 x 423) et couverture Facebook (1640 x 624)."""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, "/home/claude/proto/ca")
sys.path.insert(0, "/home/claude/proto/en")
sys.path.insert(0, "/home/claude/proto/mf")
import scene as S  # noqa: E402
import faces as FC  # noqa: E402
import mf_art as A  # noqa: E402
import canada_art as CA  # noqa: E402

kg, F = S.kg, S.F
YEL = (255, 206, 46, 255)


def sky(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h
        d.line((0, y, w, y), fill=(int(84 + 80 * k), int(170 + 50 * k), int(240 + 10 * k)))
    # rayons doux depuis le centre
    ray = Image.new("L", (w, h), 0)
    rd = ImageDraw.Draw(ray)
    cx, cy = w / 2, h * 0.55
    for i in range(18):
        a0 = math.radians(i * 20)
        a1 = a0 + math.radians(9)
        R = max(w, h)
        rd.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)),
                    (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=38)
    im.paste(Image.new("RGB", (w, h), (255, 255, 255)), (0, 0), ray)
    return im


def cloud(d, x, y, s):
    for dx, dy, r in ((0, 0, 60), (60, -25, 70), (125, 0, 58), (60, 20, 60)):
        d.ellipse((x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s),
                  fill=(255, 255, 255))


def flag_card(fn, w):
    h = int(w * 0.6)
    return F.card(fn(w, h), pad=8, r=14)


FLAGS = [A.mexico, A.italy, A.france, A.netherlands, A.ireland, A.nigeria, A.romania, A.luxembourg,
         CA.canada, CA.peru, CA.austria, CA.lebanon]


def title(w_max):
    a = kg.text_sprite("FIND THE HIDDEN FLAGS!", 120, YEL, stroke=0, shadow=False)
    b = kg.text_sprite("NEW EPISODE EVERY DAY", 64, kg.WHITE, stroke=0, shadow=False)
    pad = 46
    w = max(a.width, b.width) + 2 * pad
    h = a.height + b.height + 2 * pad - 6
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 18, w + 12, h + 18), 46, fill=(0, 0, 0, 80))
    d.rounded_rectangle((4, 4, w + 4, h + 4), 46, fill=(24, 32, 74, 255), outline=YEL, width=10)
    im.paste(a, (4 + (w - a.width) // 2, 4 + pad - 8), a)
    im.paste(b, (4 + (w - b.width) // 2, 4 + pad + a.height - 6), b)
    if im.width > w_max:
        k = w_max / im.width
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return im


def make(W, H, safe, path, char_h, avoid_safe=True):
    random.seed(7)
    im = sky(W, H)
    d = ImageDraw.Draw(im)
    for _ in range(9):
        cloud(d, random.uniform(-80, W - 100), random.uniform(H * 0.05, H * 0.55), random.uniform(0.7, 1.4))
    sx0, sy0, sx1, sy1 = safe
    # drapeaux decoratifs autour (hors de la zone sure pour la banniere YouTube)
    fw = int(char_h * (0.55 if avoid_safe else 0.36))
    cx, cy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    t = title((sx1 - sx0) * 0.62)
    gh, kh = char_h, char_h * 0.8
    gw, kw = gh * 434 / 558, kh
    if avoid_safe:
        boxes = [(sx0, sy0, sx1, sy1)]
    else:
        boxes = [(cx - t.width / 2, cy - t.height / 2, cx + t.width / 2, cy + t.height / 2),
                 (cx - t.width / 2 - gw * 0.95, cy - gh / 2, cx - t.width / 2 + gw * 0.05, cy + gh / 2),
                 (cx + t.width / 2 - kw * 0.05, cy - kh / 2, cx + t.width / 2 + kw * 0.95, cy + kh / 2)]
    spots = []
    for i in range(14 if avoid_safe else 12):
        for _ in range(40):
            x = random.uniform(30, W - fw - 30)
            y = random.uniform(20, H - fw - 20)
            if any(not (x + fw < b0 - 20 or x > b2 + 20 or y + fw < b1 - 20 or y > b3 + 20) for b0, b1, b2, b3 in boxes):
                continue
            if all(abs(x - a) > fw * 1.15 or abs(y - b) > fw * 0.85 for a, b in spots):
                spots.append((x, y))
                break
    for i, (x, y) in enumerate(spots):
        fc = flag_card(FLAGS[i % len(FLAGS)], fw).rotate(random.uniform(-12, 12), resample=Image.BICUBIC,
                                                         expand=True)
        im.paste(fc, (int(x), int(y)), fc)
    # titre au centre, Grip a gauche, Kik a droite
    im.paste(t, (int(cx - t.width / 2), int(cy - t.height / 2)), t)
    g = FC.grip_face("smug", 0, False, (0.5, 0.0))
    k = FC.kik_face("excited", 2, False, (-0.5, 0.0))
    gs = char_h / g.height
    ks = char_h * 0.8 / k.height
    g = g.resize((int(g.width * gs), int(g.height * gs)), Image.LANCZOS)
    k = k.resize((int(k.width * ks), int(k.height * ks)), Image.LANCZOS)
    gx = int(cx - t.width / 2 - g.width * 0.95)
    kx = int(cx + t.width / 2 - k.width * 0.05)
    im.paste(g, (gx, int(cy - g.height / 2)), g)
    im.paste(k, (kx, int(cy - k.height / 2 + char_h * 0.08)), k)
    im.save(path, quality=93)
    print(path, im.size)


if __name__ == "__main__":
    make(2560, 1440, (507, 508, 2053, 931), "/home/claude/livrer/Banniere YouTube Kik vs Grip.jpg", 400)
    make(1640, 624, (250, 60, 1390, 564), "/home/claude/livrer/Couverture Facebook Kik vs Grip.jpg", 330,
         avoid_safe=False)
