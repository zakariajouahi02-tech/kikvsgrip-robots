#!/usr/bin/env python3
"""Kik vs Grip : bataille de pays (deux balles-drapeaux style Kik dans une arene, fond noir).
Usage :
  python3 battle.py search A B          -> cherche une graine qui donne un match serre de 28 a 40 s
  python3 battle.py render A B SEED     -> battle_A_B.mp4 (+ son)
  STILLS=0,5,20 python3 battle.py render A B SEED -> images de controle
A et B : codes pays a 2 lettres (flag-icons), ex. br ar.
"""
import io
import math
import os
import subprocess
import sys

import cairocffi as cairo
import cairosvg
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

sys.path.insert(0, "/home/claude/kikvsgrip")
import kikgrip as kg  # noqa: E402

W, H, FPS = 1080, 1920, 30
SUB = 4
C = np.array([540.0, 1010.0])
RA = 440.0
RB = 74.0
STEER, DMG0, DMGK = 180.0, 1.0, 0.0045
FLAGS = "/home/claude/proto/ring/fi/package/flags/1x1/"
FONT = "/home/claude/kikvsgrip/fonts/LuckiestGuy-Regular.ttf"
NAMES = {"br": "BRAZIL", "ar": "ARGENTINA", "fr": "FRANCE", "de": "GERMANY", "es": "SPAIN", "it": "ITALY",
         "pt": "PORTUGAL", "gb-eng": "ENGLAND", "nl": "NETHERLANDS", "mx": "MEXICO", "ca": "CANADA",
         "jp": "JAPAN", "kr": "KOREA", "ma": "MOROCCO", "no": "NORWAY", "se": "SWEDEN", "be": "BELGIUM",
         "hr": "CROATIA", "uy": "URUGUAY", "co": "COLOMBIA", "dz": "ALGERIA", "eg": "EGYPT", "sn": "SENEGAL"}
MAINCOL = {"br": (0, 156, 59), "ar": (116, 172, 223), "fr": (0, 85, 164), "de": (221, 0, 0), "es": (198, 11, 30),
           "it": (0, 146, 70), "pt": (0, 102, 0), "gb-eng": (206, 17, 36), "nl": (255, 120, 0), "mx": (0, 104, 71),
           "ca": (255, 0, 0), "jp": (188, 0, 45), "kr": (0, 71, 160), "ma": (193, 39, 45), "no": (186, 12, 47),
           "se": (0, 106, 167), "be": (253, 218, 36), "hr": (23, 23, 150), "uy": (0, 56, 168), "co": (252, 209, 22),
           "dz": (0, 98, 51), "eg": (206, 17, 38), "sn": (0, 133, 63)}


