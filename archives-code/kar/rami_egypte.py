#!/usr/bin/env python3
"""Rami, Rima et Ramzo : « fouille dans le drapeau de l'Egypte », 4 drapeaux caches. Prototype ~40 s, 9:16.

Decor facon Kik vs Grip (ciel, nuages, sol en briques), persos 3D animes (regards, parole, expressions, sauts),
Ramzo se transforme en loupe. Usage : python rami_egypte.py out.mp4 [--stills t1,t2,...]
"""
import json
import math
import os
import re
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core_ar as C  # noqa: E402
from core_ar import (W, H, FPS, SR, ar_text, paste_c, clamp, ease, back, lerp, ramp, flag_view, real_flag, framed,  # noqa: E402
                     EAGLE, EH, YEL, INK, WHITE, RED, GREEN_OK, F_TITLE, F_BODY, kg)
import persos as P  # noqa: E402
import persos3d as Q  # noqa: E402
sys.path.insert(0, "/home/claude/kikvsgrip")
import kikgrip as kg  # noqa: E402

SX, SY, SW, SH = C.SX, C.SY, C.SW, C.SH          # le drapeau : 90, 310, 900, 600
PY = SY + SH / 2                                   # centre des popups
GROUND = 1655
NAVY_T = (32, 51, 84)

# ---------------------------------------------------------------- le texte et les voix
# Kik et Grip en arabe : « rima » = Grip (gauche), « rami » = Kik (droite). Plus de Ramzo : la loupe est un objet.
cfg = json.load(open("/home/claude/kikvsgrip/voix/kik_ar/egypte.json", encoding="utf-8"))  # textes sans [tags]
SPK = [r[1] for r in cfg["repliques"]]
NOM = cfg["noms"]
LINES = [r[2] for r in cfg["repliques"]]
IDS = [f"{r[0]}_{r[1]}" for r in cfg["repliques"]]
VO = [np.load(os.path.join(HERE, i + ".npy")) for i in IDS]
DUR = [len(v) / SR for v in VO]
GAP = [0.15, 0.1, 0.1, 0.2, 0.25, 0.1, 0.3, 0.1, 0.4, 0.15, 0.1, 0.4, 1.3, 0.3, 0.2, 1.5]
S, E = [], []
_t = 0.35
for i, d in enumerate(DUR):
    S.append(_t)
    E.append(_t + d)
    _t += d + GAP[i]
TOTAL = _t
NF = int(TOTAL * FPS)


def pause_end(i):
    """Fin de la plus longue pause au milieu de la replique (le « ... » avant le nom du pays)."""
    v = VO[i]
    hop = SR // 100
    env = np.array([np.abs(v[k:k + hop]).max() for k in range(0, len(v) - hop, hop)])
    quiet = env < 0.06 * env.max()
    best, run, start = (0, 0), 0, 0
    for k, q in enumerate(quiet):
        if q:
            if run == 0:
                start = k
            run += 1
        else:
            if run > best[1] and start > 10:
                best = (start, run)
            run = 0
    if best[1] >= 8:
        return (best[0] + best[1]) * hop / SR
    return DUR[i] * 0.62


# ---------------------------------------------------------------- moments cles
TR0 = S[3] + 0.05                    # Ramzo devient la loupe
CROP0 = S[4] + 0.1
R_ID = S[4] + pause_end(4) + 0.05
R_MC = S[5] + pause_end(5) + 0.05
ROT0 = S[7] + 0.35
R_PL = S[7] + pause_end(7) + 0.05
ROT1 = R_PL - 0.3
POP_CLOSE1 = E[8] + 0.25
MAG0, MAG1 = S[9] + 0.15, S[11] - 0.1
Z0, Z1 = S[9] + 0.9, S[10] + 0.2
ZOUT0, ZOUT1 = S[11] - 0.05, S[11] + 0.4
FLY0, FLY1 = S[11] + 0.35, E[11] + 0.45
R_YE = S[12] + 0.2
POP_CLOSE3 = E[12] + 0.9
BACK0, BACK1 = POP_CLOSE3 + 0.05, POP_CLOSE3 + 0.6
TRB = BACK1 - 0.05                   # la loupe redevient Ramzo
GRID0 = S[13] - 0.05
FOLLOW0, TAP = S[15] - 0.35, S[15] + 0.55
SLOT_FILL = {0: S[5] + 0.05, 1: S[7] + 0.05, 2: POP_CLOSE1, 3: POP_CLOSE3}
HITS = [R_ID, R_MC, R_PL, R_YE, GRID0 + 0.3, TAP]
REVEALS = [R_ID, R_MC, R_PL, R_YE]


# ---------------------------------------------------------------- la voix de chacun (pour la bouche)
def place_voice():
    out = np.zeros(int((TOTAL + 1) * SR), np.float32)
    per = {k: np.zeros_like(out) for k in ("rima", "rami", "ramzo")}
    for i, v in enumerate(VO):
        j = int(S[i] * SR)
        out[j:j + len(v)] += v
        per[SPK[i]][j:j + len(v)] += v
    return out, per


VOICE, PER = place_voice()
_hop = SR // FPS


def env_of(sig):
    e = np.array([np.sqrt(np.mean(sig[k * _hop:(k + 1) * _hop] ** 2) + 1e-12) for k in range(NF + 4)])
    if not (e > 0.01).any():
        return np.zeros_like(e)
    e = np.clip(e / (np.percentile(e[e > 0.01], 85) + 1e-6), 0, 1.3)
    sm = np.zeros_like(e)   # un peu lisse, pour que la bouche ne tremble pas
    for k in range(1, len(e)):
        sm[k] = sm[k - 1] + (0.75 if e[k] > sm[k - 1] else 0.45) * (e[k] - sm[k - 1])
    return sm


ENV = {k: env_of(v) for k, v in PER.items()}


def speaking(t, pad=0.0):
    for i in range(len(S)):
        if S[i] - pad <= t < E[i] + pad:
            return i
    return None


def last_line(t):
    k = None
    for i in range(len(S)):
        if S[i] <= t:
            k = i
    return k


