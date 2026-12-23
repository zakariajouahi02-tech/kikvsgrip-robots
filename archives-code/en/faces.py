"""Visages de Kik et Grip avec emotions, bouche qui parle et clignements.

kik_face(expr, level, blink, look) et grip_face(expr, level, blink, look) renvoient des sprites deja a
l'echelle de la video (Kik 0.55, Grip 0.62), avec leur point d'ancrage.
level : 0 bouche au repos (forme de l'emotion), 1 a 3 bouche ouverte selon le volume de la voix.
"""
import math
import sys

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, "/home/claude/kikvsgrip")
import kikgrip as kg  # noqa: E402

OUT, WHITE = kg.OUT, kg.WHITE
MOUTH_IN = (110, 20, 30, 255)
TONGUE = (240, 110, 125, 255)
KIK_SCALE, GRIP_SCALE = 0.55, 0.62
LANCZOS = Image.LANCZOS

# ---------------------------------------------------------------- emotions
# Kik : (sourcils, yeux, bouche au repos, bouche qui parle)
KIK_EXPR = {
    "happy": ("happy", "open", "smile", "d"),
    "excited": ("raised", "open", "smile", "d"),
    "curious": ("curious", "open", "o", "o"),
    "sad": ("sad", "open", "frown", "o_small"),
    "laugh": ("raised", "closed_happy", "grin", "d"),
    "shout": ("determined", "wide", "grin", "d_big"),
    "amazed": ("raised", "wide", "o", "o"),
    "mischief": ("determined", "half", "smirk", "d"),
    "disappointed": ("sad", "half", "flat", "o_small"),
}
KIK_TAGS = {"smug": "mischief", "mischievously": "mischief", "curious": "curious", "excited": "excited",
            "laughs": "laugh", "shouting": "shout", "sad": "sad", "amazed": "amazed",
            "disappointed": "disappointed", "surprised": "amazed"}

# Grip : (paupiere, pupille, sourcils, bouche au repos, bouche qui parle)
GRIP_EXPR = {
    "grumpy": ("grumpy", 20, "grumpy", "frown", "o"),
    "smug": ("smug", 20, "smug", "smile", "d"),
    "proud": ("smug", 20, "smug", "smile", "d"),
    "annoyed": ("grumpy", 20, "angry", "flat", "o"),
    "surprised": (None, 13, "surprised", "o", "o"),
    "sad": ("half", 20, "sad", "frown", "o_small"),
    "sigh": ("heavy", 20, "sad", "flat", "o_small"),
    "curious": (None, 20, "curious", "o_small", "o"),
    "shout": (None, 12, "angry", "o", "shout"),
    "deadpan": ("squint", 20, "squint", "flat", "o_small"),
}
GRIP_TAGS = {"smug": "smug", "surprised": "surprised", "sarcastic": "smug", "annoyed": "annoyed",
             "curious": "curious", "sighs": "sigh", "shouting": "shout", "deadpan": "deadpan", "proud": "proud",
             "sad": "sad", "impressed": "surprised"}

KIK_BROW = {
    "happy": ((-0.50, -0.46), (-0.14, -0.52)),
    "raised": ((-0.50, -0.58), (-0.14, -0.68)),
    "determined": ((-0.50, -0.57), (-0.12, -0.41)),
    "sad": ((-0.50, -0.44), (-0.14, -0.62)),
}


# ---------------------------------------------------------------- Kik
_KIK_BODY = None


def kik_body():
    global _KIK_BODY
    if _KIK_BODY is None:
        S, (cx, cy), R = kg.KIK_CANVAS, kg.KIK_C, kg.KIK_R
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse((cx - R - 13, cy - R - 13, cx + R + 13, cy + R + 13), fill=OUT)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(250, 250, 250, 255))
        lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(214, 220, 232, 255))
        ld.ellipse((cx - R - 55, cy - R - 60, cx + R - 55, cy + R - 60), fill=(0, 0, 0, 0))
        for (dx, dy, sz, rot) in kg.PENTS:
            pts = [(cx + dx * R + sz * R * math.cos(math.radians(-90 + 72 * k + rot)),
                    cy + dy * R + sz * R * math.sin(math.radians(-90 + 72 * k + rot))) for k in range(5)]
            ld.polygon(pts, fill=(32, 32, 36, 255))
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
        lay.putalpha(ImageChops.multiply(lay.getchannel("A"), mask))
        _KIK_BODY = Image.alpha_composite(im, lay)
    return _KIK_BODY