# ---------------------------------------------------------------- simulation
def simulate(seed, max_t=60.0):
    rng = np.random.default_rng(seed)
    balls = []
    for i in range(2):
        pos = C + np.array([(-1 if i == 0 else 1) * 230.0, rng.uniform(-140, 140)])
        balls.append(dict(p=pos, v=np.zeros(2), hp=100.0, contacts=[]))
    for i in range(2):
        to = balls[1 - i]["p"] - balls[i]["p"]
        base = math.atan2(to[1], to[0]) + rng.uniform(-0.35, 0.35)
        sp = rng.uniform(560, 640)
        balls[i]["v"] = np.array([math.cos(base), math.sin(base)]) * sp
    dt = 1.0 / (FPS * SUB)
    frames, events = [], []
    t, ko = 0.0, None
    nf = 0
    while t < max_t:
        for _ in range(SUB):
            for i, b in enumerate(balls):
                if ko is None:
                    to = balls[1 - i]["p"] - b["p"]
                    to = to / max(np.linalg.norm(to), 1e-6)
                    spd = np.linalg.norm(b["v"])
                    nv = b["v"] + to * STEER * dt
                    b["v"] = nv / np.linalg.norm(nv) * spd
                b["p"] = b["p"] + b["v"] * dt
                d = b["p"] - C
                dist = np.linalg.norm(d)
                if dist + RB > RA:
                    n = d / dist
                    b["p"] = C + n * (RA - RB)
                    vn = b["v"] @ n
                    if vn > 0:
                        b["v"] = b["v"] - 2 * vn * n
                        jit = math.radians(rng.uniform(-6, 6))
                        cs, sn = math.cos(jit), math.sin(jit)
                        b["v"] = np.array([b["v"][0] * cs - b["v"][1] * sn, b["v"][0] * sn + b["v"][1] * cs])
                        sp = min(1150.0, np.linalg.norm(b["v"]) * 1.035)
                        b["v"] = b["v"] / np.linalg.norm(b["v"]) * sp
                        b["contacts"] = (b["contacts"] + [tuple(C + n * RA)])[-5:]
                        events.append(("wall", t, i, sp))
            a, b = balls
            d = b["p"] - a["p"]
            dist = np.linalg.norm(d)
            if dist < 2 * RB and ko is None:
                n = d / max(dist, 1e-6)
                rel = (a["v"] - b["v"]) @ n
                if rel > 0:
                    atk_a = max(0.0, a["v"] @ n)
                    atk_b = max(0.0, -(b["v"] @ n))
                    dmg_b = round(DMG0 + DMGK * atk_a)
                    dmg_a = round(DMG0 + DMGK * atk_b)
                    va, vb = a["v"] @ n, b["v"] @ n
                    a["v"] = a["v"] + (vb - va) * n
                    b["v"] = b["v"] + (va - vb) * n
                    a["hp"] = max(0.0, a["hp"] - dmg_a)
                    b["hp"] = max(0.0, b["hp"] - dmg_b)
                    events.append(("hit", t, dmg_a, dmg_b, tuple((a["p"] + b["p"]) / 2)))
                    if a["hp"] <= 0 or b["hp"] <= 0:
                        ko = t
                overlap = 2 * RB - dist
                a["p"] = a["p"] - n * overlap / 2
                b["p"] = b["p"] + n * overlap / 2
            t += dt
        frames.append([(tuple(x["p"]), x["hp"], list(x["contacts"])) for x in balls])
        nf += 1
        if ko is not None and t > ko + 0.05:
            break
    return frames, events, ko


def score_seed(seed):
    frames, events, ko = simulate(seed)
    if ko is None:
        return None
    hits = [e for e in events if e[0] == "hit"]
    if not hits:
        return None
    times = [0.0] + [e[1] for e in hits]
    gap = max(b - a for a, b in zip(times, times[1:]))
    hp = [100.0, 100.0]
    lead, changes = 0, 0
    for e in hits:
        hp[0] -= e[2]
        hp[1] -= e[3]
        d = np.sign(hp[0] - hp[1])
        if d != 0 and d != lead:
            if lead != 0:
                changes += 1
            lead = d
    win_hp = max(frames[-1][0][1], frames[-1][1][1])
    return dict(seed=seed, ko=round(ko, 1), first=round(hits[0][1], 2), gap=round(gap, 1), hits=len(hits),
                changes=changes, win_hp=win_hp)