# ---------------------------------------------------------------- decor : ciel, collines, nuages, sol en briques
def bg_build():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([86, 164, 236]), np.array([205, 236, 255])
    arr = np.zeros((H, W, 3), np.float32)
    for k in range(3):
        arr[..., k] = top[k] * (1 - y) + bot[k] * y
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - 880) / 520) ** 2 + ((yy - 180) / 420) ** 2))
    arr += glow[..., None] * np.array([40, 30, 5])
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    # collines au loin
    for (cx, cy, rx, ry, col) in ((180, 1640, 420, 230, (140, 205, 120)), (760, 1660, 520, 260, (120, 192, 104)),
                                  (1100, 1630, 300, 170, (150, 210, 128))):
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col + (255,))
    # sol
    d.rectangle((0, GROUND, W, H), fill=(150, 92, 52, 255))
    for row, yv in enumerate(range(GROUND + 34, H, 56)):
        d.line([(0, yv), (W, yv)], fill=(112, 66, 36, 255), width=5)
        off = 0 if row % 2 else 60
        for x in range(-off, W, 120):
            d.line([(x, yv), (x, yv + 56)], fill=(112, 66, 36, 255), width=5)
    d.rectangle((0, GROUND, W, GROUND + 34), fill=(98, 190, 70, 255))
    d.rectangle((0, GROUND + 28, W, GROUND + 38), fill=(70, 150, 50, 255))
    for x in range(0, W, 26):   # brins d'herbe
        d.polygon([(x, GROUND + 2), (x + 8, GROUND - 14), (x + 14, GROUND + 2)], fill=(110, 200, 80, 255))
    # cadre du drapeau
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((SX - 16, SY - 16 + 18, SX + SW + 16, SY + SH + 16 + 18), 30, fill=(20, 40, 80, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(im).rounded_rectangle((SX - 16, SY - 16, SX + SW + 16, SY + SH + 16), 30, fill=NAVY_T + (255,))
    ImageDraw.Draw(im).rounded_rectangle((SX - 8, SY - 8, SX + SW + 8, SY + SH + 8), 22, fill=(255, 255, 255, 255))
    return im


BG = bg_build()


def cloud_sprite(w):
    im = Image.new("RGBA", (w + 40, int(w * 0.62) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for dx, dy, r in ((0.22, 0.62, 0.2), (0.45, 0.42, 0.27), (0.7, 0.58, 0.22), (0.5, 0.68, 0.22)):
        d.ellipse((20 + w * (dx - r), 20 + w * (dy - r) * 0.9, 20 + w * (dx + r), 20 + w * (dy + r) * 0.9), fill=(255, 255, 255, 235))
    return im.filter(ImageFilter.GaussianBlur(1.2))


CLOUDS = [(cloud_sprite(260), 1090, 0.9, 6), (cloud_sprite(200), 1180, 0.7, -9), (cloud_sprite(150), 1010, 0.5, 4)]


# ---------------------------------------------------------------- petits outils
def bump(t, times, dur=0.45):
    return C.bump(t, times, dur)


def uv_to_screen(u, v, view):
    u0, v0, u1, v1 = view
    return SX + (u - u0) / (u1 - u0) * SW, SY + (v - v0) / (v1 - v0) * SH


def crop_rect(ratio):
    v0, v1 = 1 / 3 - 1 / 6, 1 / 3 + 1 / 6
    u0 = 0.035
    return (u0, v0, u0 + (v1 - v0) * SH * ratio / SW, v1)


CR_ID, CR_MC, CR_PL = crop_rect(1.5), crop_rect(1.25), crop_rect(1.6)
NAMES = {"id": "إِنْدُونِيسْيَا", "mc": "مُونَاكُو", "pl": "بُولَنْدَا", "ye": "اليَمَن"}
SLOTS_X = [804, 612, 420, 228]
SLOT_Y = 222


def hud(img, t):
    # titre
    pop = back((t - 0.05) / 0.4)
    if pop > 0.02:
        tx = ar_text("فَتِّشْ فِي عَلَمِ مِصْرَ", 64, YEL, path=F_TITLE, stroke=0, shadow=False)
        pill = Image.new("RGBA", (tx.width + 70, 104), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle((3, 3, pill.width - 4, 100), 50, fill=NAVY_T + (255,), outline=(255, 255, 255, 255), width=6)
        pill.alpha_composite(tx, (35, (104 - tx.height) // 2 + 4))
        paste_c(img, pill, 540, 98, scale=max(0.02, pop))
    codes = ["id", "mc", "pl", "ye"]
    for k in range(4):
        a = clamp((t - 0.25 - 0.08 * k) / 0.3)
        if a <= 0:
            continue
        x = SLOTS_X[k]
        filled = t >= SLOT_FILL[k] + 0.55
        box = Image.new("RGBA", (150, 100), (0, 0, 0, 0))
        bd = ImageDraw.Draw(box)
        bd.rounded_rectangle((2, 2, 147, 97), 18, fill=(255, 255, 255, 90), outline=(255, 255, 255, 230), width=5)
        if not filled:
            paste_c(box, ar_text("؟", 60, NAVY_T, path=F_TITLE, stroke=0, shadow=False), 75, 52)
        paste_c(img, box, x, SLOT_Y, scale=back(a), alpha=a)
        if filled:
            k2 = (t - SLOT_FILL[k] - 0.55) / 0.3
            paste_c(img, C.slot_flag(codes[k], 72), x, SLOT_Y, scale=0.6 + 0.4 * back(k2))
            if k2 < 1:
                L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                C.star_burst(L, x, SLOT_Y, k2 * 1.5, n=8, rad=110)
                img.alpha_composite(L)


def piece_img(box, h, eagle=1.0):
    u0, v0, u1, v1 = box
    w = int(round(h * (u1 - u0) * SW / ((v1 - v0) * SH)))
    return flag_view(u0, v0, u1, v1, w, h, eagle=eagle)


def popup(img, t, piece, real, name, t_in, t_real, t_out, piece_rot=0.0):
    if t < t_in or t >= t_out + 0.5:
        return
    a_in = clamp((t - t_in) / 0.35)
    a_out = 1 - clamp((t - t_out) / 0.45)
    img.alpha_composite(Image.new("RGBA", (W, H), (10, 20, 50, int(150 * a_in * a_out))))
    p = framed(piece, border=8)
    if abs(piece_rot) > 0.1:
        p = p.rotate(piece_rot, resample=Image.BICUBIC, expand=True)
    cx_piece = lerp(540, 290, ease((t - t_real) / 0.35)) if real is not None else 540
    paste_c(img, p, cx_piece, PY, scale=max(0.02, back(a_in)) * (0.6 + 0.4 * a_out), alpha=a_out)
    if real is not None and t >= t_real:
        k = clamp((t - t_real) / 0.35)
        paste_c(img, framed(real, border=8), lerp(1150, 790, ease(k)), PY, alpha=a_out)
        paste_c(img, ar_text("=", 120, WHITE, path=F_BODY, stroke=8), 540, PY, scale=back(k), alpha=a_out * k)
        kk = clamp((t - t_real - 0.15) / 0.3)
        paste_c(img, ar_text(name, 100, YEL, path=F_TITLE, stroke=11), 540, PY + 215, scale=max(0.02, back(kk)), alpha=a_out)
        ok = Image.new("RGBA", (110, 110), (0, 0, 0, 0))
        od = ImageDraw.Draw(ok)
        od.ellipse((4, 4, 106, 106), fill=GREEN_OK + (255,), outline=WHITE + (255,), width=6)
        od.line((30, 58, 48, 76, 82, 36), fill=WHITE + (255,), width=12, joint="curve")
        paste_c(img, ok, 905, PY - 145, scale=max(0.02, back(clamp((t - t_real - 0.3) / 0.3))), alpha=a_out)
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        C.star_burst(L, 540, PY, (t - t_real - 0.2) / 0.8, n=14, rad=330)
        img.alpha_composite(L)


# ---------------------------------------------------------------- camera du drapeau et aigle
def camera(t):
    cx, cy = 0.5, 0.5
    zmax = 2.0
    k = ramp(t, Z0, Z1) * (1 - ramp(t, ZOUT0, ZOUT1))
    z = math.exp(lerp(0, math.log(zmax), k))
    ux, uy = lerp(0.5, cx, k), lerp(0.5, cy, k)
    hw, hh = 0.5 / z, 0.5 / z
    return (ux - hw, uy - hh, ux + hw, uy + hh), z


def eagle_state(t):
    if t < FLY0:
        return 1.0, 0, 0, 0, 1.0
    if t < BACK0:
        k = ramp(t, FLY0, FLY1)
        wob = math.sin((t - FLY0) * 14) * 8 * (1 - k)
        return 1 - ramp(t, FLY1 - 0.3, FLY1), -0.75 * k ** 1.4, 0.35 * k ** 1.2, wob - 25 * k, 1 - 0.4 * k
    k = ramp(t, BACK0, BACK1)
    return k, -0.6 * (1 - k), -0.3 * (1 - k), 0, 0.6 + 0.4 * k


# ---------------------------------------------------------------- Ramzo : cube au sol ou loupe en action
HOME = (480, 1330)
POS = {"rima": 235, "rami": 845}
KS = 1.12   # taille des persos a l'ecran


def lens_pos(t):
    if FLY0 - 0.05 <= t < FLY1:
        ea, edy, edx, erot, esc = eagle_state(t)
        return SX + (0.5 + edx) * SW, SY + (0.5 + edy) * SH - 95 * esc - 120
    if FLY1 <= t < FLY1 + 0.7:
        k = back((t - FLY1) / 0.7)
        return lerp(1250, HOME[0], k), lerp(-200, HOME[1], k)
    view = (0, 0, 1, 1)
    c_id = uv_to_screen(CR_ID[2], CR_ID[1], view)
    c_mc = uv_to_screen(CR_MC[2], CR_MC[1], view)
    keys = [(0.0, HOME), (S[4], HOME), (S[4] + 0.45, (c_id[0] + 40, c_id[1] + 60)), (R_ID - 0.1, (c_id[0] + 40, c_id[1] + 60)),
            (R_ID + 0.35, HOME), (S[5] + 0.05, HOME), (S[5] + 0.45, (c_mc[0] + 40, c_mc[1] + 60)),
            (R_MC - 0.1, (c_mc[0] + 40, c_mc[1] + 60)), (R_MC + 0.35, HOME),
            (MAG0, HOME), (MAG0 + 0.45, (300, 470)), (MAG0 + 1.3, (780, 720)), (MAG0 + 2.1, (540, PY)),
            (FLY0 - 0.05, (540, PY)), (TOTAL, HOME)]
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = back((t - t0) / max(1e-6, t1 - t0), 1.2)
            x, y = lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k)
            if p0 != p1:
                y -= 80 * math.sin(math.pi * clamp((t - t0) / max(1e-6, t1 - t0)))
            return x, y
    return HOME


def is_lens(t):
    return TR0 + 0.12 <= t < TRB + 0.1


# ---------------------------------------------------------------- mise en scene : regards, poses, expressions
def head_xy(name, t):
    if name == "ramzo":
        return lens_pos(t) if is_lens(t) else (HOME[0], HOME[1])
    return POS[name], GROUND - (330 if name == "rima" else 170)


ADDR = {0: "cam", 1: "rima", 2: "ramzo", 3: "cam", 4: "flag", 5: "flag", 6: "kids", 7: "flag", 8: "cam", 9: "rima",
        10: "ramzo", 11: "cam", 12: "flag", 13: "cam", 14: "cam", 15: "cam"}


def in_reveal(t, pre=0.3, post=0.9):
    return any(r - pre <= t < r + post for r in REVEALS)


def target(name, t):
    """Ce que le perso regarde a l'instant t : 'cam', 'flag', ou un autre perso."""
    i = speaking(t, pad=0.12)
    if in_reveal(t):
        return "flag"
    if t >= GRID0 and i in (13, 14, 15):
        return "cam" if SPK[i] == name else SPK[i]
    if i is None:
        j = last_line(t)
        if j is None:
            return "cam"
        if (S[4] <= t < POP_CLOSE1) or (MAG0 <= t < FLY1):
            return "flag" if name != "ramzo" else "cam"
        i = j
    sp = SPK[i]
    if sp == name:
        a = ADDR[i]
        if a == "kids":
            return "rami" if name != "rami" else "rima"
        return a
    if i in (6, 8) and name != "ramzo" and t > S[i] + 0.25:   # ils rient et se regardent
        return "rami" if name == "rima" else "rima"
    return sp


def look_raw(name, t):
    x0, y0 = head_xy(name, t)
    tg = target(name, t)
    if tg == "cam":
        return 0.0, (0.0, 0.0)
    if tg == "flag":
        tx, ty = (540, PY) if not is_lens(t) or name == "ramzo" else lens_pos(t)
        if name != "ramzo" and is_lens(t) and S[4] <= t < FLY1 and not in_reveal(t):
            tx, ty = lens_pos(t)
    else:
        tx, ty = head_xy(tg, t)
    dx, dy = tx - x0, ty - y0
    yaw = clamp(dx * 0.07, -30, 30)
    return yaw, (clamp(dx / 420, -1, 1), clamp(dy / 650, -1, 1))


def look(name, t):
    ys, gx, gy = 0.0, 0.0, 0.0
    ws = (0.35, 0.25, 0.2, 0.12, 0.08)
    for w_, dt in zip(ws, (0, 0.05, 0.1, 0.16, 0.24)):
        y, (a, b) = look_raw(name, t - dt)
        ys += w_ * y
        gx += w_ * a
        gy += w_ * b
    return ys, (gx, gy)


def blink_at(t, seed):
    rng = np.random.default_rng(seed)
    times = np.cumsum(rng.uniform(2.0, 4.2, 40))
    return any(0 <= t - x < 0.11 for x in times)


def kid_direction(name, t, fi):
    i = speaking(t)
    talking = i is not None and SPK[i] == name
    env = ENV[name][min(fi, len(ENV[name]) - 1)] if talking else 0.0
    expr, pose = "happy", "idle"
    # poses de chaque replique
    point = "point_r" if name == "rima" else "point_l"
    think = "think_r" if name == "rima" else "think_l"
    if talking:
        expr = "excited"
        if i in (4, 7, 10) and name == "rima":
            pose = point
        if i == 5 and name == "rami":
            pose = point
        if i in (1, 9) and name == "rami":
            pose, expr = think, ("doubt" if i == 1 else "think")
        if i == 0:
            pose = point
        if i in (12, 13):
            pose = "cheer"
        if i == 14:
            pose = point
    else:
        j = last_line(t)
        if j is not None and S[j] <= t < E[j] + 0.6 and j in (6, 8) and t > S[j] + 0.15:
            expr = "laugh"
        if j == 1 and name == "rima" and t < E[1] + 0.3:
            expr = "excited"
        if j is not None and j in (9, 10) and t < S[11]:
            expr = "think" if name == "rima" else expr
        if j == 11 and t < R_YE:
            expr = "wow"
    for r in REVEALS:
        if r - 0.25 <= t < r + 0.1:
            expr = "wow"
        if r + 0.1 <= t < r + 0.95:
            pose, expr = "cheer", ("laugh" if not talking else "excited")
    if GRID0 + 0.2 <= t < GRID0 + 1.2 and not talking:
        pose, expr = "cheer", "laugh"
    yaw, gaze = look(name, t)
    blink = blink_at(t, 3 if name == "rima" else 8) and expr not in ("laugh", "wow")
    # corps : respiration, parole, sauts
    jump = 0.0
    for r in REVEALS + [GRID0 + 0.25]:
        dt = t - (r + 0.1)
        if 0 <= dt < 0.5:
            jump = max(jump, math.sin(math.pi * dt / 0.5))
    pre = any(0 <= (r + 0.1) - t < 0.08 for r in REVEALS)
    sy = 1 + 0.012 * math.sin(t * 2 * math.pi * 0.45 + (1 if name == "rami" else 0)) - 0.035 * env
    sx = 1 + 0.02 * env
    if pre:
        sy, sx = 0.92, 1.06
    elif jump > 0:
        sy, sx = 1 + 0.06 * jump, 1 - 0.03 * jump
    lean = 0.0
    if talking:
        tg = target(name, t)
        if tg in ("rima", "rami", "ramzo"):
            lean = -3.5 if head_xy(tg, t)[0] > POS[name] else 3.5
    if expr == "laugh":
        lean += 2.0 * math.sin(t * 22)
    roll = -gaze[0] * 5 + (3 * math.sin(t * 9) * env if talking else 0)
    head_dy = -6 * env + (2 * math.sin(t * 26) if expr == "laugh" else 0)
    return dict(yaw=yaw, pose=pose, expr=expr, mouth=min(1.0, env * 1.1), blink=blink, gaze=gaze, roll=roll,
                head_dy=head_dy, sx=sx, sy=sy, jump=jump * 95, lean=lean)


_SPR = {}


def kik_spr(expr, look):
    k = ("k", expr, round(look[0], 1), round(look[1], 1))
    if k not in _SPR:
        _SPR[k] = kg.kik_sprite(expr, (round(look[0], 1), round(look[1], 1)), None)
    return _SPR[k]


def grip_spr(expr, look):
    k = ("g", expr, round(look[0], 1), round(look[1], 1))
    if k not in _SPR:
        _SPR[k] = kg.grip_sprite(expr, (round(look[0], 1), round(look[1], 1)), None)
    return _SPR[k]


FLAG_LINES = (4, 5, 7, 10, 12)


def char_state(name, t, fi):
    i = speaking(t)
    talking = i is not None and SPK[i] == name
    env = ENV[name][min(fi, len(ENV[name]) - 1)] if talking else 0.0
    jump = 0.0
    for r in REVEALS + [GRID0 + 0.25]:
        dt = t - (r + 0.1)
        if 0 <= dt < 0.5:
            jump = max(jump, math.sin(math.pi * dt / 0.5))
    rev = any(r - 0.1 <= t < r + 0.9 for r in REVEALS)
    j = last_line(t)
    if name == "rami":                       # Kik
        expr = "happy" if talking else "determined"
        if rev:
            expr = "cheer"
        if j == 9 and not talking and t < S[10]:
            expr = "shocked"
        if i is not None and SPK[i] == "rima":
            look = (-0.7, -0.1)
        elif talking and i in FLAG_LINES:
            look = (-0.4, -0.9)
        elif talking and i == 15:
            look = (0.0, 0.0)
        else:
            look = (-0.4, -0.6)
        if rev:
            look = (-0.3, -0.9)
    else:                                    # Grip
        expr = "squint" if talking else "grumpy"
        if talking and i in (0, 2):
            expr = "smug"
        if talking and i == 6:
            expr = "panicked"
        if (talking and i == 8) or (ROT0 <= t < R_PL + 0.4):
            expr = "dizzy"
        if talking and i == 13:
            expr = "grumpy"
        if rev and not talking:
            expr = "panicked"
        look = (0.6, 0.0)
        if rev or (talking and i in (9,)):
            look = (0.3, -0.8)
        if talking and i == 14:
            look = (0.1, 0.1)
    return dict(talking=talking, env=env, jump=jump, expr=expr, look=look, rev=rev)


def draw_kid(img, name, t, fi):
    d = char_state(name, t, fi)
    x = POS[name]
    jump_px = d["jump"] * (110 if name == "rami" else 70)
    sh = Image.new("RGBA", (320, 70), (0, 0, 0, 0))
    k = 1 - 0.4 * d["jump"]
    ImageDraw.Draw(sh).ellipse((160 - 120 * k, 35 - 17 * k, 160 + 120 * k, 35 + 17 * k), fill=(30, 40, 30, int(95 * k)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (int(x - 160), int(GROUND + 6 - 35)))
    if name == "rami":   # Kik, le ballon
        kb = (20 * abs(math.sin(t * 10)) + 18 * d["env"]) if d["talking"] else 8 * abs(math.sin(t * 5))
        kr = 0.6
        sq = 1 + 0.07 * d["env"]
        kg.place(img, kik_spr(d["expr"], d["look"]), kg.KIK_C, (x, GROUND - kg.KIK_R * kr - kb - jump_px),
                 kr * sq, kr / sq, 4 * math.sin(t * 6) + (8 * math.sin(t * 22) if d["expr"] == "cheer" else 0))
    else:                # Grip, le gant
        gb = (14 * abs(math.sin(t * 11)) + 12 * d["env"]) if d["talking"] else 6 * abs(math.sin(t * 4))
        rage = d["expr"] == "panicked"
        gs = 0.64
        kg.place(img, grip_spr(d["expr"], d["look"]), kg.GRIP_C,
                 (x + (6 * math.sin(t * 40) if rage else 0), GROUND - (kg.GRIP_FEET - kg.GRIP_C[1]) * gs - gb - jump_px),
                 gs, gs, (8 * math.sin(t * 20) if rage else 3 * math.sin(t * 3)))
    return d


def ramzo_direction(t, fi):
    i = speaking(t)
    talking = i is not None and SPK[i] == "ramzo"
    env = ENV["ramzo"][min(fi, len(ENV["ramzo"]) - 1)] if talking else 0.0
    expr = "excited" if talking else "happy"
    if i == 8 or (ROT0 + 0.2 <= t < E[8] + 0.4):
        expr = "dizzy"
    if i == 11 or (S[11] <= t < FLY1):
        expr = "strain"
    if any(r - 0.2 <= t < r + 0.6 for r in REVEALS) and not talking:
        expr = "wow"
    yaw, gaze = look("ramzo", t)
    return dict(expr=expr, mouth=min(1.0, env * 1.1), yaw=yaw, gaze=gaze, blink=blink_at(t, 5) and expr in ("happy", "excited"))


def draw_ramzo(img, t, fi, view, ea):
    d = ramzo_direction(t, fi)
    # transformation (cube -> loupe) et retour
    flash = None
    for t0 in (TR0, TRB):
        if t0 - 0.05 <= t < t0 + 0.45:
            flash = (t - t0)
    if not is_lens(t):
        if t >= TRB + 0.1 and t < TRB + 0.4:
            pop = back((t - TRB - 0.1) / 0.3)
        elif TR0 <= t < TR0 + 0.12:
            pop = 1 - (t - TR0) / 0.12
        else:
            pop = 1.0
        bob = 12 * math.sin(t * 2 * math.pi * 0.7)
        env = d["mouth"]
        pose = "cheer" if (t >= TRB and (speaking(t) == 15 or t >= TAP)) else "idle"
        mo = d["mouth"] if d["mouth"] > 0.08 else (0.5 if d["expr"] == "wow" else 0.0)
        if d["expr"] == "dizzy":
            rv = "ramzo_spin"
        elif abs(d["yaw"]) > 8 and speaking(t) is not None:
            rv = "ramzo_34"
        else:
            rv = "ramzo_front"
        cv, _ = Q.sprite(rv, mouth=mo, blink=d["blink"])
        if rv == "ramzo_34" and d["yaw"] < 0:
            cv = cv.transpose(Image.FLIP_LEFT_RIGHT)
        sq = 1 - 0.06 * env
        cv = cv.resize((max(1, int(cv.width * (2 - sq) * pop)), max(1, int(cv.height * sq * pop))), Image.BILINEAR)
        hop = 40 * bump(t, [TAP], 0.5)

        pass
    else:
        lx, ly = lens_pos(t)
        moving = math.hypot(lx - HOME[0], ly - HOME[1]) > 5
        if not moving:
            ly -= abs(math.sin(t * 4.2)) * 14
        ly -= 50 * bump(t, HITS)
        mag = None
        if MAG0 + 0.4 <= t < FLY0 - 0.1 and ly < SY + SH:
            u, v = (lx - SX) / SW, (ly - SY) / SH
            vw = view
            uu, vv = vw[0] + u * (vw[2] - vw[0]), vw[1] + v * (vw[3] - vw[1])
            hw = (130 / SW) / 2.2 * (vw[2] - vw[0])
            hh = (130 / SH) / 2.2 * (vw[3] - vw[1])
            mag = flag_view(uu - hw, vv - hh, uu + hw, vv + hh, 300, 300, eagle=ea)
        cv0, (gx, gy), rg = P.loupe(expr=d["expr"], mouth=d["mouth"], blink=d["blink"], gaze=d["gaze"], mag=mag, face=False)

        pad = 140
        cv = Image.new("RGBA", (cv0.width + 2 * pad, cv0.height + 2 * pad), (0, 0, 0, 0))
        cv.alpha_composite(cv0, (pad, pad))
        gx, gy = gx + pad, gy + pad
        wob = 4 * math.sin(t * 6)

        ang = 0.0
        if ROT0 <= t < ROT1 + 0.3:
            ang = 360 * ease((t - ROT0) / (ROT1 + 0.3 - ROT0))
        if S[8] <= t < E[8] + 0.3:
            ang = 18 * math.sin((t - S[8]) * 12)
        k = 1.0
        if TR0 + 0.12 <= t < TR0 + 0.45:
            k = back((t - TR0 - 0.12) / 0.33)
        if TRB - 0.25 <= t < TRB + 0.1:
            k = 1 - (t - (TRB - 0.25)) / 0.35
        if k > 0.02:
            if abs(ang) > 0.1 or abs(k - 1) > 0.01:
                big = Image.new("RGBA", (cv.width * 2, cv.height * 2), (0, 0, 0, 0))
                big.alpha_composite(cv, (round(cv.width - gx), round(cv.height - gy)))
                big = big.rotate(ang, resample=Image.BICUBIC, center=(cv.width, cv.height))
                if abs(k - 1) > 0.01:
                    big = big.resize((max(1, int(big.width * k)), max(1, int(big.height * k))), Image.BILINEAR)
                img.alpha_composite(big, (round(lx - big.width / 2), round(ly - big.height / 2)))
            else:
                img.alpha_composite(cv, (round(lx - gx), round(ly - gy)))
    if flash is not None and 0 <= flash < 0.45:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(L)
        p = flash / 0.45
        r = 40 + 220 * ease(p)
        dd.ellipse((HOME[0] - r, HOME[1] - r, HOME[0] + r, HOME[1] + r), fill=(255, 255, 255, int(230 * (1 - p))))
        img.alpha_composite(L.filter(ImageFilter.GaussianBlur(10)))
        L2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        C.star_burst(L2, HOME[0], HOME[1], p, col=(255, 160, 40), n=12, rad=230)
        img.alpha_composite(L2)
    return d


# ---------------------------------------------------------------- bulles de dialogue
BUBBLE_COL = {"rima": (232, 88, 40), "rami": (36, 120, 230), "ramzo": (245, 165, 0)}


def chunks(i):
    parts = [p.strip(" .") for p in re.split(r"(?<=\.\.\.)|(?<=[!؟،])\s", LINES[i]) if p.strip(" .")]
    merged = []
    for p in parts:
        if merged and len(merged[-1]) + len(p) < 28:
            merged[-1] += " " + p
        else:
            merged.append(p)
    return merged


def bubble(img, t):
    i = speaking(t, pad=0.0)
    if i is None:
        # la bulle reste un instant apres la fin
        j = last_line(t)
        if j is None or t > E[j] + 0.35:
            return
        i = j
    sp = SPK[i]
    ch = chunks(i)
    frac = (t - S[i]) / max(1e-6, DUR[i])
    tot = sum(len(c) for c in ch)
    acc, cur, c0 = 0.0, ch[-1], 0.0
    pe = pause_end(i) / DUR[i] if len(ch) > 1 else None
    if pe is not None and len(ch) == 2:
        cur, c0 = (ch[0], 0.0) if frac < pe - 0.05 else (ch[1], pe - 0.05)
    else:
        for c in ch:
            if frac < acc + len(c) / tot:
                cur, c0 = c, acc
                break
            acc += len(c) / tot
    t_chunk = S[i] + c0 * DUR[i]
    tx = ar_text(cur, 52, NAVY_T, path=F_BODY, stroke=0, shadow=False)
    if tx.width > 760:
        tx = tx.resize((760, int(tx.height * 760 / tx.width)), Image.LANCZOS)
    bw, bh = tx.width + 56, tx.height + 22
    col = BUBBLE_COL[sp]
    if sp == "ramzo" and is_lens(t):
        ax, ay = lens_pos(t)
        below = ay < 1050
        ay = ay + 190 if below else ay - 190
    elif sp == "ramzo":
        ax, ay, below = HOME[0], HOME[1] - 175, False
    else:
        ax, ay, below = POS[sp], GROUND - (560 if sp == "rima" else 400), False
    cx = clamp(ax, bw / 2 + 24, W - bw / 2 - 24)
    cy = ay + bh / 2 + 26 if below else ay - bh / 2 - 26
    B = Image.new("RGBA", (bw + 40, bh + 80), (0, 0, 0, 0))
    bd = ImageDraw.Draw(B)
    ox, oy = 20, 40
    bd.rounded_rectangle((ox + 4, oy + 8, ox + bw + 4, oy + bh + 8), 30, fill=(0, 0, 0, 50))
    tail_x = clamp(ax - cx + bw / 2, 50, bw - 50) + ox
    if below:
        bd.polygon([(tail_x - 22, oy + 4), (tail_x + 22, oy + 4), (tail_x + 4, oy - 34)], fill=col + (255,))
    else:
        bd.polygon([(tail_x - 22, oy + bh - 4), (tail_x + 22, oy + bh - 4), (tail_x + 4, oy + bh + 34)], fill=col + (255,))
    bd.rounded_rectangle((ox, oy, ox + bw, oy + bh), 30, fill=(255, 255, 255, 255), outline=col + (255,), width=7)
    B.alpha_composite(tx, (ox + 28, oy + 11))
    popk = 0.85 + 0.15 * back((t - t_chunk) / 0.22) if t - t_chunk < 0.22 else 1.0
    a = clamp((E[i] + 0.35 - t) / 0.15)
    paste_c(img, B, cx, cy + (8 if below else -8), scale=popk, alpha=a)


# ---------------------------------------------------------------- une image
STAGE = {}


def frame(t, fi):
    img = BG.copy()
    for spr, y, speed, ph in CLOUDS:   # nuages qui passent
        x = (ph * 97 + t * speed * 22) % (W + 400) - 200
        img.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))
    view, z = camera(t)
    ea, edy, edx, erot, esc = eagle_state(t)
    flying = FLY0 <= t < BACK1
    key = (tuple(round(x, 5) for x in view), 0 if flying else round(ea, 3))
    if STAGE.get("k") != key:
        STAGE["k"] = key
        STAGE["im"] = flag_view(*view, SW, SH, eagle=0.0 if flying else ea)
    img.alpha_composite(STAGE["im"], (SX, SY))
    if flying and ea > 0.01:
        if "eagle_small" not in STAGE:
            STAGE["eagle_small"] = EAGLE.resize((int(EH * SH * EAGLE.width / EAGLE.height), int(EH * SH)), Image.LANCZOS)
        paste_c(img, STAGE["eagle_small"], SX + (0.5 + edx) * SW, SY + (0.5 + edy) * SH, scale=esc, alpha=ea, angle=erot)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    # cadre de decoupe : drapeau entier -> Indonesie
    if CROP0 - 0.05 <= t < R_ID + 0.2:
        k = ramp(t, CROP0, min(CROP0 + 1.2, R_ID - 0.15))
        box = tuple(lerp((0, 0, 1, 1)[j], CR_ID[j], k) for j in range(4))
        p0, p1 = uv_to_screen(box[0], box[1], view), uv_to_screen(box[2], box[3], view)
        dim = Image.new("RGBA", (SW, SH), (0, 0, 0, int(150 * k)))
        ImageDraw.Draw(dim).rectangle((p0[0] - SX, p0[1] - SY, p1[0] - SX, p1[1] - SY), fill=(0, 0, 0, 0))
        L.alpha_composite(dim, (SX, SY))
        C.dashed_rect(d, (p0[0], p0[1], p1[0], p1[1]), YEL + (255,), phase=t * 60)
        if k > 0.95:
            C.scissors(L, p1[0] + 10, p0[1] - 30, open_=abs(math.sin(t * 9)), scale=0.9)
    img.alpha_composite(L)

    # popup Indonesie -> Monaco -> Pologne
    hp = 220
    if R_ID - 0.35 <= t < POP_CLOSE1 + 0.5:
        if t < S[5] + 0.3:
            box, real, name, t_real = CR_ID, real_flag("id", hp), NAMES["id"], R_ID
        elif t < ROT0:
            k = ramp(t, S[5] + 0.3, R_MC - 0.15)
            box = (CR_ID[0], CR_ID[1], lerp(CR_ID[2], CR_MC[2], k), CR_ID[3])
            real, name, t_real = (real_flag("mc", hp), NAMES["mc"], R_MC) if t >= R_MC else (None, None, 0)
        else:
            k = ramp(t, ROT1, ROT1 + 0.35)
            box = (CR_ID[0], CR_ID[1], lerp(CR_MC[2], CR_PL[2], k), CR_ID[3])
            real, name, t_real = (real_flag("pl", hp), NAMES["pl"], R_PL) if t >= R_PL else (None, None, 0)
        rot = 180 * ease((t - ROT0) / (ROT1 - ROT0)) if t >= ROT0 else 0.0
        popup(img, t, piece_img(box, hp), real, name, R_ID - 0.35, t_real if real is not None else 1e9, POP_CLOSE1,
              piece_rot=rot)
    # Yemen
    if R_YE - 0.35 <= t < POP_CLOSE3 + 0.5:
        pye = flag_view(0, 0, 1, 1, int(hp * 1.5), hp, eagle=0.0)
        popup(img, t, pye, real_flag("ye", hp), NAMES["ye"], R_YE - 0.35, R_YE, POP_CLOSE3)

    # les morceaux qui volent vers leurs cases
    for k, code in enumerate(["id", "mc", "pl", "ye"]):
        t0 = SLOT_FILL[k]
        if t0 <= t < t0 + 0.55:
            q = ease((t - t0) / 0.55)
            x, y = lerp(540, SLOTS_X[k], q), lerp(PY, SLOT_Y, q) - 120 * math.sin(q * math.pi)
            paste_c(img, C.slot_flag(code, 120), x, y, scale=lerp(1.0, 0.62, q))
    hud(img, t)

    # accroche
    if t < S[2] - 0.2:
        a = clamp(t / 0.3) * (1 - ramp(t, S[2] - 0.7, S[2] - 0.2))
        badge = ar_text("٤ أَعْلَامٍ مُخَبَّأَة!", 104, WHITE, path=F_TITLE, stroke=12, stroke_fill=RED)
        paste_c(img, badge, 540, PY, scale=max(0.02, back(clamp(t / 0.4))) * (1 + 0.04 * math.sin(t * 7)), alpha=a)

    # fin : la grille des 4 drapeaux
    if t >= GRID0:
        a = clamp((t - GRID0) / 0.35)
        img.alpha_composite(Image.new("RGBA", (W, H), (10, 20, 50, int(170 * a))))
        pos = [(790, 420), (290, 420), (790, 700), (290, 700)]
        for k, code in enumerate(["id", "mc", "pl", "ye"]):
            kk = clamp((t - GRID0 - 0.15 * k) / 0.35)
            if kk <= 0:
                continue
            paste_c(img, framed(real_flag(code, 150), border=6), pos[k][0], pos[k][1], scale=max(0.02, back(kk)))
            paste_c(img, ar_text(NAMES[code], 50, YEL, path=F_TITLE, stroke=7), pos[k][0], pos[k][1] + 122, alpha=kk)

    # noms des persos au debut (sur le sol)
    if t < 3.4:
        a = clamp((t - 0.3) / 0.3) * (1 - ramp(t, 2.9, 3.4))
        for nm, x, col in ((NOM["grip"], POS["rima"], BUBBLE_COL["rima"]), (NOM["kik"], POS["rami"], BUBBLE_COL["rami"])):
            paste_c(img, ar_text(nm, 58, col, path=F_TITLE, stroke=8, stroke_fill=WHITE), x, GROUND + 120, alpha=a,
                    scale=max(0.02, back(clamp((t - 0.3) / 0.35))))

    # personnages
    draw_kid(img, "rima", t, fi)
    draw_kid(img, "rami", t, fi)
    draw_ramzo(img, t, fi, view, ea)

    C.follow_anim(img, t, 540, 1010, FOLLOW0, TAP, TOTAL + 1, size=0.9)
    bubble(img, t)
    for tp in HITS:
        dt = t - tp
        if 0 <= dt < 0.2:
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - dt / 0.2)))))
    b = bump(t, HITS, dur=0.4)
    out = img.convert("RGB")
    if b > 0.01:
        sc = 1 + 0.04 * b
        big = out.resize((int(W * sc), int(H * sc)), Image.BILINEAR)
        ox = (big.width - W) / 2 + 12 * b * math.sin(t * 70)
        oy = (big.height - H) / 2 + 9 * b * math.cos(t * 63)
        out = big.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    return out


