#!/usr/bin/env python3
"""« Which World Cup nation survives the ring? » : les 48 pays de la Coupe du monde 2026 dans un anneau qui tourne,
avec une ouverture. Ceux qui tombent par l'ouverture sont elimines ; le dernier dans l'anneau gagne.
Physique pymunk (vraie simulation, rien de truque : le gagnant est celui que la physique garde).
Usage : python3 ring_battle.py [graine] [sortie.mp4]  ; TEST=1 : simule seulement et affiche la duree.
STILLS=t1,t2 : images de controle."""
import io
import math
import os
import random
import subprocess
import sys

import numpy as np
import pymunk
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, "/home/claude/proto/ca")
import scene as S  # noqa: E402

kg, F = S.kg, S.F
W, H, FPS = 1080, 1920, 30
FLAGDIR = "/home/claude/proto/ring/fi/package/flags/1x1"

TEAMS = [("ARGENTINA", "ar"), ("ALGERIA", "dz"), ("AUSTRALIA", "au"), ("AUSTRIA", "at"), ("BELGIUM", "be"),
         ("BOSNIA", "ba"), ("BRAZIL", "br"), ("CANADA", "ca"), ("CAPE VERDE", "cv"), ("COLOMBIA", "co"),
         ("CROATIA", "hr"), ("CURACAO", "cw"), ("CZECHIA", "cz"), ("DR CONGO", "cd"), ("ECUADOR", "ec"),
         ("EGYPT", "eg"), ("ENGLAND", "gb-eng"), ("FRANCE", "fr"), ("GERMANY", "de"), ("GHANA", "gh"),
         ("HAITI", "ht"), ("IRAN", "ir"), ("IRAQ", "iq"), ("IVORY COAST", "ci"), ("JAPAN", "jp"), ("JORDAN", "jo"),
         ("MEXICO", "mx"), ("MOROCCO", "ma"), ("NETHERLANDS", "nl"), ("NEW ZEALAND", "nz"), ("NORWAY", "no"),
         ("PANAMA", "pa"), ("PARAGUAY", "py"), ("PORTUGAL", "pt"), ("QATAR", "qa"), ("SAUDI ARABIA", "sa"),
         ("SCOTLAND", "gb-sct"), ("SENEGAL", "sn"), ("SOUTH AFRICA", "za"), ("SOUTH KOREA", "kr"), ("SPAIN", "es"),
         ("SWEDEN", "se"), ("SWITZERLAND", "ch"), ("TUNISIA", "tn"), ("TURKIYE", "tr"), ("URUGUAY", "uy"),
         ("USA", "us"), ("UZBEKISTAN", "uz")]

CX, CY, R = 540, 1010, 440          # anneau
BR = 35                              # rayon d'une boule
OMEGA = 1.25                         # vitesse de rotation de l'anneau (rad/s)
GAP0, GAP1 = 24.0, 46.0              # ouverture en degres, au debut et au plus large
HOOK_END = 3.2                       # l'accroche reste 3,2 s (les boules attendent)
WIN_HOLD = 4.2                       # duree de la finale
LOOP_F = 14
YEL = (255, 214, 40, 255)


