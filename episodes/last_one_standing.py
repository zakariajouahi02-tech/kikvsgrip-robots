#!/usr/bin/env python3
"""Prototype « WHO'S THE LAST ONE STANDING? » pour Kik vs Grip. Aucun credit, aucune voix : tout est du code.

Kik (le ballon) rebondit dans une arene ronde. 8 pays ont chacun un but, garde par un petit Grip.
But encaisse = pays elimine, son but se ferme. Le dernier debout gagne.
Idee reperee sur la page Facebook « Satisfying games 101 » (on prend l'idee, pas le format : nos personnages,
notre decor, pas d'ecusson de club).

  python3 last_one_standing.py stills      -> 6 images de controle
  python3 last_one_standing.py go          -> la video de base + les versions youtube et tiktok-facebook
Les drapeaux viennent du paquet npm flag-icons (npm i flag-icons dans /tmp/flagpkg).
"""
import io
import math
import os
import random
import subprocess
import sys
import wave

import cairosvg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(HERE, "longues"))
import kikgrip as K
import carton_subscribe as CS

FLAGS = "/tmp/flagpkg/node_modules/flag-icons/flags/4x3"
ANTON = os.path.join(ROOT, "recettes/fonts/Anton-Regular.ttf")
W, H, FPS = 1080, 1920, 30
C = (540, 880)                   # centre de l'arene
R = 372                          # rayon interieur du mur
BR = 34                          # rayon du ballon
PAYS = [("gb", "UK"), ("ph", "PHILIPPINES"), ("id", "INDONESIA"), ("de", "GERMANY"),
        ("ca", "CANADA"), ("my", "MALAYSIA"), ("in", "INDIA"), ("br", "BRAZIL")]
N = len(PAYS)
COULEURS = [(255, 222, 23), (255, 120, 40), (226, 30, 45), (200, 60, 200), (90, 110, 255), (40, 190, 255), (40, 210, 140), (150, 220, 50)]
OUT, WHITE, RED, YEL = (17, 17, 17), (255, 255, 255), (226, 30, 45), (255, 222, 23)
SEED = int(os.environ.get("SEED", "0"))


def font(size):
    return ImageFont.truetype(ANTON, size)


def flag(code, w, h):
    png = cairosvg.svg2png(url=os.path.join(FLAGS, code + ".svg"), output_width=w * 2, output_height=h * 2)
    return Image.open(io.BytesIO(png)).convert("RGBA").resize((w, h), Image.LANCZOS)


def badge(code, w, h, out=False):
    fl = flag(code, w, h)
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w + 15, h + 15), radius=14, fill=OUT)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=9, fill=255)
    if out:
        g = fl.convert("L").point(lambda v: int(v * 0.55 + 40))
        fl = Image.merge("RGBA", (g, g, g, fl.getchannel("A")))
    im.paste(fl, (8, 8), mask)
    if out:
        d.line((14, 14, w + 2, h + 2), fill=RED, width=11)
        d.line((w + 2, 14, 14, h + 2), fill=RED, width=11)
    return im


def texte(d, xy, t, size, fill, stroke=8, anchor="mm"):
    d.text(xy, t, font=font(size), fill=fill, stroke_width=stroke, stroke_fill=OUT, anchor=anchor)


# ---------------------------------------------------------------- simulation
def ang(i):
    return -90 + i * 360 / N


def diff(a, b):
    return (a - b + 180) % 360 - 180


def config(pays):
    """Change les pays en jeu (2 a 8)."""
    global PAYS, N
    PAYS, N = list(pays), len(pays)


