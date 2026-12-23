#!/usr/bin/env python3
"""Reels de 7 secondes, deux idees opposees, sans voix (style D). Usage : python3 shorts7.py [STILLS=...]"""
import math
import os
import subprocess
import sys

import cairocffi as cairo
import cv2
import numpy as np

import anim as A

W, H, FPS, DUR = 1080, 1920, 30, 7.0
INK, WHITE, PINK, CYAN, GOLD, GREEN, RED = A.INK, A.WHITE, A.PINK, A.CYAN, A.GOLD, A.GREEN, A.RED
ORANGE = A.rgb("#ff9f43")
GREY = A.rgb("#8a93ad")


def label(c, s, x, y, size, col):
    A.txt(c, s, x, y, size, col, INK, 9)


def ease(x):
    return A.eout(x)


# ---------------------------------------------------------------- 1. motivation vs discipline
STEP_W, STEP_H, N = 84, 74, 12
X0, Y0 = 70, 1560


def step_pos(i):
    return X0 + STEP_W * (i + 0.5), Y0 - STEP_H * i


def stairs(c):
    encre = A.THEME == "encre"
    for i in range(N):
        x, y = X0 + STEP_W * i, Y0 - STEP_H * i
        c.rectangle(x, y, STEP_W + 2, H - y)
        A.fill_stroke(c, A.rgb("#ffffff") if encre else A.rgb("#2a3263"), INK, 6)
        c.rectangle(x, y, STEP_W + 2, 14)
        c.set_source_rgba(*(A.rgb("#ffd43b") if encre else A.rgb("#4b5596")))
        c.fill()
        if not encre:
            A.SS.line(c, [(x, y), (x + STEP_W + 2, y)], 4, (CYAN[0], CYAN[1], CYAN[2], 0.5))


def climber(c, t, times, rest_from=None):
    """Position sur l'escalier selon une liste de temps de saut (un saut = une marche)."""
    k = sum(1 for tt in times if tt <= t)
    x, y = step_pos(k)
    hop = 0.0
    if k < len(times) and k > 0:
        pass
    for j, tt in enumerate(times):
        if tt <= t < tt + 0.25:
            p = (t - tt) / 0.25
            xa, ya = step_pos(j)
            xb, yb = step_pos(j + 1)
            x, y = xa + (xb - xa) * p, ya + (yb - ya) * p
            hop = 40 * math.sin(p * math.pi)
    return x, y - hop, k


def scene_motivation(c, t):
    stairs(c)
    mot_times = [0.2, 0.45, 0.7, 0.95, 1.2, 1.5, 1.9]           # sprint puis s'essouffle
    dis_times = [0.4 + 0.6 * i for i in range(11)]               # une marche a la fois, sans arret
    mx, my, mk = climber(c, t, mot_times)
    dx, dy, dk = climber(c, t, dis_times)
    tired = t > 2.6
    mood_m = "sad" if tired else "happy"
    A.perso(c, mx + 14, my, mood_m, 0.42, pose="sad" if tired else "walk", t=t * 2)
    A.perso(c, dx - 14, dy, "neutral", 0.42, pose="walk" if dk < len(dis_times) else "happy", t=t * 1.4)
    if tired:
        for i in range(3):
            ph = (t * 1.5 + i * 0.33) % 1
            A.SS.circle(c, mx + 50 + 10 * i, my - 230 + 40 * ph, 7, fill=(CYAN[0], CYAN[1], CYAN[2], 1 - ph))
    label(c, "MOTIVATION", mx + 14, my - 250, 46, ORANGE)
    label(c, "DISCIPLINE", dx - 14, dy - 250, 46, CYAN)


# ---------------------------------------------------------------- 2. spend now vs save now
def coin_jar(c, cx, level, top=700, bot=1250, w=300):
    x0 = cx - w / 2
    A.rrect(c, x0, top, w, bot - top, 50)
    c.set_source_rgba(*CYAN[:3], 0.22 if A.THEME == "encre" else 0.07)
    c.fill()
    n = int(level * 40)
    rs = np.random.RandomState(3)
    for i in range(n):
        row, col = divmod(i, 5)
        x = x0 + 40 + col * 55 + rs.uniform(-6, 6)
        y = bot - 40 - row * 30 + rs.uniform(-4, 4)
        A.coin(c, x, y, 26)
    gc = (0.07, 0.07, 0.11) if A.THEME == "encre" else (1, 1, 1)
    A.rrect(c, x0, top, w, bot - top, 50)
    c.set_line_width(8)
    c.set_source_rgba(*gc, 0.9)
    c.stroke()
    A.rrect(c, x0 - 16, top - 26, w + 32, 36, 14)
    c.set_source_rgba(1, 1, 1, 0.6 if A.THEME == "encre" else 0.18)
    c.fill_preserve()
    c.set_line_width(7)
    c.set_source_rgba(*gc, 0.9)
    c.stroke()