# ------------------------------------------------------------------ simulation
def simulate(seed, max_t=75.0):
    rnd = random.Random(seed)
    space = pymunk.Space()
    space.gravity = (0, 1150)
    ring = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
    ring.position = (CX, CY)
    space.add(ring)
    nseg = 120
    segs = []
    for i in range(nseg):
        a0, a1 = 2 * math.pi * i / nseg, 2 * math.pi * (i + 1) / nseg
        s = pymunk.Segment(ring, (R * math.cos(a0), R * math.sin(a0)), (R * math.cos(a1), R * math.sin(a1)), 7)
        s.elasticity, s.friction = 0.9, 0.6
        segs.append((s, (a0 + a1) / 2))
    order = list(range(len(TEAMS)))
    rnd.shuffle(order)
    balls = []
    k = 0
    for row in range(-5, 6):
        for col in range(-5, 6):
            if k >= len(order):
                break
            x, y = col * 2.35 * BR + (BR if row % 2 else 0), row * 2.1 * BR
            if math.hypot(x, y) > R - BR * 1.6:
                continue
            b = pymunk.Body(1, pymunk.moment_for_circle(1, 0, BR))
            b.position = (CX + x, CY + y)
            b.velocity = (rnd.uniform(-260, 260), rnd.uniform(-260, 120))
            sh = pymunk.Circle(b, BR)
            sh.elasticity, sh.friction = 0.93, 0.4
            space.add(b, sh)
            balls.append({"team": order[k], "body": b, "out": None})
            k += 1
    assert k == len(TEAMS), k
    active_gap = None

    def set_gap(center, width):
        nonlocal active_gap
        want = set()
        for idx, (s, mid) in enumerate(segs):
            d = (mid - center + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < math.radians(width) / 2:
                want.add(idx)
        if active_gap is None:
            for idx, (s, _) in enumerate(segs):
                if idx not in want:
                    space.add(s)
        else:
            for idx in active_gap - want:
                space.add(segs[idx][0])
            for idx in want - active_gap:
                space.remove(segs[idx][0])
        active_gap = want

    gap_center = -math.pi / 2           # l'ouverture part du haut (repere de l'anneau)
    frames = []
    steps = 4
    dt = 1 / FPS / steps
    t = 0.0
    winner_t = None
    while t < max_t:
        alive = [b for b in balls if b["out"] is None]
        if t >= HOOK_END and len(alive) == 1 and winner_t is None:
            winner_t = t
        if winner_t is not None and t > winner_t + WIN_HOLD:
            break
        width = GAP0 + (GAP1 - GAP0) * min(1.0, max(0.0, (t - HOOK_END) / 40.0))
        if len(alive) <= 3:
            width = max(width, 34)
        run = t >= HOOK_END and winner_t is None
        if run:
            ring.angular_velocity = OMEGA
            set_gap(gap_center, width)
            for _ in range(steps):
                space.step(dt)
        else:
            ring.angular_velocity = 0
            set_gap(gap_center, width)
        for b in balls:
            if b["out"] is None:
                p = b["body"].position
                if math.hypot(p.x - CX, p.y - CY) > R + BR + 6:
                    b["out"] = t
        frames.append({"t": t, "ring": ring.angle, "gapw": width,
                       "pos": [(b["body"].position.x, b["body"].position.y) for b in balls],
                       "out": [b["out"] for b in balls]})
        t += 1 / FPS
    return balls, frames, winner_t


# ------------------------------------------------------------------ dessins
def flag_png(code, size):
    import cairosvg
    data = cairosvg.svg2png(url=os.path.join(FLAGDIR, code + ".svg"), output_width=size, output_height=size)
    return Image.open(io.BytesIO(data)).convert("RGBA")


def ball_sprite(code, r, eyes=True):
    s = 3
    size = 2 * r * s
    fl = flag_png(code, size)
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    im = Image.new("RGBA", (size + 8 * s, size + 8 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size + 8 * s - 1, size + 8 * s - 1), fill=(14, 16, 30, 255))
    im.paste(fl, (4 * s, 4 * s), m)
    # reflet
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse((size * 0.22, size * 0.12, size * 0.55, size * 0.34), fill=(255, 255, 255, 70))
    im = Image.alpha_composite(im, hl.filter(ImageFilter.GaussianBlur(3 * s)))
    if eyes:
        d = ImageDraw.Draw(im)
        c = size / 2 + 4 * s
        for ex in (-0.26, 0.26):
            x, y = c + ex * size, c - 0.10 * size
            rw, rh = 0.115 * size, 0.15 * size
            d.ellipse((x - rw, y - rh, x + rw, y + rh), fill=(255, 255, 255, 255), outline=(14, 16, 30, 255),
                      width=2 * s)
            d.ellipse((x - rw * 0.45 + 0.03 * size, y - rh * 0.3, x + rw * 0.45 + 0.03 * size, y + rh * 0.55),
                      fill=(14, 16, 30, 255))
    out = 2 * r + 8
    return im.resize((out, out), Image.LANCZOS)


def background():
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    top, bot = np.array([18, 22, 60]), np.array([52, 18, 70])
    base = top + (bot - top) * y[..., None]
    rr = np.sqrt((x * 0.9) ** 2 + ((y - CY / H) * 1.6) ** 2)
    glow = np.clip(1 - rr / 0.9, 0, 1)[..., None] ** 2 * np.array([70, 60, 120])
    img = np.clip(base + glow, 0, 255).astype(np.uint8)
    im = Image.fromarray(np.repeat(img, 1, axis=1) if img.shape[1] == W else img, "RGB")
    d = ImageDraw.Draw(im)
    # rayons de projecteurs
    rays = Image.new("L", (W, H), 0)
    rd = ImageDraw.Draw(rays)
    for i in range(14):
        a0 = math.radians(i * 360 / 14)
        a1 = a0 + math.radians(9)
        rd.polygon([(CX, CY), (CX + 2400 * math.cos(a0), CY + 2400 * math.sin(a0)),
                    (CX + 2400 * math.cos(a1), CY + 2400 * math.sin(a1))], fill=16)
    im.paste(Image.new("RGB", (W, H), (255, 255, 255)), (0, 0), rays)
    # etoiles
    rnd = random.Random(3)
    for _ in range(90):
        sx, sy = rnd.uniform(0, W), rnd.uniform(0, H)
        rr2 = rnd.uniform(1, 2.6)
        d.ellipse((sx - rr2, sy - rr2, sx + rr2, sy + rr2), fill=(255, 255, 255))
    return im


def txt(s, size, col=(255, 255, 255, 255), stroke=0):
    return S.cached(("t", s, size, col, stroke), lambda: kg.text_sprite(s, size, col, stroke=stroke, shadow=False))


def chip(s, size, fill=(12, 14, 28, 230), col=YEL):
    def mk():
        t = txt(s, size, col)
        pw, ph = int(size * 0.55), int(size * 0.3)
        im = Image.new("RGBA", (t.width + 2 * pw, t.height + 2 * ph), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), im.height // 2, fill=fill)
        im.paste(t, (pw, ph + size // 20), t)
        return im
    return S.cached(("chip", s, size, fill, col), mk)


def paste(img, sp, cx, cy, sc=1.0, alpha=1.0):
    if sc != 1.0:
        sp = sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.BILINEAR)
    if alpha < 1.0:
        a = sp.getchannel("A").point(lambda v: int(v * alpha))
        sp = sp.copy()
        sp.putalpha(a)
    img.paste(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)), sp)


