"""Format horizontal 16:9 (1920 x 1080) pour les videos longues : ciel, bulles, positions."""
import os

import numpy as np
from PIL import Image, ImageDraw

LAND = os.environ.get("LAND") == "1"
W, H = (1920, 1080) if LAND else (1080, 1920)
CX = W // 2
GRIP_X, KIK_X = 230, W - 240


def sky_land():
    top, bot = np.array((92, 170, 255)), np.array((190, 228, 255))
    y = np.linspace(0, 1, H)[:, None]
    g = (top * (1 - y) + bot * y).astype(np.uint8)
    im = Image.fromarray(np.repeat(g[:, None, :], W, axis=1).reshape(H, W, 3))
    d = ImageDraw.Draw(im)
    for (x, yy, s) in ((120, 560, 1.0), (1560, 520, 1.3), (900, 640, 0.8), (1250, 610, 0.7)):
        for dx, dy, r in ((0, 0, 60), (55, -20, 70), (115, 0, 55)):
            d.ellipse((x + dx * s - r * s, yy + dy * s - r * s, x + dx * s + r * s, yy + dy * s + r * s), fill=(255, 255, 255))
    return im


def setup(F):
    """Adapte les bulles de dialogue (module flags_in_flag) au format horizontal."""
    if not LAND:
        return
    F.W, F.H = W, H
    F.HEADS["Grip"], F.HEADS["Kik"] = (300, 425), (KIK_X - 20, 460)
    F.BUBBLE["Grip"], F.BUBBLE["Kik"] = (330, 330), (KIK_X - 50, 360)


def ground(img, strip, t):
    """Bande de plateformes : en horizontal on garde le bas de la bande."""
    off = int(t * 260) % (strip.width - W)
    if LAND:
        sl = strip.crop((off, 200, off + W, 520))
        img.paste(sl, (0, H - 320), sl)
    else:
        sl = strip.crop((off, 0, off + W, 520))
        img.paste(sl, (0, H - 520), sl)
