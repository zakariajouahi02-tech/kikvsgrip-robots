#!/usr/bin/env python3
"""Short « IF YOUR FLAG HAS A STAR… IT DISAPPEARS » pour Kik vs Grip (idee reperee chez Mapazo World : une regle,
la carte du monde qui se vide, des pieges caches, l'abonnement au milieu, une question a la fin).
On prend l'idee, pas le format : notre decor, Grip qui annonce (voix Harry, vidIQ), nos textes.

Faits verifies (20 dec. 2026) :
  - 66 pays membres de l'ONU ont le mot « star » dans la description officielle de leur drapeau (CIA World Factbook,
    depot factbook/factbook.json), liste dans ETOILES ci-dessous ;
  - Ethiopie : « yellow pentagram » (etoile a 5 branches) dans la meme source ;
  - Croatie : etoile a 6 branches dans deux des petits ecus de la couronne (Wikipedia « Coat of arms of Croatia »,
    Flags of the World) ; visible sur le rendu du drapeau ;
  => 68 sur 193 = 35 % : « more than a third of the world ». Bresil : 27 etoiles (Factbook).
D'autres etoiles peuvent se cacher dans des armoiries (versions d'Etat) : on ne donne donc pas un total « exact ».

  python3 flag_disparait.py stills | go
"""
import io
import json
import math
import os
import subprocess
import sys
import wave

import cairosvg
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "archives-code/ff"))
import last_one_standing as L
import carton_subscribe_shim as CSH

W, H, FPS, SR = 1080, 1920, 30, 44100
NPM = "/tmp/flagpkg/node_modules"
FLAGS = NPM + "/flag-icons/flags/4x3"
VOIX = os.path.join(HERE, "voix_star")
OUTC, WHITE, RED, YEL, GREEN = L.OUT, L.WHITE, L.RED, L.YEL, (60, 200, 90)
TEMPO = 1.12                     # voix rapides seulement
ETOILES = ("DZ AO AU AZ BA BR BF BI CM CV CF CL CN KM CU CD DJ DM GQ GH GD GW HN IL JO LR LY MY MH MR FM MD MA MZ MM NR "
           "NZ KP PK PA PG PY PH KN WS SN SG SI SB SO SS SR SY ST TJ TL TG TN TM TV TR US UZ VE VN ZW ET HR").split()
NOMMES = ["US", "AU", "VN", "GH", "CL"]          # dits a voix haute, dans l'ordre
LIGNES = ["If your flag has a star, it disappears!", "The USA? Fifty stars. Out!", "Australia, Vietnam, Ghana, Chile. Out!",
          "More than a third of the world, gone.", "Croatia looks safe. But zoom in. A tiny star, hiding in the crown. Out!",
          "Slovenia? Three little stars. Out!", "Canada? One maple leaf. Zero stars. It survives!",
          "If you're still on the map, subscribe now!", "One country I kicked out has twenty-seven stars. Which one? Comment!"]


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def flag_img(code, w):
    png = cairosvg.svg2png(url=f"{FLAGS}/{code.lower()}.svg", output_width=w, output_height=w * 3 // 4)
    return Image.open(io.BytesIO(png)).convert("RGB")


# ---------------------------------------------------------------- la carte du monde
def charge_carte():
    topo = json.load(open(NPM + "/world-atlas/countries-110m.json"))
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    arcs = []
    for a in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in a:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    num2 = {c["ccn3"]: c["cca2"] for c in json.load(open(NPM + "/world-countries/countries.json")) if c.get("ccn3")}
    pays = {}
    for g in topo["objects"]["countries"]["geometries"]:
        code = num2.get(str(g.get("id", "")).zfill(3))
        polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        rings = []
        for poly in polys:
            ring = []
            for i in poly[0]:
                seg = arcs[i] if i >= 0 else arcs[~i][::-1]
                ring += seg
            rings.append(ring)
        pays.setdefault(code or "??" + str(g.get("id")), []).extend(rings)
    return pays


MW, MH = 1040, 500
LON0, LAT1, LAT0 = -168.0, 84.0, -58.0


def proj(lon, lat, s=1):
    if lon < LON0:
        lon += 360
    return ((lon - LON0) / 360 * MW * s, (LAT1 - lat) / (LAT1 - LAT0) * MH * s)


def carte(pays, out, flash=()):
    s = 2
    im = Image.new("RGBA", (MW * s, MH * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, MW * s - 1, MH * s - 1), radius=36 * s, fill=(24, 58, 128), outline=OUTC, width=6 * s)
    for code, rings in pays.items():
        if code == "AQ":
            continue
        col = (255, 222, 23) if code in flash else ((52, 58, 82) if code in out else (112, 200, 92))
        for ring in rings:
            lons = [p[0] for p in ring]
            if max(lons) - min(lons) > 180:           # coupe a l'antimeridien : on ramene tout du meme cote
                ring = [(lo + 360 if lo < 0 else lo, la) for lo, la in ring]
            pts = [proj(lo, la, s) for lo, la in ring]
            if len(pts) >= 3:
                d.polygon(pts, fill=col, outline=(20, 40, 90))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, MW * s - 1, MH * s - 1), radius=36 * s, fill=255)
    im.putalpha(mask)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, MW * s - 1, MH * s - 1), radius=36 * s, outline=OUTC, width=6 * s)
    return im.resize((MW, MH), Image.LANCZOS)