_CACHE = {}


def kik_face(expr="happy", level=0, blink=False, look=(0.0, 0.0)):
    key = ("k", expr, level, blink, look)
    if key in _CACHE:
        return _CACHE[key]
    brows, eyes, rest, talk = KIK_EXPR[expr]
    im = kik_body().copy()
    d = ImageDraw.Draw(im)
    (cx, cy), R = kg.KIK_C, kg.KIK_R
    ew, eh, ey = 0.21 * R, 0.27 * R, cy - 0.08 * R
    if blink and eyes != "closed_happy":
        eyes = "blink"
    for side in (-1, 1):
        x = cx + side * 0.30 * R
        if eyes == "closed_happy":
            d.arc((x - ew, ey - eh * 0.5, x + ew, ey + eh * 1.1), 200, 340, fill=OUT, width=int(0.08 * R))
            continue
        if eyes == "blink":
            kg.capsule(d, (x - ew * 0.9, ey + eh * 0.15), (x + ew * 0.9, ey + eh * 0.15), 0.07 * R, OUT)
            continue
        grow = 1.12 if eyes == "wide" else 1.0
        e_w, e_h = ew * grow, eh * grow
        d.ellipse((x - e_w - 9, ey - e_h - 9, x + e_w + 9, ey + e_h + 9), fill=OUT)
        d.ellipse((x - e_w, ey - e_h, x + e_w, ey + e_h), fill=WHITE)
        pr = 0.08 * R if eyes == "wide" else 0.12 * R
        px, py = x + look[0] * 0.08 * R, ey + look[1] * 0.12 * R
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=OUT)
        hr = 0.045 * R
        d.ellipse((px - 0.04 * R - hr, py - 0.05 * R - hr, px - 0.04 * R + hr, py - 0.05 * R + hr), fill=WHITE)
        if eyes == "half":  # paupiere du haut
            d.chord((x - e_w - 9, ey - e_h - 9, x + e_w + 9, ey + e_h + 9), 180, 360, fill=(250, 250, 250, 255))
            kg.capsule(d, (x - e_w, ey), (x + e_w, ey), 0.05 * R, OUT)
    for side in (-1, 1):
        m = 1 if side == -1 else -1
        if brows == "curious":
            (x1, y1), (x2, y2) = KIK_BROW["raised"] if side == -1 else KIK_BROW["happy"]
            if side == -1:
                y1, y2 = y1 - 0.06, y2 - 0.06
        else:
            (x1, y1), (x2, y2) = KIK_BROW[brows]
        kg.capsule(d, (cx + m * x1 * R, cy + y1 * R), (cx + m * x2 * R, cy + y2 * R), 0.085 * R, OUT)
    mw = int(0.06 * R)
    shape = talk if level > 0 else rest
    if shape == "smile":
        d.arc((cx - 0.16 * R, cy + 0.14 * R, cx + 0.16 * R, cy + 0.40 * R), 20, 160, fill=OUT, width=mw)
    elif shape == "smirk":
        d.arc((cx - 0.04 * R, cy + 0.16 * R, cx + 0.24 * R, cy + 0.38 * R), 15, 150, fill=OUT, width=mw)
    elif shape == "frown":
        d.arc((cx - 0.14 * R, cy + 0.30 * R, cx + 0.14 * R, cy + 0.50 * R), 200, 340, fill=OUT, width=mw)
    elif shape == "flat":
        kg.capsule(d, (cx - 0.11 * R, cy + 0.33 * R), (cx + 0.11 * R, cy + 0.33 * R), 0.055 * R, OUT)
    elif shape in ("grin", "d", "d_big"):
        lv = 2 if shape == "grin" else level
        big = 1.25 if shape == "d_big" else 1.0
        wid = (0.15 + 0.03 * lv) * R * big
        hgt = (0.07 + 0.07 * lv) * R * big
        top = cy + 0.17 * R
        d.chord((cx - wid, top - hgt, cx + wid, top + hgt), 0, 180, fill=MOUTH_IN, outline=OUT,
                width=int(0.035 * R))
        if hgt > 0.12 * R:
            tw = wid * 0.5
            d.chord((cx - tw, top + hgt * 0.35, cx + tw, top + hgt * 0.98), 180, 360, fill=TONGUE)
    elif shape in ("o", "o_small"):
        lv = max(level, 1 if shape == "o" else 0)
        k = 0.6 if shape == "o_small" else 1.0
        w2 = (0.06 + 0.02 * lv) * R * k
        h2 = (0.07 + 0.055 * lv) * R * k
        c2 = cy + 0.30 * R
        d.ellipse((cx - w2, c2 - h2, cx + w2, c2 + h2), fill=MOUTH_IN, outline=OUT, width=int(0.03 * R))
    out = im.resize((int(im.width * KIK_SCALE), int(im.height * KIK_SCALE)), LANCZOS)
    _CACHE[key] = out
    return out