# ---------------------------------------------------------------- dessins
def pil2surf(im):
    im = im.convert("RGBA")
    arr = np.array(im).astype(np.float32)
    a = arr[:, :, 3:4] / 255.0
    bgra = np.concatenate([arr[:, :, 2:3] * a, arr[:, :, 1:2] * a, arr[:, :, 0:1] * a, arr[:, :, 3:4]], axis=2)
    bgra = np.ascontiguousarray(bgra.astype(np.uint8))
    h, w = bgra.shape[:2]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    buf = np.ndarray((h, surf.get_stride() // 4, 4), np.uint8, buffer=surf.get_data())
    buf[:, :w] = bgra
    surf.mark_dirty()
    return surf


def flag_disc(code, D):
    png = cairosvg.svg2png(url=FLAGS + code + ".svg", output_width=D, output_height=D)
    return Image.open(io.BytesIO(png)).convert("RGBA")


_ball_cache = {}


def ball_sprite(code, expr="determined", look=(0.0, 0.0)):
    key = (code, expr, look)
    if key in _ball_cache:
        return _ball_cache[key]
    S = 2 * int(RB) + 40
    k = 3
    SS = S * k
    R = RB * k
    cx = cy = SS / 2
    im = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - R - 8 * k, cy - R - 8 * k, cx + R + 8 * k, cy + R + 8 * k), fill=(20, 20, 20, 255))
    fl = flag_disc(code, int(2 * R))
    mask = Image.new("L", fl.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, fl.size[0] - 1, fl.size[1] - 1), fill=255)
    im.paste(fl, (int(cx - R), int(cy - R)), mask)
    lay = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for (dx, dy, sz, rot) in kg.PENTS:
        pts = [(cx + dx * R + sz * R * math.cos(math.radians(-90 + 72 * j + rot)),
                cy + dy * R + sz * R * math.sin(math.radians(-90 + 72 * j + rot))) for j in range(5)]
        ld.polygon(pts, fill=(20, 20, 26, 70))
    sh = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - R, cy - R, cx + R, cy + R), fill=(0, 0, 0, 70))
    ImageDraw.Draw(sh).ellipse((cx - R - 40 * k, cy - R - 46 * k, cx + R - 40 * k, cy + R - 46 * k), fill=(0, 0, 0, 0))
    full = Image.new("L", (SS, SS), 0)
    ImageDraw.Draw(full).ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
    for L in (lay, sh):
        L.putalpha(ImageChops.multiply(L.getchannel("A"), full))
        im = Image.alpha_composite(im, L)
    d = ImageDraw.Draw(im)
    OUT, WH = (22, 22, 22, 255), (255, 255, 255, 255)
    ew, eh, ey = 0.21 * R, 0.27 * R, cy - 0.08 * R
    for side in (-1, 1):
        x = cx + side * 0.30 * R
        if expr == "cheer":
            d.arc((x - ew, ey - eh * 0.5, x + ew, ey + eh * 1.1), 200, 340, fill=OUT, width=int(0.09 * R))
            continue
        d.ellipse((x - ew - 0.035 * R, ey - eh - 0.035 * R, x + ew + 0.035 * R, ey + eh + 0.035 * R), fill=OUT)
        d.ellipse((x - ew, ey - eh, x + ew, ey + eh), fill=WH)
        if expr == "dizzy":
            w, a = int(0.06 * R), 0.6
            d.line((x - ew * a, ey - eh * a, x + ew * a, ey + eh * a), fill=OUT, width=w)
            d.line((x - ew * a, ey + eh * a, x + ew * a, ey - eh * a), fill=OUT, width=w)
            continue
        pr = 0.08 * R if expr == "shocked" else 0.12 * R
        px, py = x + look[0] * 0.08 * R, ey + look[1] * 0.12 * R
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=OUT)
        hr = 0.045 * R
        d.ellipse((px - 0.04 * R - hr, py - 0.05 * R - hr, px - 0.04 * R + hr, py - 0.05 * R + hr), fill=WH)
    (x1, y1), (x2, y2) = kg.KIK_BROWS.get(expr, kg.KIK_BROWS["happy"])
    for side in (-1, 1):
        m = 1 if side == -1 else -1
        kg.capsule(d, (cx + m * x1 * R, cy + y1 * R), (cx + m * x2 * R, cy + y2 * R), 0.09 * R, OUT)
    mw = int(0.065 * R)
    if expr == "determined":
        d.arc((cx - 0.04 * R, cy + 0.16 * R, cx + 0.24 * R, cy + 0.38 * R), 15, 150, fill=OUT, width=mw)
    elif expr == "cheer":
        d.chord((cx - 0.21 * R, cy + 0.05 * R, cx + 0.21 * R, cy + 0.49 * R), 0, 180, fill=(110, 20, 30, 255),
                outline=OUT, width=int(0.035 * R))
    elif expr == "shocked":
        d.ellipse((cx - 0.075 * R, cy + 0.19 * R, cx + 0.075 * R, cy + 0.41 * R), fill=(110, 20, 30, 255),
                  outline=OUT, width=int(0.03 * R))
    elif expr == "dizzy":
        pts = [(cx - 0.16 * R + j * 0.064 * R, cy + 0.32 * R + (0.035 * R if j % 2 else -0.035 * R)) for j in range(6)]
        d.line(pts, fill=OUT, width=mw, joint="curve")
    im = im.resize((S, S), Image.Resampling.LANCZOS)
    s = pil2surf(im)
    _ball_cache[key] = s
    return s


_txt_cache = {}