# ---------------------------------------------------------------- petits dessins
def etoile(r, col=YEL):
    n = int(r * 2.3)
    im = Image.new("RGBA", (n * 2, n * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r * 2 * (1.0 if i % 2 == 0 else 0.42)
        pts.append((n + rr * math.cos(a), n + rr * math.sin(a)))
    d.polygon(pts, fill=OUTC)
    pts = [(n + (x - n) * 0.9, n + (y - n) * 0.9) for x, y in pts]
    d.polygon(pts, fill=col)
    return im.resize((n, n), Image.LANCZOS)


def tampon(text, col=RED, size=150):
    f = L.font(size)
    tmp = Image.new("RGBA", (10, 10))
    tw = int(ImageDraw.Draw(tmp).textlength(text, font=f))
    im = Image.new("RGBA", (tw + 120, size + 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, im.width - 8, im.height - 8), radius=30, fill=WHITE, outline=col, width=16)
    d.text((im.width / 2, im.height / 2 - 6), text, font=f, fill=col, anchor="mm")
    return im.rotate(-10, resample=Image.BICUBIC, expand=True)


def colle(base, sp, cx, cy, sc=1.0):
    if abs(sc - 1) > 1e-3:
        sp = sp.resize((max(1, round(sp.width * sc)), max(1, round(sp.height * sc))), Image.BICUBIC)
    base.paste(sp, (round(cx - sp.width / 2), round(cy - sp.height / 2)), sp)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def pop(u):
    """0 -> 1 avec un petit depassement."""
    u = max(0.0, min(1.0, u))
    return 1 + 0.25 * math.sin(u * math.pi) if u < 1 else 1.0


# ---------------------------------------------------------------- le film
def construit():
    pays = charge_carte()
    durs = [dur(os.path.join(VOIX, f"l{i + 1}.mp3")) / TEMPO for i in range(9)]
    t0, t = [], 0.25
    for dd in durs:
        t0.append(t)
        t += dd + 0.14
    total = t + 0.9
    # ordre de sortie sur la carte : les 5 nommes, puis les autres d'ouest en est, la Croatie et la Slovenie a la fin
    cent = {}
    for code, rings in pays.items():
        xs = [proj(lo, la)[0] for r in rings for lo, la in r]
        cent[code] = sum(xs) / len(xs)
    autres = sorted([c for c in ETOILES if c not in NOMMES + ["HR", "SI"]], key=lambda c: cent.get(c, 9999))
    return pays, durs, t0, total, autres


def rend(stills=None, out="/tmp/w/star/base.mp4"):
    pays, durs, t0, total, autres = construit()
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(70 + 90 * k), int(160 + 60 * k), 255))
    for cx, cy, s in ((140, 380, 0.9), (940, 330, 0.8), (880, 990, 0.7)):
        for dx, dy, rr in ((0, 0, 60), (55, 12, 46), (-52, 14, 42), (10, -30, 44)):
            d.ellipse((cx + (dx - rr) * s, cy + (dy - rr) * s, cx + (dx + rr) * s, cy + (dy + rr) * s), fill=WHITE)
    d.rectangle((0, 1640, W, H), fill=(120, 72, 48))
    d.rectangle((0, 1610, W, 1655), fill=(92, 182, 72))
    d.rounded_rectangle((30, 60, W - 30, 178), radius=40, fill=OUTC)
    d.rounded_rectangle((38, 68, W - 38, 170), radius=34, fill=RED)
    L.texte(d, (W / 2, 118), "IF YOUR FLAG HAS A STAR...", 70, YEL, 7)
    L.texte(d, (W / 2, 232), "IT DISAPPEARS!", 76, WHITE, 9)
    grip = {e: L.K.grip_sprite(e).crop((56, 81, 533, 873)).resize((205, 340), Image.LANCZOS) for e in ("grumpy", "talk", "smug", "shocked")}
    ks = L.K.kik_sprite("happy", (0, 0))
    ks = ks.crop(ks.getbbox())
    kik = ks.resize((190, round(190 * ks.height / ks.width)), Image.LANCZOS)
    big = {c: flag_img(c, 1600) for c in ("US", "HR", "SI", "CA")}
    badge = {c: L.badge(c.lower(), 380, 285) for c in NOMMES[1:]}
    star = etoile(230)
    st_out, st_safe = tampon("OUT!"), tampon("SURVIVES!", GREEN, 120)
    bouton = CSH.frames("/tmp/w/los_btn")
    cartes = {}
    MX, MY = 20, 1075
    FX, FY, FW, FH = 540, 640, 800, 600           # la scene : centre et taille du grand drapeau

    def etat(t):
        """Pays sortis et compteur au temps t."""
        outs = []
        if t >= t0[1] + durs[1] * 0.62:
            outs.append("US")
        for j, c in enumerate(NOMMES[1:]):
            if t >= t0[2] + durs[2] * (0.10 + 0.2 * j) + 0.25:
                outs.append(c)
        k = max(0, min(len(autres), int((t - t0[3]) / (durs[3] * 0.85) * len(autres))))
        outs += autres[:k]
        if t >= t0[4] + durs[4] * 0.86:
            outs.append("HR")
        if t >= t0[5] + durs[5] * 0.72:
            outs.append("SI")
        return outs

    def grand_drapeau(im, code, zoom=None, u=1.0):
        """Le grand drapeau dans un cadre ; zoom = (cx, cy, facteur) sur l'image 1600x1200, u = avancement du zoom."""
        src = big[code]
        if zoom:
            cx, cy, f = zoom
            k = ease(u)
            w = 1600 / (1 + (f - 1) * k)
            h = w * 3 / 4
            x0 = (800 + (cx - 800) * k) - w / 2
            y0 = (600 + (cy - 600) * k) - h / 2
            x0 = max(0, min(1600 - w, x0))
            y0 = max(0, min(1200 - h, y0))
            src = src.crop((round(x0), round(y0), round(x0 + w), round(y0 + h)))
        fl = src.resize((FW, FH), Image.BICUBIC)
        dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((FX - FW / 2 - 12, FY - FH / 2 - 12, FX + FW / 2 + 12, FY + FH / 2 + 12), radius=26, fill=OUTC)
        im.paste(fl, (FX - FW // 2, FY - FH // 2))

    def image(fi):
        t = fi / FPS
        s = max(i for i in range(9) if t >= t0[i] - 0.25) if t >= 0 else 0
        u = (t - t0[s]) / durs[s]
        outs = etat(t)
        im = bg.copy()
        d = ImageDraw.Draw(im)
        # la carte
        flash = tuple(outs[-1:]) if outs and s in (1, 2, 4, 5) else (("CA",) if s == 6 and u > 0.45 and int(t * 6) % 2 == 0 else ())
        key = (len(outs), flash)
        if key not in cartes:
            if len(cartes) > 120:
                cartes.clear()
            cartes[key] = carte(pays, set(outs), flash)
        im.paste(cartes[key], (MX, MY), cartes[key])
        d.rounded_rectangle((MX + 20, MY - 44, MX + 330, MY + 36), radius=36, fill=OUTC)
        d.text((MX + 175, MY - 4), f"OUT: {len(outs)}", font=L.font(58), fill=YEL, anchor="mm")
        expr = "talk" if int(t * 7) % 2 == 0 and u < 1 else "grumpy"
        if s == 0:
            sc = pop(u * 2.2) * (1 + 0.04 * math.sin(t * 9))
            colle(im, star, FX, FY - 20, sc)
            if u > 0.55:
                colle(im, st_out, FX, FY + 30, pop((u - 0.55) * 4))
        elif s == 1:
            drop = max(0.0, u - 0.8) / 0.2
            if drop < 1:
                tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                grand_drapeau(tmp, "US")
                im.paste(tmp, (0, round(drop * drop * 1400)), tmp)
            L.texte(d, (FX, 350), "50 STARS", 80, YEL, 9)
            if u > 0.62:
                colle(im, st_out, FX, FY + round(max(0.0, u - 0.8) / 0.2 * 0), pop((u - 0.62) * 5))
                expr = "smug"
        elif s == 2:
            for j, c in enumerate(NOMMES[1:]):
                a = (u - (0.10 + 0.2 * j)) * durs[2]
                if a < 0:
                    continue
                cx, cy = FX - 215 + (j % 2) * 430, FY - 160 + (j // 2) * 330
                colle(im, badge[c], cx, cy, pop(a * 4))
                if a > 0.25:
                    colle(im, st_out, cx, cy, 0.55 * pop((a - 0.25) * 5))
            expr = "smug" if u > 0.8 else expr
        elif s == 3:
            L.texte(d, (FX, 470), "MORE THAN", 100, WHITE, 10)
            L.texte(d, (FX, 640), "1/3", 250, YEL, 16)
            L.texte(d, (FX, 820), "OF THE WORLD", 100, WHITE, 10)
        elif s == 4:
            zu = (u - 0.30) / 0.30
            grand_drapeau(im, "HR", (582, 266, 5.0), zu)
            if u < 0.28:
                L.texte(d, (FX, 350), "LOOKS SAFE...", 80, GREEN, 9)
            elif u < 0.86:
                L.texte(d, (FX, 350), "ZOOM IN!", 80, YEL, 9)
            if 0.58 < u:
                r = 150 + 14 * math.sin(t * 10)
                d.ellipse((FX - r, FY - r, FX + r, FY + r), outline=YEL, width=14)
                d.ellipse((FX - r - 8, FY - r - 8, FX + r + 8, FY + r + 8), outline=OUTC, width=6)
            if u > 0.86:
                colle(im, st_out, FX, FY + 180, pop((u - 0.86) * 8))
                expr = "smug"
        elif s == 5:
            zu = (u - 0.18) / 0.3
            grand_drapeau(im, "SI", (394, 240, 4.2), zu)
            L.texte(d, (FX, 350), "3 LITTLE STARS", 80, YEL, 9)
            if u > 0.72:
                colle(im, st_out, FX, FY + 180, pop((u - 0.72) * 6))
                expr = "smug"
        elif s == 6:
            grand_drapeau(im, "CA")
            L.texte(d, (FX, 350), "0 STARS", 90, GREEN, 9)
            if u > 0.6:
                colle(im, st_safe, FX, FY + 40, pop((u - 0.6) * 5))
            expr = "shocked" if u > 0.6 else expr
        elif s == 7:
            L.texte(d, (FX, 430), "STILL ON", 120, WHITE, 11)
            L.texte(d, (FX, 580), "THE MAP?", 120, YEL, 11)
            bi = min(len(bouton) - 1, int((t - t0[7]) * FPS))
            im.paste(bouton[bi], (0, 660), bouton[bi])
        else:
            d.rounded_rectangle((120, 330, W - 120, 990), radius=60, fill=OUTC)
            d.rounded_rectangle((130, 340, W - 130, 980), radius=52, fill=WHITE)
            colle(im, star, FX, 500, 0.62 * (1 + 0.05 * math.sin(t * 8)))
            d.text((FX, 512), "27", font=L.font(150), fill=OUTC, anchor="mm")
            d.text((FX, 760), "27 STARS ON ONE FLAG", font=L.font(70), fill=RED, anchor="mm")
            d.text((FX, 870), "WHICH COUNTRY?", font=L.font(92), fill=OUTC, anchor="mm")
            if u > 0.75 or t > t0[8] + durs[8]:
                d.rounded_rectangle((250, 1000, W - 250, 1060), radius=30, fill=RED)
                d.text((FX, 1030), "COMMENT!", font=L.font(46), fill=WHITE, anchor="mm")
        kx = 540 + 330 * math.sin(t * 0.9)
        ky = 1770 - abs(math.sin(t * 5.2)) * 70
        colle(im, kik, kx, ky)
        g = grip[expr]
        im.paste(g, (846, 760 + (6 if expr == "talk" else 0)), g)
        return im

    if stills is not None:
        outs = []
        for j, tt in enumerate(stills):
            f = f"/tmp/w/star/s{j}.png"
            image(int(tt * FPS)).save(f)
            outs.append(f)
        return outs, total, t0, durs
    # ------------------------------------------------------------ son
    import flags_in_flag as F
    buf = (0.10 * F.parkour_music(total + 1)).astype(np.float32)
    for i in range(9):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(VOIX, f"l{i + 1}.mp3"), "-af", f"atempo={TEMPO}",
                              "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        v = np.frombuffer(raw, dtype=np.float32) * 0.95
        a = int(t0[i] * SR)
        buf[a:a + len(v)] += v[:len(buf) - a]

    def ton(f, dd, amp, decay):
        tt = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-decay * tt)).astype(np.float32)
    coups = [t0[1] + durs[1] * 0.62, t0[4] + durs[4] * 0.86, t0[5] + durs[5] * 0.72] + [t0[2] + durs[2] * (0.10 + 0.2 * j) + 0.25 for j in range(4)]
    for tc in coups:
        a = int(tc * SR)
        sig = ton(95, 0.22, 0.4, 16)
        sig[:int(0.18 * SR)] += ton(150, 0.18, 0.55, 22)
        buf[a:a + len(sig)] += sig
    a = int((t0[6] + durs[6] * 0.6) * SR)
    for j, f in enumerate((659, 784, 1047)):
        sig = ton(f, 0.4, 0.3, 6)
        buf[a + int(j * 0.1 * SR):a + int(j * 0.1 * SR) + len(sig)] += sig
    buf = np.clip(buf[:int(total * SR)], -0.97, 0.97)
    wavf = "/tmp/w/star/son.wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        pr.stdin.write(image(fi).tobytes())
    pr.stdin.close()
    pr.wait()
    return out, total


if __name__ == "__main__":
    os.makedirs("/tmp/w/star", exist_ok=True)
    if sys.argv[1] == "stills":
        outs, total, t0, durs = rend(stills=[1.8, 4.6, 8.6, 11.0, 13.2, 15.8, 17.2, 20.0, 23.2, 26.0, 29.5, 31.6])
        print(round(total, 1), [round(x, 1) for x in t0])
    else:
        print(rend())