def simule(seed, reste=1, g0=12.0, ks0=26.0):
    """Joue la partie jusqu'a ce qu'il reste `reste` pays. Retourne (images, evenements, ordre d'elimination)."""
    rnd = random.Random(seed)
    dt = 1 / 240
    alive = [True] * N
    keep = [ang(i) for i in range(N)]
    g, kw, kspeed, speed = g0, 4.2, ks0, 980.0
    x, y = 0.0, 0.0
    a0 = rnd.uniform(0, 360)
    vx, vy = math.cos(math.radians(a0)), math.sin(math.radians(a0))
    t, pause, frames, events, order = 0.0, 0.7, [], [], []
    flash = None
    step = 0
    while True:
        if pause > 0:
            pause -= dt
        else:
            x += vx * speed * dt
            y += vy * speed * dt
            th = math.degrees(math.atan2(y, x))
            for i in range(N):                       # les gardiens suivent le ballon, avec du retard
                if not alive[i]:
                    continue
                goal = max(ang(i) - g + kw, min(ang(i) + g - kw, ang(i) + diff(th, ang(i))))
                lazy = 0.55 + 0.45 * math.sin(t * 1.7 + i * 2.1)   # ils ont des moments d'inattention
                mv = max(-kspeed * lazy * dt, min(kspeed * lazy * dt, diff(goal, keep[i])))
                keep[i] += mv
            r = math.hypot(x, y)
            if r >= R - BR and x * vx + y * vy > 0:
                i = round(((th + 90) % 360) / (360 / N)) % N
                in_mouth = alive[i] and abs(diff(th, ang(i))) < g - 1.5
                if in_mouth and abs(diff(th, keep[i])) > kw + 3.2:
                    alive[i] = False
                    order.append(i)
                    events.append((t, "goal", i))
                    flash = (t, i)
                    if sum(alive) == reste:
                        frames.append((x, y, list(alive), list(keep), g, flash, t))
                        break
                    x, y = 0.0, 0.0
                    a1 = rnd.uniform(0, 360)
                    vx, vy = math.cos(math.radians(a1)), math.sin(math.radians(a1))
                    pause = 1.0
                    speed *= 1.05
                    kspeed *= 0.93
                    g += 1.0
                else:
                    events.append((t, "save" if in_mouth else "bounce", i))
                    nx, ny = x / r, y / r
                    dot = vx * nx + vy * ny
                    vx, vy = vx - 2 * dot * nx, vy - 2 * dot * ny
                    # petit hasard, et jamais de trajectoire qui longe le mur
                    back = math.degrees(math.atan2(-ny, -nx))
                    out = math.degrees(math.atan2(vy, vx))
                    dev = max(-52, min(52, diff(out, back) + rnd.uniform(-16, 16)))
                    vx, vy = math.cos(math.radians(back + dev)), math.sin(math.radians(back + dev))
                    x, y = nx * (R - BR - 1), ny * (R - BR - 1)
        t += dt
        step += 1
        if step % (240 // FPS) == 0:
            frames.append((x, y, list(alive), list(keep), g, flash, t))
        if t > 90:
            break
    return frames, events, order


def cherche():
    """Cherche une partie bien rythmee : 24 a 32 s, jamais plus de 7 s sans elimination, pas deux buts colles."""
    best = None
    for seed in range(SEED, SEED + 400):
        fr, ev, order = simule(seed)
        goals = [t for t, k, _ in ev if k == "goal"]
        if len(goals) < N - 1:
            continue
        gaps = [b - a for a, b in zip([0] + goals, goals)]
        if 22 <= goals[-1] <= 33 and max(gaps) <= 7.5 and min(gaps) >= 1.6 and goals[0] <= 5.5:
            saves = sum(1 for _, k, _ in ev if k == "save")
            if best is None or saves > best[0]:
                best = (saves, seed)
            if saves >= 10:
                break
    return best[1]


# ---------------------------------------------------------------- dessin
def fond():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for yy in range(H):
        k = yy / H
        d.line((0, yy, W, yy), fill=(int(70 + 90 * k), int(160 + 60 * k), 255))
    for cx, cy, s in ((150, 330, 1.0), (930, 250, 0.8), (900, 1560, 0.9), (150, 1570, 0.7)):
        for dx, dy, rr in ((0, 0, 60), (55, 12, 46), (-52, 14, 42), (10, -30, 44)):
            d.ellipse((cx + (dx - rr) * s, cy + (dy - rr) * s, cx + (dx + rr) * s, cy + (dy + rr) * s), fill=(255, 255, 255))
    d.rectangle((0, 1640, W, H), fill=(120, 72, 48))
    d.rectangle((0, 1610, W, 1655), fill=(92, 182, 72))
    for xx in range(0, W, 60):
        d.line((xx, 1655, xx, H), fill=(104, 60, 40), width=3)
    for yy in range(1700, H, 60):
        d.line((0, yy, W, yy), fill=(104, 60, 40), width=3)
    # bandeau titre
    d.rounded_rectangle((40, 70, W - 40, 200), radius=40, fill=OUT)
    d.rounded_rectangle((48, 78, W - 48, 192), radius=34, fill=RED)
    texte(d, (W / 2, 133), "WHO'S THE LAST ONE STANDING?", 66, YEL, 7)
    return im


def arene(alive, g):
    """Le terrain, le mur, les buts et les drapeaux, selon qui est encore en jeu."""
    S = 2
    n = 2 * (R + 160)
    im = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = n * S / 2
    rr = (R + 26) * S
    d.ellipse((c - rr - 8 * S, c - rr - 8 * S, c + rr + 8 * S, c + rr + 8 * S), fill=OUT)
    d.ellipse((c - R * S, c - R * S, c + R * S, c + R * S), fill=(84, 172, 66))
    for k in range(-4, 5):                              # bandes de tonte
        if k % 2:
            continue
    d.ellipse((c - 90 * S, c - 90 * S, c + 90 * S, c + 90 * S), outline=(255, 255, 255, 150), width=5 * S)
    d.ellipse((c - 9 * S, c - 9 * S, c + 9 * S, c + 9 * S), fill=(255, 255, 255, 170))
    box = (c - (R + 13) * S, c - (R + 13) * S, c + (R + 13) * S, c + (R + 13) * S)
    for i in range(N):
        a = ang(i)
        d.arc(box, a - 180 / N + 0.6, a + 180 / N - 0.6, fill=(28, 44, 96) if alive[i] else (120, 120, 120), width=26 * S)
        if alive[i]:
            d.arc(box, a - 180 / N + 0.6, a - 180 / N + 3.0, fill=COULEURS[i], width=26 * S)
            d.arc(box, a + 180 / N - 3.0, a + 180 / N - 0.6, fill=COULEURS[i], width=26 * S)
        if alive[i]:                                    # la bouche du but : filet blanc
            d.arc(box, a - g, a + g, fill=(245, 245, 245), width=26 * S)
            for q in range(-2, 3):
                aa = math.radians(a + q * g / 2.5)
                d.line((c + R * S * math.cos(aa), c + R * S * math.sin(aa), c + (R + 26) * S * math.cos(aa), c + (R + 26) * S * math.sin(aa)),
                       fill=(150, 150, 150), width=2 * S)
            d.arc(box, a - g - 1.8, a - g, fill=RED, width=30 * S)
            d.arc(box, a + g, a + g + 1.8, fill=RED, width=30 * S)
    im = im.resize((n, n), Image.LANCZOS)
    for i in range(N):
        b = badge(PAYS[i][0], 104, 78, out=not alive[i])
        a = math.radians(ang(i))
        im.alpha_composite(b, (round(n / 2 + (R + 92) * math.cos(a) - b.width / 2), round(n / 2 + (R + 92) * math.sin(a) - b.height / 2)))
    return im


def bandeau(alive, flash_name=None):
    """Sous-titre (combien il en reste) et la liste des 8 pays en bas."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    left = sum(alive)
    txt = f"CONCEDE A GOAL = YOU'RE OUT   ·   {left} LEFT" if left > 1 else "WE HAVE A WINNER!"
    tw = d.textlength(txt, font=font(38))
    d.rounded_rectangle((W / 2 - tw / 2 - 28, 212, W / 2 + tw / 2 + 28, 272), radius=30, fill=OUT)
    d.text((W / 2, 242), txt, font=font(38), fill=WHITE, anchor="mm")
    x0 = (W - (N * 125 - 5)) // 2
    for i in range(N):
        b = badge(PAYS[i][0], 104, 78, out=not alive[i])
        im.alpha_composite(b, (x0 + i * 125, 1452))
    return im


def rend(seed, stills=None, out="/tmp/w/last_base.mp4"):
    frames, events, order = simule(seed)
    winner = [i for i in range(N) if i not in order][0]
    bg = fond()
    kik = {e: K.kik_sprite(e, (0.0, 0.0)).crop((107, 127, 674, 694)).resize((2 * BR + 14, 2 * BR + 14), Image.LANCZOS)
           for e in ("determined", "happy", "cheer", "shocked")}
    g0 = K.grip_sprite("grumpy").crop((56, 81, 533, 873))
    grip = g0.resize((54, 90), Image.LANCZOS)
    n = 2 * (R + 160)
    ox, oy = C[0] - n // 2, C[1] - n // 2
    cache = {}
    game_end = len(frames)
    HOLD, CARD = int(0.9 * FPS), int(4.6 * FPS)
    total = game_end + HOLD + CARD
    wname = PAYS[winner][1]
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((90, 570, W - 90, 1180), radius=60, fill=OUT)
    cd.rounded_rectangle((100, 580, W - 100, 1170), radius=52, fill=(255, 255, 255))
    texte(cd, (W / 2, 660), "LAST ONE STANDING", 76, YEL, 8)
    wb = badge(PAYS[winner][0], 440, 330)
    card.alpha_composite(wb, (W // 2 - wb.width // 2, 722))
    texte(cd, (W / 2, 1116), wname + " WINS!", 78, RED, 0)
    cd.rounded_rectangle((120, 1218, W - 120, 1318), radius=50, fill=OUT)
    cd.text((W / 2, 1268), "WHO DID YOU PICK? COMMENT!", font=font(54), fill=YEL, anchor="mm")

    def image(k):
        st = frames[min(k, game_end - 1)]
        x, y, alive, keep, g, flash, t = st
        key = tuple(alive)
        if key not in cache:
            cache[key] = (arene(alive, g), bandeau(alive))
        ar, hud = cache[key]
        im = bg.copy()
        im.paste(ar, (ox, oy), ar)
        im.paste(hud, (0, 0), hud)
        for i in range(N):
            if alive[i]:
                a = math.radians(keep[i])
                px, py = C[0] + (R - 26) * math.cos(a), C[1] + (R - 26) * math.sin(a)
                im.paste(grip, (round(px - 27), round(py - 45)), grip)
        expr = "determined"
        if flash and t - flash[0] < 1.0:
            expr = "cheer"
            a = math.radians(ang(flash[1]))
            d = ImageDraw.Draw(im)
            texte(d, (W / 2, C[1] - 150), PAYS[flash[1]][1] + " IS OUT!", 84, WHITE, 10)
        if k < 2 * FPS and k < game_end:
            d = ImageDraw.Draw(im)
            texte(d, (W / 2, C[1] + 170), "PICK YOUR COUNTRY!", 64 + int(6 * math.sin(k * 0.5)), YEL, 9)
        # trainee du ballon
        if k < game_end:
            for q in range(1, 5):
                p = frames[max(0, k - q)]
                rr = BR - q * 5
                ImageDraw.Draw(im, "RGBA").ellipse((C[0] + p[0] - rr, C[1] + p[1] - rr, C[0] + p[0] + rr, C[1] + p[1] + rr), fill=(255, 255, 255, 70 - q * 14))
        ks = kik[expr]
        im.paste(ks, (round(C[0] + x - ks.width / 2), round(C[1] + y - ks.height / 2)), ks)
        if k >= game_end + HOLD:
            u = min(1.0, (k - game_end - HOLD) / 7)
            sc = 0.6 + 0.4 * (1 - (1 - u) ** 3)
            cc = card if sc > 0.995 else card.resize((round(W * sc), round(H * sc)), Image.BICUBIC)
            im.paste(cc, (round(W / 2 - cc.width / 2), round(880 - 880 * sc)), cc)
        return im

    if stills is not None:
        outs = []
        for j, k in enumerate(stills):
            k = k if k >= 0 else total + k
            f = f"/tmp/w/los_{j}.png"
            image(k).save(f)
            outs.append(f)
        return outs, total / FPS, [PAYS[i][1] for i in order], wname
    wav = son(events, game_end / FPS, total / FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(total):
        p.stdin.write(image(k).tobytes())
    p.stdin.close()
    p.wait()
    return out, total / FPS, [PAYS[i][1] for i in order], wname


# ---------------------------------------------------------------- son (synthetise, aucun fichier externe)
def son(events, t_end, total, sr=44100):
    buf = np.zeros(int(total * sr) + sr, dtype=np.float32)

    def add(t, sig):
        i = int(t * sr)
        buf[i:i + len(sig)] += sig[:len(buf) - i]

    def ton(f, dur, amp, decay=18.0):
        tt = np.arange(int(dur * sr)) / sr
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-decay * tt)).astype(np.float32)

    for t, kind, i in events:
        if kind == "bounce":
            add(t, ton(520 + 22 * i, 0.07, 0.28, 45))
        elif kind == "save":
            add(t, ton(240, 0.12, 0.5, 28) + ton(360, 0.12, 0.25, 28))
        else:
            tt = np.arange(int(0.45 * sr)) / sr
            sweep = 0.45 * np.sin(2 * np.pi * (900 * tt - 700 * tt * tt)) * np.exp(-5 * tt)
            add(t, sweep.astype(np.float32))
            add(t + 0.08, ton(660, 0.5, 0.35, 6) + ton(880, 0.5, 0.25, 6))
    for j, f in enumerate((523, 659, 784, 1047)):
        add(t_end + 0.9 + j * 0.13, ton(f, 0.5, 0.4, 5))
    add(t_end + 1.45, ton(523, 1.2, 0.25, 2.5) + ton(659, 1.2, 0.22, 2.5) + ton(784, 1.2, 0.22, 2.5))
    buf = np.clip(buf, -0.95, 0.95)
    f = "/tmp/w/los.wav"
    with wave.open(f, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((buf[:int(total * sr)] * 32767).astype(np.int16).tobytes())
    return f


def versions(base, dur):
    """YouTube : bouton SUBSCRIBE anime. TikTok et Facebook : « FOLLOW FOR THE NEXT BATTLE »."""
    os.makedirs("/tmp/w/los_btn", exist_ok=True)
    btn = CS.bouton_frames("/tmp/w/los_btn")
    e = dur - 3.0
    yt = "/tmp/w/last-one-standing-youtube.mp4"
    tf = "/tmp/w/last-one-standing-tiktok-facebook.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base, "-itsoffset", f"{e:.3f}", "-framerate", "30", "-i", btn,
                    "-filter_complex", f"[0:v][1:v]overlay=0:1290:eof_action=repeat:enable='gte(t,{e:.2f})'[v]", "-map", "[v]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", yt], check=True)
    dt = (f"drawtext=fontfile={ANTON}:text='FOLLOW FOR THE NEXT BATTLE':fontsize=70:fontcolor=0xFFDE17:borderw=8:bordercolor=black"
          f":x=(w-text_w)/2:y=1345:enable='gte(t,{e:.2f})'")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base, "-vf", dt, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", tf], check=True)
    return yt, tf


if __name__ == "__main__":
    os.makedirs("/tmp/w", exist_ok=True)
    seed = cherche()
    print("partie", seed)
    if sys.argv[1] == "stills":
        print(rend(seed, stills=[3, 60, 240, 500, -100, -10]))
    else:
        base, dur, order, win = rend(seed)
        print(base, round(dur, 1), order, win)
        print(versions(base, dur))