def text_surf(s, size, col=(255, 255, 255), stroke=10):
    key = (s, size, col, stroke)
    if key not in _txt_cache:
        f = ImageFont.truetype(FONT, size)
        b = f.getbbox(s, stroke_width=stroke)
        im = Image.new("RGBA", (b[2] - b[0] + 20, b[3] - b[1] + 20), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), s, font=f, fill=col + (255,), stroke_width=stroke,
                                stroke_fill=(15, 15, 15, 255))
        _txt_cache[key] = pil2surf(im)
    return _txt_cache[key]


def put(ctx, surf, x, y, sc=1.0, alpha=1.0, ang=0.0):
    if sc < 0.02 or alpha < 0.01:
        return
    w, h = surf.get_width(), surf.get_height()
    ctx.save()
    ctx.translate(x, y)
    if ang:
        ctx.rotate(ang)
    ctx.scale(sc, sc)
    ctx.set_source_surface(surf, -w / 2, -h / 2)
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def ease_back(x):
    x = min(1.0, max(0.0, x))
    c1 = 1.7
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ---------------------------------------------------------------- rendu
def render(A, B, seed, label="", end1="WHO FIGHTS NEXT?", end2="COMMENT 2 COUNTRIES", tag=""):
    frames, events, ko = simulate(seed)
    nko = len(frames)
    END = 4.2
    total = nko + int(END * FPS)
    cols = [tuple(v / 255 for v in MAINCOL.get(A, (255, 80, 80))), tuple(v / 255 for v in MAINCOL.get(B, (80, 160, 255)))]
    hits = [e for e in events if e[0] == "hit"]
    walls = [e for e in events if e[0] == "wall"]
    final_hp = [frames[-1][0][1], frames[-1][1][1]]
    win = 0 if final_hp[0] > final_hp[1] else 1
    los = 1 - win
    codes = [A, B]
    grip_g = pil2surf(kg.grip_sprite("grumpy").resize((231, 297), Image.Resampling.LANCZOS))
    grip_p = pil2surf(kg.grip_sprite("panicked").resize((231, 297), Image.Resampling.LANCZOS))
    stills = os.environ.get("STILLS")
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    out = None
    name = f"battle_{A}_{B}{tag}"
    if stills:
        idx = [int(float(x) * FPS) for x in stills.split(",")]
    else:
        idx = range(total)
        out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                                "-pix_fmt", "yuv420p", f"{name}_video.mp4"], stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    stars = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.5, 2.2), rng.uniform(0, 6)) for _ in range(90)]
    conf = [(rng.uniform(0, 2 * math.pi), rng.uniform(250, 900), rng.uniform(-6, 6), rng.integers(0, 3)) for _ in range(70)]
    for fi in idx:
        t = fi / FPS
        after = max(0.0, t - nko / FPS)
        f = frames[min(fi, nko - 1)]
        ctx.set_source_rgb(0, 0, 0)
        ctx.paint()
        for (sx, sy, sr, ph) in stars:
            ctx.set_source_rgba(1, 1, 1, 0.25 + 0.2 * math.sin(t * 2 + ph))
            ctx.arc(sx, sy, sr, 0, 2 * math.pi)
            ctx.fill()
        # secousse sur les coups
        shake = 0.0
        for e in hits:
            if 0 <= t - e[1] < 0.25:
                shake = max(shake, 14 * (1 - (t - e[1]) / 0.25) * (e[2] + e[3]) / 20)
        ox = shake * math.sin(t * 90)
        oy = shake * math.cos(t * 77)
        ctx.save()
        ctx.translate(ox, oy)
        # arene
        for wdt, al in ((26, 0.06), (14, 0.12), (5, 0.9)):
            ctx.set_source_rgba(1, 1, 1, al)
            ctx.set_line_width(wdt)
            ctx.arc(C[0], C[1], RA, 0, 2 * math.pi)
            ctx.stroke()
        # fils
        for i in range(2):
            if after > 0 and i == los:
                continue
            (px, py), hp, contacts = f[i]
            for k, (qx, qy) in enumerate(contacts):
                ctx.set_source_rgba(*cols[i], 0.45 + 0.11 * k)
                ctx.set_line_width(6)
                ctx.move_to(qx, qy)
                ctx.line_to(px, py)
                ctx.stroke()
                ctx.arc(qx, qy, 6, 0, 2 * math.pi)
                ctx.fill()
        # balles
        for i in range(2):
            (px, py), hp, _ = f[i]
            recent = any(0 <= t - e[1] < 0.35 and (e[2] if i == 0 else e[3]) > 0 for e in hits)
            expr = "shocked" if recent else "determined"
            sc = 1.0
            if after > 0:
                if i == los:
                    p = after / 0.7
                    if p >= 1:
                        continue
                    expr = "dizzy"
                    sc = 1 - p
                else:
                    p = min(1.0, after / 0.8)
                    k = p * p * (3 - 2 * p)
                    px, py = px + (C[0] - px) * k, py + (C[1] - py) * k
                    sc = 1 + 0.9 * ease_back(after / 0.9)
                    expr = "cheer"
            sp = ball_sprite(codes[i], expr)
            put(ctx, sp, px, py, sc)
        # confettis du perdant
        if after > 0:
            (lx, ly), _, _ = f[los]
            for (a, v, spin, ci) in conf:
                d = v * after
                x = lx + math.cos(a) * d
                y = ly + math.sin(a) * d + 300 * after * after
                al = max(0.0, 1 - after / 2.2)
                c = cols[los] if ci == 0 else ((1, 1, 1) if ci == 1 else (1, 0.85, 0.2))
                ctx.save()
                ctx.translate(x, y)
                ctx.rotate(spin * after)
                ctx.set_source_rgba(*c, al)
                ctx.rectangle(-9, -5, 18, 10)
                ctx.fill()
                ctx.restore()
        # degats
        for e in hits:
            dtt = t - e[1]
            if 0 <= dtt < 0.9:
                mx, my = e[4]
                for j, dmg in ((0, e[2]), (1, e[3])):
                    if dmg <= 0:
                        continue
                    (bx, by), _, _ = frames[min(int(e[1] * FPS), nko - 1)][j]
                    big_ = dmg >= 14
                    s = text_surf(f"-{int(dmg)}", 64 if big_ else 50, (255, 70, 70) if big_ else (255, 255, 255), 8)
                    put(ctx, s, bx, by - 110 - 90 * dtt, 0.8 + 0.4 * ease_back(dtt / 0.25), max(0.0, 1 - dtt / 0.9))
                    if big_ and dtt < 0.6:
                        put(ctx, text_surf("CRITICAL!", 46, (255, 210, 63), 8), bx, by - 190 - 60 * dtt, 1.0,
                            max(0.0, 1 - dtt / 0.6))
        ctx.restore()
        # interface
        title = "WHO WILL WIN?" if after == 0 else f"{NAMES.get(codes[win], codes[win].upper())} WINS!"
        tcol = (255, 255, 255) if after == 0 else (255, 210, 63)
        tsc = 1.0 if after == 0 else 0.6 + 0.4 * ease_back(after / 0.4)
        put(ctx, text_surf(title, 96, tcol, 12), W / 2, 230, tsc)
        if label:
            put(ctx, text_surf(label, 44, (255, 210, 63), 7), W / 2, 125, 1.0)
        for i in range(2):
            (px, py), hp, _ = f[i]
            x0 = 70 if i == 0 else W / 2 + 20
            bw = W / 2 - 90
            y0 = 360
            put(ctx, text_surf(NAMES.get(codes[i], codes[i].upper()), 46, (255, 255, 255), 7),
                x0 + bw / 2, y0, 1.0)
            ctx.set_source_rgba(1, 1, 1, 0.15)
            ctx.rectangle(x0, y0 + 40, bw, 34)
            ctx.fill()
            frac = hp / 100.0
            ctx.set_source_rgba(*cols[i], 1)
            if i == 0:
                ctx.rectangle(x0, y0 + 40, bw * frac, 34)
            else:
                ctx.rectangle(x0 + bw * (1 - frac), y0 + 40, bw * frac, 34)
            ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.9)
            ctx.set_line_width(4)
            ctx.rectangle(x0, y0 + 40, bw, 34)
            ctx.stroke()
            put(ctx, text_surf(f"{int(round(hp))} HP", 34, (255, 255, 255), 6), x0 + bw / 2, y0 + 57, 1.0)
        put(ctx, text_surf("VS", 54, (255, 210, 63), 8), W / 2, 418, 1.0)
        if t < 0.9:
            put(ctx, text_surf("FIGHT!", 130, (255, 210, 63), 14), W / 2, 1010, 0.6 + 0.6 * ease_back(t / 0.3),
                max(0.0, 1 - max(0.0, t - 0.5) / 0.4))
        # Grip l'arbitre
        gp = any(0 <= t - e[1] < 0.5 and e[2] + e[3] >= 22 for e in hits) or 0 < after < 1.2
        put(ctx, grip_p if gp else grip_g, 120, 1700 + 6 * math.sin(t * 3), 1.0)
        if after > 1.4:
            a2 = min(1.0, (after - 1.4) / 0.3)
            e1 = text_surf(end1, 70, (255, 255, 255), 10)
            fit = min(1.0, 900 / e1.get_width())
            put(ctx, e1, 600, 1540, (0.8 + 0.2 * a2) * fit, a2)
            put(ctx, text_surf(end2, 54, (255, 210, 63), 9), 600, 1630, 0.8 + 0.2 * a2, a2)
        surf.flush()
        data = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data()).copy()
        if out:
            out.stdin.write(data.tobytes())
        else:
            from PIL import Image as I
            I.fromarray(data[:, :, [2, 1, 0]]).save(f"still_{name}_{t:05.1f}.jpg", quality=88)
    if out:
        out.stdin.close()
        out.wait()
        sound(name, events, nko / FPS, total / FPS, ko)