def scene_money(c, t):
    A.SS.line(c, [(540, 300), (540, 1650)], 6, (INK[0], INK[1], INK[2], 0.35) if A.THEME == "encre" else (CYAN[0], CYAN[1], CYAN[2], 0.5))
    p = ease(t / 6.2)
    coin_jar(c, 290, 0.95 - 0.9 * p)
    coin_jar(c, 790, 0.05 + 0.9 * p)
    # gauche : il depense, sacs qui arrivent
    late = t > 4.5
    A.perso(c, 290, 1640, "sad" if late else "happy", 0.62, pose="sad" if late else "hold2", t=t)
    for i in range(min(4, int(t / 1.2) + 1)):
        A.bag(c, 120 + (i % 2) * 340, 1640 - (i // 2) * 0, 0.55, (PINK, GOLD, CYAN, GREEN)[i])
    # droite : il ajoute une piece a chaque seconde
    A.perso(c, 790, 1640, "happy" if late else "neutral", 0.62, pose="happy" if late else "hold", t=t + 1)
    ph = t % 1.0
    if t < 6.2:
        A.coin(c, 790 + 60, 560 + 200 * ph * ph, 24)
    label(c, "SPEND NOW", 290, 420, 72, PINK)
    label(c, "SAVE NOW", 790, 420, 72, CYAN)
    if late:
        with A.Pop(c, 290, 560, t, 4.5):
            label(c, "BROKE LATER", 290, 560, 60, RED)
        with A.Pop(c, 790, 560, t, 4.7):
            label(c, "FREE LATER", 790, 560, 60, GREEN)


# ---------------------------------------------------------------- 3. comfort vs growth
def couch(c, x, y):
    A.rrect(c, x - 200, y - 150, 400, 110, 30)
    A.fill_stroke(c, A.rgb("#7b5cff"), INK, 8)
    A.rrect(c, x - 230, y - 60, 460, 90, 30)
    A.fill_stroke(c, A.rgb("#9a82ff"), INK, 8)
    for sx in (-1, 1):
        A.rrect(c, x + sx * 230 - 30, y - 110, 60, 140, 24)
        A.fill_stroke(c, A.rgb("#6a4de0"), INK, 8)


def mountain_path(p):
    pts = [(600, 1600), (980, 1450), (640, 1250), (960, 1060), (700, 880), (860, 720)]
    seg = p * (len(pts) - 1)
    i = min(int(seg), len(pts) - 2)
    f = seg - i
    (xa, ya), (xb, yb) = pts[i], pts[i + 1]
    return xa + (xb - xa) * f, ya + (yb - ya) * f, xb < xa


def scene_comfort(c, t):
    A.SS.line(c, [(540, 300), (540, 1700)], 6, (INK[0], INK[1], INK[2], 0.35) if A.THEME == "encre" else (CYAN[0], CYAN[1], CYAN[2], 0.5))
    # gauche : le divan, il ne bouge pas, la lumiere baisse
    A.rrect(c, 270 - 200, 1500 - 150, 400, 110, 30)
    A.fill_stroke(c, A.rgb("#7b5cff"), INK, 8)
    A.perso(c, 270, 1475, "happy", 0.55, pose="neutral", t=t)
    couch(c, 270, 1500)
    for i in range(3):
        ph = (t * 0.6 + i * 0.33) % 1
        A.txt(c, "Z", 380 + 26 * i, 1170 - 120 * ph, 44 + 10 * i, (1, 1, 1, 1 - ph), INK, 5)
    # droite : la montagne, il grimpe jusqu'au sommet
    c.move_to(560, 1700)
    c.line_to(860, 640)
    c.line_to(1080, 1050)
    c.line_to(1080, 1700)
    c.close_path()
    A.fill_stroke(c, A.rgb("#2a3263"), INK, 8)
    c.move_to(860, 640)
    c.line_to(800, 850)
    c.line_to(860, 800)
    c.line_to(920, 860)
    c.close_path()
    c.set_source_rgba(1, 1, 1, 0.9)
    c.fill()
    p = A.clamp(t / 6.0)
    x, y, left = mountain_path(p)
    if t > 6.0:
        A.SS.line(c, [(880, 720), (880, 600)], 8, WHITE)
        c.move_to(880, 600)
        c.line_to(960, 625)
        c.line_to(880, 650)
        c.close_path()
        c.set_source_rgba(*GREEN)
        c.fill()
    A.perso(c, x, y, "happy" if t > 6.0 else "neutral", 0.42, pose="wave" if t > 6.0 else "walk",
            t=t * 1.5, flip=left)
    label(c, "COMFORT", 270, 420, 80, GREY)
    label(c, "GROWTH", 810, 420, 80, GREEN)
    if t > 5.0:
        with A.Pop(c, 270, 540, t, 5.0):
            label(c, "STAYS THE SAME", 270, 540, 50, GREY)
        with A.Pop(c, 810, 540, t, 5.2):
            label(c, "GETS STRONGER", 810, 540, 50, GREEN)


SCENES = {"motivation": scene_motivation, "argent": scene_money, "confort": scene_comfort}


def render(name, stills=None):
    A.THEME = os.environ.get("THEME", "nuit")
    BG = A.fond()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    arr = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data())
    out = None
    frames = [int(s * FPS) for s in stills] if stills else range(int(DUR * FPS))
    if not stills:
        out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                                "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                                f"/home/claude/proto/niche/s7_{name}_{A.THEME}.mp4"], stdin=subprocess.PIPE)
    for fi in frames:
        t = fi / FPS
        c.save()
        c.set_operator(cairo.OPERATOR_CLEAR)
        c.paint()
        c.restore()
        SCENES[name](c, t)
        surf.flush()
        a = arr[:, :, 3]
        base = BG.copy()
        if A.THEME != "encre":
            sm = cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5)
            gl = cv2.resize(sm, (W, H))
            base = cv2.add(base, cv2.multiply(cv2.merge([gl, gl, gl]), (1.0, 0.88, 0.35, 0), scale=1.1))
        base = cv2.add(cv2.multiply(base, cv2.merge([255 - a] * 3), scale=1 / 255.0), arr[:, :, :3])
        if out:
            out.stdin.write(base.tobytes())
        else:
            cv2.imwrite(f"s7_{name}_{A.THEME}_{t:04.1f}.jpg", base, [cv2.IMWRITE_JPEG_QUALITY, 85])
    if out:
        out.stdin.close()
        out.wait()


if __name__ == "__main__":
    st = os.environ.get("STILLS")
    for n in (sys.argv[1:] or SCENES):
        render(n, [float(x) for x in st.split(",")] if st else None)