# ---------------------------------------------------------------- son
def sound_events():
    ch = C.chime
    ev = [(0.05, "pop", 0.5), (0.3, "boop", 0.35), (0.45, "boop", 0.35), (0.6, "boop", 0.35), (0.75, "boop", 0.35),
          (TR0, "poof", 0.6), (TR0 + 0.05, ch(), 0.5), (TR0 + 0.15, "boing", 0.35),
          (CROP0, "whoosh", 0.45), (CROP0 + 1.0, "scratch", 0.35), (R_ID, "pop", 0.6), (R_ID + 0.15, ch(), 0.55),
          (S[5] + 0.3, "slide", 0.4), (R_MC, "pop", 0.6), (R_MC + 0.15, ch(), 0.55),
          (ROT0, "swish", 0.6), (ROT0 + 0.5, "boing", 0.4), (R_PL, "pop", 0.6), (R_PL + 0.15, ch(), 0.55),
          (MAG0, "whoosh", 0.4), (Z0, "dive", 0.4), (FLY0, "whoosh", 0.55), (FLY1 - 0.3, "poof", 0.45),
          (R_YE, "pop", 0.6), (R_YE + 0.15, ch(), 0.6), (BACK0, "swish", 0.4), (TRB, "poof", 0.5),
          (GRID0, "cheer", 0.4), (TAP, "pop", 0.6), (TAP + 0.1, ch(), 0.45)]
    for k in range(4):
        ev.append((SLOT_FILL[k] + 0.5, "boop", 0.45))
    for r in REVEALS:
        ev.append((r + 0.1, "boing", 0.25))
    return ev


