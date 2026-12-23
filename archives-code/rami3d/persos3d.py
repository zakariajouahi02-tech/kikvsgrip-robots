"""Rami, Rima et Ramzo en 3D jouet : images decoupees des planches IA, bouche et paupieres animees par-dessus."""
import json
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SPR = os.path.join(HERE, "spr")
META = json.load(open(os.path.join(SPR, "meta.json")))
# corrections a la main de la detection
META["rima_front"]["eyes"] = [[78.0, 105.0, 14, 18], [128.0, 105.0, 14, 18]]
META["rima_sit"]["eyes"] = [[116.0, 161.0, 14, 18], [179.0, 161.0, 14, 18]]

_raw = {}


def raw(name):
    if name not in _raw:
        im = Image.open(os.path.join(SPR, name + ".png")).convert("RGBA")
        if name == "rami_34":   # reste de Ramzo et de sa lueur sur le bord gauche
            a = np.array(im)
            hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV)
            bad = ((hsv[..., 0] >= 20) & (hsv[..., 0] <= 38) & (hsv[..., 1] > 90)) | ((hsv[..., 1] < 18) & (hsv[..., 2] > 235))
            bad[:, int(a.shape[1] * 0.2):] = False
            top = (hsv[..., 1] < 30) & (hsv[..., 2] > 215)
            top[int(a.shape[0] * 0.12):] = False
            bad |= top
            bad = cv2.dilate(bad.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            a[bad, 3] = 0
            n, l, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 60).astype(np.uint8), 8)
            k = 1 + int(np.argmax(st[1:, 4]))
            a[l != k, 3] = 0
            im = Image.fromarray(a)
        _raw[name] = im
    return _raw[name]


_var = {}


def _inpaint(name, what):
    key = (name, what)
    if key in _var:
        return _var[key]
    a = np.array(raw(name))
    rgb = a[..., :3].copy()
    m = META[name]
    mask = np.zeros(a.shape[:2], np.uint8)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    if what in ("nomouth", "closed_nomouth") and m["mouth"]:
        mx, my, mw, mh = m["mouth"]
        box = np.zeros_like(mask)
        cv2.ellipse(box, (int(mx), int(my)), (int(mw * 0.62) + 2, int(mh * 0.75) + 2), 0, 0, 360, 255, -1)
        dark = (hsv[..., 2] < 175).astype(np.uint8) * 255
        mask |= cv2.dilate(box & dark, np.ones((3, 3), np.uint8))
    if what in ("closed", "closed_nomouth"):
        for ex, ey, ew, eh in m["eyes"]:
            cv2.ellipse(mask, (int(ex), int(ey)), (int(ew * 0.62) + 3, int(eh * 0.62) + 3), 0, 0, 360, 255, -1)
    out = cv2.inpaint(rgb, mask, 6, cv2.INPAINT_TELEA)
    im = Image.fromarray(np.dstack([out, a[..., 3]]))
    if what in ("closed", "closed_nomouth"):
        d = ImageDraw.Draw(im)
        for ex, ey, ew, eh in m["eyes"]:
            w = max(2, int(round(ew * 0.16)))
            d.arc((ex - ew * 0.62, ey - eh * 0.45, ex + ew * 0.62, ey + eh * 0.55), 15, 165, fill=(36, 34, 66, 255), width=w)
    _var[key] = im
    return im


def head_w(name):
    a = np.array(raw(name))[..., 3] > 128
    top = a[: int(a.shape[0] * 0.42)]
    return int(top.sum(1).max())


# taille a l'ecran : meme largeur de tete quelle que soit la vue
HEAD_PX = {"rima": 246, "rami": 236}
RAMZO_PX = 232          # largeur du cube a l'ecran
SCALE = {}
for n in META:
    if n.startswith("ramzo"):
        a = np.array(raw(n))[..., 3] > 128
        widths = a.sum(1)
        SCALE[n] = RAMZO_PX / float(np.percentile(widths[widths > 0], 90))
    else:
        SCALE[n] = HEAD_PX[n.split("_")[0]] / head_w(n)
SCALE["ramzo_spin"] *= 0.8
SCALE["rami_jump"] = 1.45


def _mouth(img, m, k):
    """Bouche ouverte (k de 0 a 1), dessinee a 4x puis reduite sans halo."""
    mx, my, mw, mh = m
    sc = 4
    W, H = int(mw * 3.2), int(mw * 3.0)
    cx, cy = W / 2 * sc, H * 0.38 * sc
    lay = Image.new("RGBA", (W * sc, H * sc), (0, 0, 0, 0))
    ow = mw * (0.6 + 0.3 * k) * sc
    oh = (mh * 0.5 + mw * 0.6 * k) * sc
    top = cy - mh * 0.4 * sc
    box = (cx - ow / 2, top, cx + ow / 2, top + oh)
    rad = min(ow, oh) * 0.48
    shape = Image.new("L", lay.size, 0)
    ImageDraw.Draw(shape).rounded_rectangle(box, radius=rad, fill=255)
    inside = Image.new("RGBA", lay.size, (60, 22, 46, 255))
    if k > 0.3:
        tw, th = ow * 0.62, oh * 0.42
        ImageDraw.Draw(inside).ellipse((cx - tw / 2, top + oh - th * 1.05, cx + tw / 2, top + oh + th * 0.2), fill=(228, 98, 118, 255))
    lay.paste(inside, (0, 0), shape)
    small = lay.resize((W, H), Image.BOX)
    img.alpha_composite(small, (int(round(mx - W / 2)), int(round(my - H * 0.38))))


def sprite(name, mouth=0.0, blink=False):
    """Retourne (image RGBA a l'echelle de l'ecran, (x, y) du point d'appui)."""
    m = META[name]
    blink = blink and bool(m["eyes"]) and name not in ("rami_jump", "ramzo_spin", "ramzo_low")
    talk = mouth > 0.08 and bool(m["mouth"])
    if talk:
        im = _inpaint(name, "closed_nomouth" if blink else "nomouth").copy()
        _mouth(im, m["mouth"], min(1.0, mouth))
    elif blink:
        im = _inpaint(name, "closed").copy()
    else:
        im = raw(name).copy()
    s = SCALE[name]
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    if name.startswith("ramzo"):
        return im, (im.width / 2, im.height * 0.62)
    a = np.array(im)[..., 3] > 100
    ys, xs = np.where(a)
    bottom = ys.max()
    foot_x = xs[ys > bottom - im.height * 0.06].mean()
    return im, (float(foot_x), float(bottom))