# ------------------------------------------------------------------ rendu
def render(seed, out):
    balls, frames, win_t = simulate(seed)
    total = len(frames) / FPS
    names = [TEAMS[b["team"]][0] for b in balls]
    codes = [TEAMS[b["team"]][1] for b in balls]
    sprites = [ball_sprite(c, BR) for c in codes]
    minis = [ball_sprite(c, 22, eyes=False) for c in codes]
    winner = [i for i, b in enumerate(balls) if b["out"] is None][0]
    big = ball_sprite(codes[winner], 150)
    bg = background()
    outs = sorted([(b["out"], i) for i, b in enumerate(balls) if b["out"] is not None])
    print(f"graine {seed} : {total:.1f} s, gagnant {names[winner]}, fin a {win_t:.1f} s")

    stills = [float(x) for x in os.environ.get("STILLS", "").split(",") if x]
    want = {int(round(s * FPS)) for s in stills}
    tmp = out + ".video.mp4"
    enc = None
    if not stills:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                                f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                                "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    first = None
    nf = len(frames)
    rnd = random.Random(seed + 99)
    confetti = [(rnd.uniform(0, W), rnd.uniform(-400, 0), rnd.uniform(-60, 60), rnd.uniform(250, 520),
                 rnd.choice([(255, 214, 40), (255, 80, 90), (80, 200, 255), (120, 255, 140), (255, 255, 255)]),
                 rnd.uniform(0, 6.3)) for _ in range(120)]
    for f, fr in enumerate(frames):
        if stills and f not in want and not (f >= nf - LOOP_F):
            if f > max(want):
                break
            continue
        t = fr["t"]
        img = bg.copy()
        d = ImageDraw.Draw(img)
        alive = sum(1 for o in fr["out"] if o is None)
        # anneau avec l'ouverture
        gc = math.degrees(-math.pi / 2 + fr["ring"])
        gw = fr["gapw"]
        for wdt, col in ((34, (255, 214, 40, 60)), (18, (255, 226, 120)), (8, (255, 255, 255))):
            d.arc((CX - R - 7, CY - R - 7, CX + R + 7, CY + R + 7), gc + gw / 2, gc + 360 - gw / 2, fill=col,
                  width=wdt)
        # boules
        for i, (x, y) in enumerate(fr["pos"]):
            if win_t is not None and t >= win_t and i == winner:
                continue
            if -60 < y < H + 60:
                paste(img, sprites[i], x, y)
        # ce qui vient de tomber : nom qui part du point de sortie
        recent = [(ot, i) for (ot, i) in outs if ot <= t < ot + 1.1]
        if recent:
            ot, i = recent[-1]
            k = (t - ot) / 1.1
            x, y = fr["pos"][i]
            lb = txt(names[i] + " OUT", 40, (255, 90, 90, 255))
            paste(img, lb, min(max(x, 190), W - 190), min(y, 1420) - 70 - 40 * k, 1.0, 1 - k * k)
        # haut d'ecran : titre et compteur
        paste(img, chip("WHICH NATION SURVIVES?", 54), 540, 120)
        paste(img, chip("WORLD CUP 2026: 48 NATIONS", 32, (255, 214, 40, 235), (14, 16, 30, 255)), 540, 205)
        last = [o for o in fr["out"] if o is not None and o <= t]
        pop = 1.0
        if last:
            dtp = t - max(last)
            if dtp < 0.25:
                pop = 1 + 0.25 * (1 - dtp / 0.25)
        if t >= HOOK_END - 0.25:
            cnt = txt(f"{alive} LEFT", 96, (255, 255, 255, 255))
            paste(img, cnt, 540, 360, pop, min(1.0, (t - HOOK_END + 0.25) / 0.25))
        # liste des derniers elimines (en bas)
        gone = [i for (ot, i) in outs if ot <= t][-4:]
        for j, i in enumerate(reversed(gone)):
            y0 = 1560 + j * 78
            a = 1.0 - j * 0.2
            paste(img, minis[i], 270, y0, 1.0, a)
            lb = txt(names[i], 40, (255, 255, 255, 255))
            paste(img, lb, 270 + 40 + lb.width / 2, y0, 1.0, a)
            xx = txt("OUT", 40, (255, 80, 80, 255))
            paste(img, xx, 830, y0, 1.0, a)
        if 2 <= alive <= 3 and t >= HOOK_END:
            fl = 1.0 if int(t * 4) % 2 == 0 else 0.75
            paste(img, chip(f"FINAL {alive}!", 64, (226, 36, 48, 240), (255, 255, 255, 255)), 540, 490, fl)
        # accroche
        if t < HOOK_END:
            k = 1.0 if t < HOOK_END - 0.25 else (HOOK_END - t) / 0.25
            hk = S.cached(("hook",), lambda: kg.hook_sprite("ONLY ONE NATION", "SURVIVES!"))
            paste(img, hk, 540, 440, min(0.9, 960 / hk.width), k)
            pk = chip("PICK YOURS NOW!", 58, (226, 36, 48, 245), (255, 255, 255, 255))
            paste(img, pk, 540, 1555, 1 + 0.06 * math.sin(t * 9), k)
        # finale
        if win_t is not None and t >= win_t:
            k = min(1.0, (t - win_t) / 0.6)
            dim = Image.new("RGBA", (W, H), (8, 10, 24, int(150 * k)))
            img.paste(dim, (0, 0), dim)
            wx, wy = fr["pos"][winner]
            paste(img, big, wx + (540 - wx) * kg.ease_in_out(k), wy + (1000 - wy) * kg.ease_in_out(k),
                  0.25 + 0.75 * kg.ease_out_back(k))
            if t >= win_t + 0.5:
                kk = min(1.0, (t - win_t - 0.5) / 0.3)
                paste(img, chip("WINNER", 70, (255, 214, 40, 250), (14, 16, 30, 255)), 540, 740,
                      kg.ease_out_back(kk))
                paste(img, txt(names[winner] + "!", 110, (255, 255, 255, 255)), 540, 1260, kg.ease_out_back(kk))
            if t >= win_t + 1.3:
                kk = min(1.0, (t - win_t - 1.3) / 0.3)
                paste(img, chip("DID YOUR COUNTRY SURVIVE?", 46), 540, 1400, kk)
            for (x0, y0, vx, vy, col, ph) in confetti:
                tt = t - win_t
                cx, cy = x0 + vx * tt + 30 * math.sin(tt * 3 + ph), y0 + vy * tt
                if 0 <= cy < H:
                    d2 = ImageDraw.Draw(img)
                    d2.rectangle((cx - 7, cy - 4, cx + 7, cy + 4), fill=col)
        arr = np.asarray(img.convert("RGB"))
        if f == 0:
            first = arr.copy()
        if f >= nf - LOOP_F and first is not None:
            k = (f - (nf - LOOP_F) + 1) / LOOP_F
            yy, xx = np.mgrid[0:H, 0:W]
            mask = ((xx / W + yy / H) / 2 < k)[..., None]
            arr = np.where(mask, first, arr).astype(np.uint8)
        if stills:
            if f in want:
                Image.fromarray(arr).save(f"still_{f / FPS:06.2f}.jpg", quality=88)
            continue
        enc.stdin.write(arr.tobytes())
    if stills:
        return
    enc.stdin.close()
    enc.wait()
    # sons
    snd = [(0.0, "whistle", 0.5), (HOOK_END, "whoosh", 0.5)]
    for (ot, i) in outs:
        snd.append((ot, "pop", 0.45))
        snd.append((ot, F.blip(), 0.18))
    if win_t is not None:
        snd += [(win_t, "cheer", 0.8), (win_t, F.powerup(), 0.5), (win_t + 0.5, "whistle", 0.4),
                (win_t + 0.5, F.coin(), 0.5)]

    class Quiet:
        voice = np.zeros(int(total * S.SR))
    S.mix(out, tmp, Quiet, nf, snd)
    os.remove(tmp)
    print("OK", out, round(total, 2))


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    if os.environ.get("TEST"):
        for sd in range(seed, seed + int(os.environ["TEST"])):
            balls, frames, wt = simulate(sd)
            outs = sorted(b["out"] for b in balls if b["out"] is not None)
            mids = [round(x, 1) for x in outs[::8]]
            w = [TEAMS[b["team"]][0] for b in balls if b["out"] is None]
            print(sd, "fin", None if wt is None else round(wt, 1), "total", round(len(frames) / FPS, 1), "gagnant", w,
                  "sorties", mids)
        sys.exit(0)
    render(seed, sys.argv[2] if len(sys.argv) > 2 else f"ring_{seed}.mp4")