def build_audio(path):
    syn = kg.Synth()
    SFX = syn.sfx()
    n = int((TOTAL + 0.5) * SR)
    m = np.zeros(n)
    for sec, sig, gain in sound_events():
        if isinstance(sig, str):
            sig = SFX[sig]
        i = int(sec * SR)
        j = min(n, i + len(sig))
        if j > i:
            m[i:j] += gain * sig[: j - i]
    mu = C.music(TOTAL + 0.5)
    fade = np.minimum(1, np.arange(len(mu)) / (0.3 * SR)) * np.minimum(1, (len(mu) - np.arange(len(mu))) / (1.0 * SR))
    hop = int(0.01 * SR)
    v = np.abs(VOICE[:len(mu)])
    env = np.array([v[k:k + hop].max() if k < len(v) else 0 for k in range(0, len(mu), hop)])
    sm = np.zeros_like(env)
    for k in range(1, len(env)):
        a = 0.5 if env[k] > sm[k - 1] else 0.04
        sm[k] = sm[k - 1] + a * (env[k] - sm[k - 1])
    duck = 1 - 0.55 * np.clip(sm / 0.15, 0, 1)
    duck = np.repeat(duck, hop)[:len(mu)]
    m[:len(mu)] += 0.36 * mu * fade * duck
    v = VOICE[:n]
    m[:len(v)] += 1.15 * v
    m = syn.norm(np.tanh(m * 1.05), 0.92)
    pcm = (m * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(pcm[:, None], 2, axis=1).tobytes())


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "rami_egypte.mp4"
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        ims = [frame(t, int(t * FPS)).resize((W // 3, H // 3)) for t in ts]
        cs = Image.new("RGB", (len(ims) * (W // 3 + 10) + 10, H // 3 + 20), (240, 240, 240))
        for k, s in enumerate(ims):
            cs.paste(s, (10 + k * (W // 3 + 10), 10))
        cs.save(out, quality=86)
        return
    if "--info" in sys.argv:
        print("TOTAL", round(TOTAL, 2), "R_ID", round(R_ID, 2), "R_MC", round(R_MC, 2), "R_PL", round(R_PL, 2),
              "R_YE", round(R_YE, 2), "GRID0", round(GRID0, 2))
        return
    tmp = out[:-4] + ".video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(NF):
        p.stdin.write(frame(fi / FPS, fi).tobytes())
        if fi % 150 == 0:
            print(f"{fi}/{NF}", flush=True)
    p.stdin.close()
    p.wait()
    wav = out[:-4] + ".wav"
    build_audio(wav)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
    os.replace(out + ".tmp.mp4", out)
    os.remove(tmp)
    os.remove(wav)
    print("ok", out, TOTAL)


if __name__ == "__main__":
    main()