def kik_pivot():
    return (kg.KIK_C[0] * KIK_SCALE, kg.KIK_C[1] * KIK_SCALE)


# ---------------------------------------------------------------- Grip
_GRIP_BODY = None
GRIP_BROW = {
    "grumpy": ((232, 452), (322, 480)),
    "squint": ((232, 458), (322, 488)),
    "surprised": ((234, 436), (322, 424)),
    "sad": ((232, 474), (322, 444)),
    "angry": ((232, 440), (322, 492)),
}


def grip_body():
    global _GRIP_BODY
    if _GRIP_BODY is None:
        im = Image.new("RGBA", kg.GRIP_CANVAS, (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cap = kg.capsule
        cap(d, (292, 770), (286, 850), 32, kg.DARK)
        cap(d, (408, 770), (414, 850), 32, kg.DARK)
        d.ellipse((236, 830, 306, 872), fill=kg.DARK)
        d.ellipse((394, 830, 464, 872), fill=kg.DARK)
        o = 13
        cap(d, kg.THUMB[0], kg.THUMB[1], kg.THUMB[2] + 2 * o, OUT)
        for p0, p1, w in kg.FINGERS:
            cap(d, p0, p1, w + 2 * o, OUT)
        P = kg.PALM
        d.rounded_rectangle((P[0] - o, P[1] - o, P[2] + o, P[3] + o), kg.PALM_R + o, fill=OUT)
        C = kg.CUFF
        d.rounded_rectangle((C[0] - o, C[1] - o, C[2] + o, C[3] + o), 40, fill=OUT)
        cap(d, kg.THUMB[0], kg.THUMB[1], kg.THUMB[2], kg.LIME)
        for p0, p1, w in kg.FINGERS:
            cap(d, p0, p1, w, kg.LIME)
        d.rounded_rectangle(P, kg.PALM_R, fill=kg.LIME)
        d.rounded_rectangle((470, 500, 505, 640), 17, fill=kg.LIME_D)
        for a, b in zip(kg.FINGERS, kg.FINGERS[1:]):
            ytop = max(a[1][1], b[1][1]) + 34
            pts = [((kg.finger_x(a, y) + kg.finger_x(b, y)) / 2, y) for y in (398, ytop)]
            d.line(pts, fill=OUT, width=8)
        for fg in kg.FINGERS:
            x = kg.finger_x(fg, 374)
            w = fg[2]
            d.arc((x - w * 0.28, 364, x + w * 0.28, 384), 200, 340, fill=kg.LIME_D, width=5)
        d.rounded_rectangle(C, 34, fill=kg.DARK)
        d.rectangle((C[0] + 8, 730, C[2] - 8, 750), fill=(72, 72, 72, 255))
        _GRIP_BODY = im
    return _GRIP_BODY


def grip_face(expr="grumpy", level=0, blink=False, look=(0.0, 0.0)):
    key = ("g", expr, level, blink, look)
    if key in _CACHE:
        return _CACHE[key]
    lidk, pr, browk, rest, talk = GRIP_EXPR[expr]
    im = grip_body().copy()
    d = ImageDraw.Draw(im)
    gew, geh = 50, 56
    lids = {"grumpy": (-0.05, 0.25), "smug": (-0.08, -0.08), "squint": (0.55, 0.62), "half": (0.15, 0.15),
            "heavy": (0.40, 0.40)}
    for i, (x, y) in enumerate(kg.GEYES):
        inner = 1 if i == 0 else -1
        d.ellipse((x - gew - 10, y - geh - 10, x + gew + 10, y + geh + 10), fill=OUT)
        d.ellipse((x - gew, y - geh, x + gew, y + geh), fill=WHITE)
        lid = lids.get(lidk)
        if blink:
            lid = (0.95, 0.95)
        drop = 20 if lidk in ("grumpy", "smug", "squint", "half", "heavy") else 0
        px, py = x + look[0] * 16, y + drop + look[1] * 10
        if not blink:
            d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=OUT)
            d.ellipse((px - 9, py - 11, px - 1, py - 3), fill=WHITE)
        if lid:
            yo, yi = y + lid[0] * geh, y + lid[1] * geh
            xo, xi = x - inner * (gew + 12), x + inner * (gew + 12)
            d.polygon([(xo, y - geh - 16), (xi, y - geh - 16), (xi, yi), (xo, yo)], fill=kg.LIME)
            d.line([(x - inner * gew, yo), (x + inner * gew, yi)], fill=OUT, width=11)
    if browk == "smug":
        brows = (((234, 462), (322, 466)), ((466, 438), (378, 454)))
    elif browk == "curious":
        a, b = GRIP_BROW["surprised"]
        c, e = GRIP_BROW["grumpy"]
        brows = ((a, b), ((700 - c[0], c[1]), (700 - e[0], e[1])))
    else:
        a, b = GRIP_BROW[browk]
        brows = ((a, b), ((700 - a[0], a[1]), (700 - b[0], b[1])))
    for p0, p1 in brows:
        kg.capsule(d, p0, p1, 24, OUT)
    shape = talk if level > 0 else rest
    mx, my = 350, 630
    if shape == "frown":
        d.arc((318, 622, 382, 662), 200, 340, fill=OUT, width=10)
    elif shape == "smile":
        d.arc((330, 596, 402, 634), 20, 160, fill=OUT, width=10)
    elif shape == "flat":
        d.line([(326, 632), (374, 630)], fill=OUT, width=10)
    elif shape in ("o", "o_small", "shout"):
        lv = max(level, 1)
        if shape == "o_small":
            w2, h2 = 14 + 4 * lv, 8 + 7 * lv
        elif shape == "shout":
            w2, h2 = 30 + 8 * lv, 26 + 10 * lv
        else:
            w2, h2 = 20 + 7 * lv, 12 + 11 * lv
        d.ellipse((mx - w2, my - h2, mx + w2, my + h2), fill=MOUTH_IN, outline=OUT, width=7)
        if h2 > 30:
            d.chord((mx - w2 * 0.55, my + h2 * 0.2, mx + w2 * 0.55, my + h2 * 0.95), 180, 360, fill=TONGUE)
    elif shape == "d":
        wid, hgt = 30 + 6 * level, 12 + 13 * level
        top = 612
        d.chord((mx - wid, top - hgt, mx + wid, top + hgt), 0, 180, fill=MOUTH_IN, outline=OUT, width=7)
    out = im.resize((int(im.width * GRIP_SCALE), int(im.height * GRIP_SCALE)), LANCZOS)
    _CACHE[key] = out
    return out


def grip_pivot():
    return (kg.GRIP_C[0] * GRIP_SCALE, kg.GRIP_C[1] * GRIP_SCALE)


if __name__ == "__main__":  # planche de controle
    sheet = Image.new("RGB", (1800, 1300), (120, 180, 240))
    x = 20
    for i, e in enumerate(KIK_EXPR):
        for lv in (0, 2):
            s = kik_face(e, lv, False, (0.0, 0.0))
            sheet.paste(s, (20 + (i % 9) * 195 - 110 + (lv // 2) * 0, 20 + (lv // 2) * 330), s)
    for i, e in enumerate(GRIP_EXPR):
        s = grip_face(e, 0, False, (0.0, 0.0))
        sheet.paste(s.resize((s.width // 2, s.height // 2)), (20 + i * 175, 700), s.resize((s.width // 2, s.height // 2)))
        s = grip_face(e, 2, False, (0.0, 0.0))
        sheet.paste(s.resize((s.width // 2, s.height // 2)), (20 + i * 175, 990), s.resize((s.width // 2, s.height // 2)))
    sheet.save("/tmp/faces.jpg", quality=85)
    print("ok")