# ---------------------------------------------------------------- son
def sound(name, events, tko, total, ko):
    SR = 44100
    n = int(total * SR) + SR
    mix = np.zeros(n, np.float32)

    def add(sig, t0, g=1.0):
        a = int(t0 * SR)
        b = min(n, a + len(sig))
        mix[a:b] += sig[: b - a] * g

    for e in events:
        if e[0] == "wall":
            sp = e[3]
            L = int(0.07 * SR)
            s = np.arange(L) / SR
            f = 600 + 0.6 * sp
            add(np.sin(2 * np.pi * f * s) * np.exp(-s * 60), e[1], 0.18)
        elif e[0] == "hit":
            L = int(0.28 * SR)
            s = np.arange(L) / SR
            thud = np.sin(2 * np.pi * (140 - 80 * s) * s) * np.exp(-s * 14)
            rs = np.random.RandomState(int(e[1] * 1000) % 9999)
            crack = rs.normal(0, 1, L) * np.exp(-s * 40)
            add(thud * 0.9 + crack * 0.35, e[1], 0.55 + 0.02 * (e[2] + e[3]))
    # petit battement de fond
    bpm = 128
    for k in range(int(tko * bpm / 60)):
        L = int(0.12 * SR)
        s = np.arange(L) / SR
        add(np.sin(2 * np.pi * (70 - 30 * s) * s) * np.exp(-s * 30), k * 60 / bpm, 0.22)
    # fanfare de victoire
    for j, m in enumerate([72, 76, 79, 84]):
        L = int(0.5 * SR)
        s = np.arange(L) / SR
        f = 440 * 2 ** ((m - 69) / 12)
        add((np.sin(2 * np.pi * f * s) + 0.3 * np.sin(4 * np.pi * f * s)) * np.exp(-s * 4), tko + 0.2 + j * 0.13, 0.2)
    mix /= max(1.0, np.abs(mix).max() / 0.9)
    import soundfile as sf
    sf.write(f"{name}.wav", mix, SR)
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", f"{name}_video.mp4", "-i", f"{name}.wav",
                           "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                           "-movflags", "+faststart", f"{name}.mp4"])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "search":
        res = []
        for sd in range(1, 400):
            r = score_seed(sd)
            if r and 26 <= r["ko"] <= 38 and r["first"] < 1.5 and r["gap"] < 3.5 and 3 <= r["win_hp"] <= 25:
                res.append(r)
        res.sort(key=lambda r: (-r["changes"], r["win_hp"]))
        for r in res[:12]:
            print(r)
        print(len(res), "graines entre 28 et 40 s")
    elif cmd == "render":
        a = sys.argv[5:] + [""] * 4
        render(sys.argv[2], sys.argv[3], int(sys.argv[4]), a[0], a[1] or "WHO FIGHTS NEXT?",
               a[2] or "COMMENT 2 COUNTRIES", a[3])
