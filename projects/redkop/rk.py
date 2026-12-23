#!/usr/bin/env python3
"""Red Kop Daily, moteur des Reels « Flag Challenge » (1080x1920, 30 i/s, sans voix).

Identite propre a Red Kop (pas de Kik ni de Grip, pas le bleu electrique de Kik vs Grip) :
fond charbon avec projecteur, rouge Red Kop #FF3347, blanc, or pour le score, vert pour la bonne reponse.
Drapeaux exacts : paquet npm flag-icons (licence MIT), jamais generes par IA.
Polices libres (OFL) livrees dans fonts/ : Archivo Black (titres), Inter Black / ExtraBold (texte).
Son : tout synthetise ici (musique, tic-tac, ding, whoosh), aucune licence a gerer.
"""
import io
import math
import os
import shutil
import subprocess
import wave

import cairocffi as cairo
import cairosvg
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SR = 1080, 1920, 30, 44100
CACHE = os.environ.get("RK_CACHE", os.path.join(HERE, "cache"))
FLAGS = os.environ.get("RK_FLAGS", "/tmp/flagpkg/node_modules/flag-icons/flags/4x3")

# Couleurs (r, g, b) 0..1
def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

BG0, BG1 = hx("#0B0D12"), hx("#1B2030")
RED, WHITE, GOLD, GREEN = hx("#FF3347"), hx("#FFFFFF"), hx("#FFC83D"), hx("#2BD576")
INK, CARD, MUTED = hx("#0B0D12"), hx("#1E2333"), hx("#8A93A8")

TITLE, BODY, BODY2 = "Archivo Black", "Inter Black", "Inter ExtraBold"


def polices():
    """Installe les polices du dossier fonts/ pour fontconfig (utile dans GitHub Actions)."""
    out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
    if "Archivo Black" in out and "Inter Black" in out:
        return
    dst = os.path.expanduser("~/.local/share/fonts")
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(HERE, "fonts")):
        shutil.copy(os.path.join(HERE, "fonts", f), dst)
    subprocess.run(["fc-cache", "-f"], capture_output=True)


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_back(x, s=1.7):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def prog(t, t0, d):
    return clamp((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)


# ---------- drapeaux ----------
def _png(code, w, h):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, f"{code}_{w}x{h}.png")
    if not os.path.exists(f):
        cairosvg.svg2png(url=os.path.join(FLAGS, code.lower() + ".svg"), write_to=f, output_width=w, output_height=h)
    return f


def flag_array(code, w, h):
    """Drapeau en tableau RGB uint8 (h, w, 3)."""
    s = cairo.ImageSurface.create_from_png(_png(code, w, h))
    a = np.ndarray((s.get_height(), s.get_width(), 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1)).copy()
    return a[:, :, [2, 1, 0]]  # BGRA -> RGB


def couleurs_principales(rgb, n=4):
    q = (rgb // 8).reshape(-1, 3)
    vals, counts = np.unique(q, axis=0, return_counts=True)
    order = np.argsort(-counts)
    return [tuple(int(c) * 8 + 4 for c in vals[i]) for i in order[:n]], counts[order[:n]] / q.shape[0]


# Drapeaux avec un texte religieux : jamais modifies ni retournes (respect), donc jamais dans « odd flag »
TEXTE_SACRE = {"SA", "AF", "IQ", "IR"}


def variante(rgb, mode, force=0.45):
    """Faux drapeau pour « Find the odd flag ».
    swap   : echange les deux couleurs principales (facile)
    mirror : drapeau retourne gauche-droite (moyen, seulement si le drapeau n'est pas symetrique)
    shade  : la couleur principale non blanche devient plus pale (difficile)"""
    img = rgb.astype(np.int16)
    cols, parts = couleurs_principales(rgb)
    if mode == "mirror":
        return rgb[:, ::-1].copy()
    if mode == "swap":
        a, b = np.array(cols[0]), np.array(cols[1])
        ma = np.abs(img - a).sum(2) < 60
        mb = np.abs(img - b).sum(2) < 60
        out = rgb.copy()
        out[ma] = rgb[mb][0] if mb.any() else b
        out[mb] = rgb[ma][0] if ma.any() else a
        return out
    if mode == "shade":
        for c in cols:
            if sum(c) < 690:  # pas le blanc
                m = np.abs(img - np.array(c)).sum(2) < 60
                out = img.copy()
                out[m] = np.clip(out[m] * (1 - force) + 255 * force, 0, 255)
                return out.astype(np.uint8)
    return rgb


def symetrique(rgb):
    return np.abs(rgb.astype(np.int16) - rgb[:, ::-1].astype(np.int16)).mean() < 6


def surface_rgb(rgb):
    h, w, _ = rgb.shape
    bgra = np.empty((h, w, 4), np.uint8)
    bgra[:, :, 0], bgra[:, :, 1], bgra[:, :, 2], bgra[:, :, 3] = rgb[:, :, 2], rgb[:, :, 1], rgb[:, :, 0], 255
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)


_SURF = {}


def flag_surface(code, w, h, mode=None, force=0.45):
    k = (code, w, h, mode, force)
    if k not in _SURF:
        rgb = flag_array(code, w, h)
        if mode:
            assert code not in TEXTE_SACRE, code
            rgb = variante(rgb, mode, force)
        _SURF[k] = surface_rgb(np.ascontiguousarray(rgb))
    return _SURF[k]


# ---------- dessin ----------
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


_BG = None


def fond(ctx):
    """Fond charbon + projecteur + trame de points (dessine une fois, puis copie)."""
    global _BG
    if _BG is None:
        _BG = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(_BG)
        g = cairo.RadialGradient(W / 2, H * 0.42, 50, W / 2, H * 0.42, H * 0.75)
        g.add_color_stop_rgb(0, *BG1)
        g.add_color_stop_rgb(1, *BG0)
        c.set_source(g)
        c.paint()
        c.set_source_rgba(1, 1, 1, 0.045)
        for yy in range(30, H, 44):
            for xx in range(30 + (22 if (yy // 44) % 2 else 0), W, 44):
                c.arc(xx, yy, 2.2, 0, 2 * math.pi)
                c.fill()
        # bande rouge fine en haut et en bas
        c.set_source_rgb(*RED)
        c.rectangle(0, 0, W, 10)
        c.fill()
    ctx.set_source_surface(_BG, 0, 0)
    ctx.paint()


def texte(ctx, s, x, y, size, color=WHITE, font=TITLE, anchor="c", stroke=0, stroke_col=INK, alpha=1.0, maxw=None):
    ctx.select_font_face(font)
    ctx.set_font_size(size)
    xb, yb, ew, eh, _, _ = ctx.text_extents(s)
    if maxw and ew > maxw:
        size = size * maxw / ew
        ctx.set_font_size(size)
        xb, yb, ew, eh, _, _ = ctx.text_extents(s)
    if anchor == "c":
        tx = x - ew / 2 - xb
    elif anchor == "l":
        tx = x - xb
    else:
        tx = x - ew - xb
    # hauteur de reference fixe (majuscules) pour aligner les lignes, peu importe les lettres
    _, cyb, _, ch, _, _ = ctx.text_extents("H")
    ty = y - ch / 2 - cyb
    ctx.move_to(tx, ty)
    ctx.text_path(s)
    if stroke:
        ctx.set_source_rgba(*stroke_col, alpha)
        ctx.set_line_width(stroke)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.set_source_rgba(*color, alpha)
    ctx.fill()
    return ew


# Nom de la page : Red Kop va changer de nom (Zak, 22 dec. 2026). Pas de logo tant que le nouveau nom n'est pas choisi.
MARQUE = None


def logo(ctx):
    """Signature de la page, coin haut gauche. Rien tant que MARQUE est None."""
    if not MARQUE:
        return
    x, y = 60, 150
    ctx.set_source_rgb(*RED)
    rrect(ctx, x, y, 76, 76, 18)
    ctx.fill()
    texte(ctx, "RK", x + 38, y + 39, 38, WHITE, TITLE)
    texte(ctx, "RED KOP DAILY", x + 96, y + 24, 30, WHITE, TITLE, anchor="l")
    texte(ctx, "FLAG CHALLENGE", x + 96, y + 58, 24, RED, BODY, anchor="l")


def carte(ctx, surf, cx, cy, w, h, scale=1.0, alpha=1.0, border=8, ring=None, r=22):
    """Drapeau en carte arrondie avec ombre et liseré blanc (ring = couleur de contour optionnelle)."""
    if scale <= 0.01 or alpha <= 0:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    x, y = -w / 2, -h / 2
    ctx.set_source_rgba(0, 0, 0, 0.45 * alpha)
    rrect(ctx, x + 6, y + 16, w, h, r)
    ctx.fill()
    ctx.set_source_rgba(*(ring or WHITE), alpha)
    rrect(ctx, x - border, y - border, w + 2 * border, h + 2 * border, r + border)
    ctx.fill()
    rrect(ctx, x, y, w, h, r)
    ctx.clip()
    ctx.translate(x, y)
    ctx.scale(w / surf.get_width(), h / surf.get_height())
    ctx.set_source_surface(surf, 0, 0)
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def pastille(ctx, s, cx, cy, size=34, bg=RED, fg=WHITE, padx=26, h=None, font=BODY):
    ctx.select_font_face(font)
    ctx.set_font_size(size)
    ew = ctx.text_extents(s)[2]
    h = h or size * 1.75
    w = ew + 2 * padx
    ctx.set_source_rgb(*bg)
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, h / 2)
    ctx.fill()
    texte(ctx, s, cx, cy, size, fg, font)
    return w


def minuteur(ctx, cx, cy, rad, frac, label, col=RED):
    """Anneau qui se vide (frac = part restante) + chiffre au centre."""
    ctx.set_line_width(16)
    ctx.set_source_rgba(1, 1, 1, 0.12)
    ctx.arc(cx, cy, rad, 0, 2 * math.pi)
    ctx.stroke()
    if frac > 0:
        ctx.set_source_rgb(*col)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.arc(cx, cy, rad, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac)
        ctx.stroke()
    ctx.set_source_rgb(*INK)
    ctx.arc(cx, cy, rad - 10, 0, 2 * math.pi)
    ctx.fill()
    texte(ctx, label, cx, cy + 2, rad * 0.95, WHITE, TITLE)


def coche(ctx, cx, cy, r, ok=True, scale=1.0):
    if scale <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.set_source_rgb(*(GREEN if ok else RED))
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(*WHITE)
    ctx.set_line_width(r * 0.24)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if ok:
        ctx.move_to(-r * 0.45, 0)
        ctx.line_to(-r * 0.1, r * 0.35)
        ctx.line_to(r * 0.5, -r * 0.35)
    else:
        ctx.move_to(-r * 0.38, -r * 0.38)
        ctx.line_to(r * 0.38, r * 0.38)
        ctx.move_to(r * 0.38, -r * 0.38)
        ctx.line_to(-r * 0.38, r * 0.38)
    ctx.stroke()
    ctx.restore()


def cercle_revele(ctx, cx, cy, rad, p, col=RED):
    """Cercle dessine a la main autour de la reponse (p de 0 a 1)."""
    if p <= 0:
        return
    ctx.set_source_rgb(*col)
    ctx.set_line_width(14)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1.0, 0.82)
    ctx.arc(0, 0, rad, -2.2, -2.2 + 2 * math.pi * 1.08 * p)
    ctx.restore()
    ctx.stroke()


# ---------- son ----------
class Son:
    def __init__(self, total):
        self.total = total
        self.buf = np.zeros(int((total + 1) * SR), np.float32)

    def add(self, t, sig, gain=1.0):
        i = int(t * SR)
        if i >= len(self.buf):
            return
        n = min(len(sig), len(self.buf) - i)
        self.buf[i:i + n] += gain * sig[:n]

    @staticmethod
    def ton(f, d, a=0.3, dec=8.0, wave_="sin"):
        tt = np.arange(int(d * SR)) / SR
        ph = 2 * np.pi * f * tt
        if wave_ == "tri":
            s = 2 / np.pi * np.arcsin(np.sin(ph))
        else:
            s = np.sin(ph)
        env = np.exp(-dec * tt) * np.minimum(1, tt * 400)
        return (a * s * env).astype(np.float32)

    def tick(self, t, high=False):
        self.add(t, self.ton(1900 if high else 1500, 0.05, 0.35, 70))
        self.add(t, self.ton(3800, 0.03, 0.08, 120))

    def ding(self, t):
        self.add(t, self.ton(988, 0.9, 0.32, 5) + self.ton(1319, 0.9, 0.22, 5))
        self.add(t, self.ton(1976, 0.5, 0.06, 9))

    def buzz(self, t):
        tt = np.arange(int(0.35 * SR)) / SR
        s = 0.22 * np.sign(np.sin(2 * np.pi * 140 * tt)) * np.exp(-6 * tt)
        self.add(t, s.astype(np.float32))

    def whoosh(self, t, d=0.4):
        n = int(d * SR)
        noise = np.random.default_rng(int(t * 1000)).standard_normal(n).astype(np.float32)
        k = np.ones(24, np.float32) / 24
        noise = np.convolve(noise, k, "same")
        env = np.sin(np.pi * np.arange(n) / n) ** 2
        self.add(t, 0.5 * noise * env)

    def pop(self, t):
        tt = np.arange(int(0.12 * SR)) / SR
        s = 0.35 * np.sin(2 * np.pi * (380 + 900 * tt) * tt) * np.exp(-30 * tt)
        self.add(t, s.astype(np.float32))

    def fanfare(self, t):
        for j, f in enumerate((523, 659, 784, 1047)):
            self.add(t + j * 0.11, self.ton(f, 0.5, 0.28, 5, "tri"))
        self.add(t + 0.45, self.ton(523, 1.4, 0.18, 2.2, "tri") + self.ton(659, 1.4, 0.15, 2.2, "tri") + self.ton(784, 1.4, 0.15, 2.2, "tri"))

    def musique(self, bpm=124, gain=0.55, fin=None):
        """Boucle discrete : kick, charleston, basse et arpege (la mineur, fa, do, sol)."""
        fin = fin or self.total
        beat = 60 / bpm
        prog_ = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (130.8, 164.8, 196.0), (196.0, 246.9, 293.7)]
        rng = np.random.default_rng(7)
        nb = int(fin / beat)
        for b in range(nb):
            t = b * beat
            tt = np.arange(int(0.22 * SR)) / SR
            kick = 0.5 * np.sin(2 * np.pi * (110 * tt - 120 * tt * tt)) * np.exp(-16 * tt)
            self.add(t, kick.astype(np.float32), gain)
            hat = rng.standard_normal(int(0.04 * SR)).astype(np.float32)
            hat = (hat - np.convolve(hat, np.ones(6) / 6, "same")) * np.exp(-90 * np.arange(len(hat)) / SR)
            self.add(t + beat / 2, 0.12 * hat, gain)
            ch = prog_[(b // 8) % 4]
            if b % 2 == 0:
                self.add(t, self.ton(ch[0] / 2, beat * 1.8, 0.22, 3, "tri"), gain)
            for k in range(2):
                f = ch[(b * 2 + k) % 3] * 2
                self.add(t + k * beat / 2, self.ton(f, beat * 0.45, 0.07, 9, "tri"), gain)
        # fondu final
        i0, i1 = int((fin - 1.2) * SR), int(fin * SR)
        if 0 < i0 < i1 <= len(self.buf):
            pass

    def ecrit(self, path):
        b = self.buf[:int(self.total * SR)]
        b = b / max(1.0, float(np.abs(b).max()) / 0.9)
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((b * 32767).astype(np.int16).tobytes())


# ---------- rendu ----------
def rendu(draw, total, son, out, stills=None):
    """draw(ctx, t) dessine une image. stills : liste de temps -> PNG de controle seulement."""
    polices()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    if stills is not None:
        paths = []
        for t in stills:
            ctx.save()
            draw(ctx, t)
            ctx.restore()
            p = out.replace(".mp4", f"_{t:05.2f}.png")
            surf.write_to_png(p)
            paths.append(p)
        return paths
    wav = out.replace(".mp4", ".wav")
    son.ecrit(wav)
    tmp = out.replace(".mp4", "_v.mp4")
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    n = int(round(total * FPS))
    for i in range(n):
        ctx.save()
        draw(ctx, i / FPS)
        ctx.restore()
        surf.flush()
        pr.stdin.write(bytes(surf.get_data()))
    pr.stdin.close()
    pr.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", wav, "-c:v", "copy",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(tmp)
    os.remove(wav)
    return out


# =====================================================================================
# THEME V2 « ARENA » (22 dec. 2026, demande de Zak : plus de dynamisme)
# Fond anime (rayons qui tournent, lignes de vitesse), couleur par niveau, camera qui pousse et tremble,
# confettis, flash, carton plein ecran a chaque niveau, barre de temps, progression en segments.
# =====================================================================================
LVL_COL = {"EASY": hx("#19D27A"), "MEDIUM": hx("#FF9F1C"), "HARD": hx("#FF3347"),
           "EXPERT": hx("#A25CFF"), "IMPOSSIBLE": hx("#A25CFF")}


def lerp(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


_VIG = None


def fond_anime(ctx, t, col):
    """Fond qui bouge : degrade de la couleur du niveau, rayons tournants, lignes de vitesse, vignette."""
    global _VIG
    g = cairo.RadialGradient(W / 2, 820, 60, W / 2, 820, 1250)
    g.add_color_stop_rgb(0, *lerp((0.02, 0.02, 0.04), col, 0.62))
    g.add_color_stop_rgb(0.55, *lerp((0.02, 0.02, 0.04), col, 0.22))
    g.add_color_stop_rgb(1, 0.02, 0.02, 0.035)
    ctx.set_source(g)
    ctx.paint()
    # rayons
    ctx.save()
    ctx.translate(W / 2, 820)
    ctx.rotate(t * 0.22)
    n = 16
    for k in range(n):
        if k % 2:
            continue
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        ctx.move_to(0, 0)
        ctx.arc(0, 0, 1500, a0, a1)
        ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, 0.055)
    ctx.fill()
    ctx.restore()
    # lignes de vitesse diagonales
    ctx.save()
    ctx.set_source_rgba(1, 1, 1, 0.07)
    for k in range(12):
        sp = 700 + 260 * (k % 4)
        x = ((k * 397 + t * sp) % (W + 900)) - 450
        y = (k * 173) % H
        L = 160 + 90 * (k % 3)
        ctx.move_to(x, y)
        ctx.line_to(x + L, y + L * 0.35)
        ctx.line_to(x + L + 8, y + L * 0.35 + 4)
        ctx.line_to(x + 8, y + 4)
        ctx.close_path()
    ctx.fill()
    ctx.restore()
    if _VIG is None:
        _VIG = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(_VIG)
        v = cairo.RadialGradient(W / 2, H / 2, H * 0.32, W / 2, H / 2, H * 0.72)
        v.add_color_stop_rgba(0, 0, 0, 0, 0)
        v.add_color_stop_rgba(1, 0, 0, 0, 0.6)
        c.set_source(v)
        c.paint()
    ctx.set_source_surface(_VIG, 0, 0)
    ctx.paint()


def camera(ctx, zoom=1.0, dx=0.0, dy=0.0, cx=W / 2, cy=H / 2):
    ctx.translate(cx + dx, cy + dy)
    ctx.scale(zoom, zoom)
    ctx.translate(-cx, -cy)


def secousse(t, t0, amp=18, d=0.35):
    """Decalage (dx, dy) qui s'amortit apres t0."""
    u = t - t0
    if u < 0 or u > d:
        return 0.0, 0.0
    k = (1 - u / d) ** 2
    return amp * k * math.sin(u * 95), amp * 0.6 * k * math.cos(u * 77)


def flash(ctx, t, t0, d=0.18, col=WHITE, amax=0.55):
    u = t - t0
    if 0 <= u < d:
        ctx.set_source_rgba(*col, amax * (1 - u / d))
        ctx.paint()


PALETTE_CONF = [hx("#FF3347"), hx("#FFC83D"), hx("#19D27A"), hx("#3D8BFF"), WHITE, hx("#A25CFF")]


def confettis(ctx, t, t0, x, y, n=70, seed=1, d=1.6):
    u = t - t0
    if u < 0 or u > d:
        return
    rng = np.random.default_rng(seed)
    a = rng.uniform(-math.pi, 0, n)
    v = rng.uniform(700, 1500, n)
    vx, vy = np.cos(a) * v, np.sin(a) * v
    rot = rng.uniform(0, 6.28, n)
    spin = rng.uniform(-12, 12, n)
    cols = rng.integers(0, len(PALETTE_CONF), n)
    alpha = 1.0 if u < d * 0.7 else (d - u) / (d * 0.3)
    for i in range(n):
        px = x + vx[i] * u * 0.85
        py = y + vy[i] * u + 0.5 * 2300 * u * u
        ctx.save()
        ctx.translate(px, py)
        ctx.rotate(rot[i] + spin[i] * u)
        ctx.set_source_rgba(*PALETTE_CONF[cols[i]], alpha)
        ctx.rectangle(-9, -5, 18, 10)
        ctx.fill()
        ctx.restore()


def titre_sport(ctx, s, y, col, size=86):
    """Titre penche avec barre de couleur derriere (look sport)."""
    ctx.save()
    ctx.translate(W / 2, y)
    ctx.transform(cairo.Matrix(1, 0, -0.18, 1, 0, 0))
    ctx.select_font_face(TITLE)
    ctx.set_font_size(size)
    w = min(W - 120, ctx.text_extents(s)[2])
    ctx.set_source_rgba(*col, 0.95)
    ctx.rectangle(-w / 2 - 34, -size * 0.62, w + 68, size * 1.24)
    ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.35)
    ctx.rectangle(-w / 2 - 34, size * 0.5, w + 68, size * 0.12)
    ctx.fill()
    texte(ctx, s, 0, 0, size, WHITE, TITLE, stroke=9, maxw=W - 140)
    ctx.restore()


def segments(ctx, n, cur, col, t, y=300):
    """Progression : n segments, ceux passes allumes, le courant clignote."""
    gap = 10
    w = (900 - gap * (n - 1)) / n
    x0 = (W - 900) / 2
    for i in range(n):
        if i < cur:
            ctx.set_source_rgba(*col, 1)
        elif i == cur:
            ctx.set_source_rgba(*col, 0.55 + 0.45 * abs(math.sin(t * 6)))
        else:
            ctx.set_source_rgba(1, 1, 1, 0.16)
        rrect(ctx, x0 + i * (w + gap), y - 9, w, 18, 9)
        ctx.fill()


def barre_temps(ctx, frac, label, y=1180, t=0.0):
    """Barre de temps pleine largeur + pastille du chiffre. Vert -> orange -> rouge."""
    x0, w, h = 140, 860, 30
    ctx.set_source_rgba(1, 1, 1, 0.14)
    rrect(ctx, x0, y - h / 2, w, h, h / 2)
    ctx.fill()
    col = LVL_COL["EASY"] if frac > 0.6 else (LVL_COL["MEDIUM"] if frac > 0.3 else LVL_COL["HARD"])
    if frac > 0.01:
        ctx.set_source_rgb(*col)
        rrect(ctx, x0, y - h / 2, max(h, w * frac), h, h / 2)
        ctx.fill()
    # pastille chiffre qui « bat » a chaque seconde
    beat = 1 + 0.18 * max(0.0, 1 - ((t % 1.0) / 0.25))
    ctx.save()
    ctx.translate(86, y)
    ctx.scale(beat, beat)
    ctx.set_source_rgb(*col)
    ctx.arc(0, 0, 52, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(*INK)
    ctx.arc(0, 0, 42, 0, 2 * math.pi)
    ctx.fill()
    texte(ctx, label, 0, 2, 50, WHITE, TITLE)
    ctx.restore()


def carton_niveau(ctx, u, num, lvl, col, d=0.75):
    """Carton plein ecran « LEVEL 3 / HARD » : bande penchee qui traverse l'ecran."""
    if u < 0 or u > d:
        return
    if u < 0.16:
        x = -W * (1 - ease_out(u / 0.16))
    elif u > d - 0.16:
        x = W * ease_out((u - (d - 0.16)) / 0.16)
    else:
        x = 0
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.45 * (1 - abs(x) / W))
    ctx.paint()
    ctx.translate(x, H / 2 - 60)
    ctx.rotate(-0.12)
    ctx.set_source_rgb(*col)
    ctx.rectangle(-200, -230, W + 400, 460)
    ctx.fill()
    ctx.set_source_rgb(*INK)
    ctx.rectangle(-200, 200, W + 400, 30)
    ctx.fill()
    texte(ctx, f"LEVEL {num}", W / 2, -70, 150, WHITE, TITLE, stroke=12)
    texte(ctx, lvl, W / 2, 95, 110, INK if lvl in ("EASY", "MEDIUM") else WHITE, TITLE)
    ctx.restore()


def bouton_follow(ctx, cx, cy, s=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    ctx.set_source_rgb(*hx("#1877F2"))
    rrect(ctx, -220, -62, 440, 124, 62)
    ctx.fill()
    texte(ctx, "+  FOLLOW", 0, 0, 56, WHITE, TITLE)
    ctx.restore()


# =====================================================================================
# ANIMATEUR : robot presentateur (original, propre a la marque). Il se cache derriere le drapeau,
# sa visiere s'allume quand il parle (barres qui suivent la voix), il cligne, reagit (content, choque).
# =====================================================================================
CYAN = hx("#3DF5FF")
ACIER, ACIER2 = hx("#2A3142"), hx("#3A4358")


def robot_tete(ctx, cx, cy, s=1.0, t=0.0, bouche=0.0, humeur="neutre", accent=RED, regard=0.0):
    """Tete du robot (dessinee AVANT le drapeau pour qu'il soit derriere). bouche 0..1 = volume de la voix."""
    ctx.save()
    ctx.translate(cx, cy + 6 * math.sin(t * 2.2))
    ctx.scale(s, s)
    ctx.rotate(0.04 * math.sin(t * 1.3))
    # antenne
    ctx.set_source_rgb(*ACIER2)
    ctx.set_line_width(10)
    ctx.move_to(0, -120)
    ctx.line_to(8 * math.sin(t * 3), -185)
    ctx.stroke()
    glow = 0.6 + 0.4 * abs(math.sin(t * 4))
    ctx.set_source_rgba(*accent, glow)
    ctx.arc(8 * math.sin(t * 3), -192, 20, 0, 2 * math.pi)
    ctx.fill()
    # oreilles
    for sx in (-1, 1):
        ctx.set_source_rgb(*ACIER2)
        rrect(ctx, sx * 170 - 22, -50, 44, 100, 18)
        ctx.fill()
        ctx.set_source_rgb(*accent)
        rrect(ctx, sx * 170 - 10, -30, 20, 60, 8)
        ctx.fill()
    # tete
    g = cairo.LinearGradient(0, -130, 0, 130)
    g.add_color_stop_rgb(0, *ACIER2)
    g.add_color_stop_rgb(1, *ACIER)
    ctx.set_source(g)
    rrect(ctx, -160, -125, 320, 250, 60)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.12)
    rrect(ctx, -140, -112, 280, 40, 20)
    ctx.fill()
    # visiere
    ctx.set_source_rgb(0.02, 0.03, 0.05)
    rrect(ctx, -125, -75, 250, 160, 40)
    ctx.fill()
    ex = 14 * regard
    # yeux
    cligne = 1.0
    ph = t % 3.7
    if ph < 0.12:
        cligne = max(0.1, abs(ph - 0.06) / 0.06)
    ctx.set_source_rgb(*CYAN)
    for sx in (-1, 1):
        x = sx * 52 + ex
        if humeur == "content":
            ctx.set_line_width(12)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.arc_negative(x, -10, 26, -0.2, math.pi + 0.2) if False else ctx.arc(x, 0, 26, math.pi + 0.3, 2 * math.pi - 0.3)
            ctx.stroke()
        elif humeur == "choc":
            ctx.arc(x, -15, 30, 0, 2 * math.pi)
            ctx.fill()
            ctx.set_source_rgb(0.02, 0.03, 0.05)
            ctx.arc(x, -15, 12, 0, 2 * math.pi)
            ctx.fill()
            ctx.set_source_rgb(*CYAN)
        else:
            h = 46 * cligne
            rrect(ctx, x - 20, -15 - h / 2, 40, h, 14)
            ctx.fill()
    # bouche : barres d'egaliseur qui suivent la voix
    n = 7
    for k in range(n):
        amp = bouche * (0.45 + 0.55 * abs(math.sin(t * 23 + k * 1.7)))
        hh = 6 + 34 * amp
        x = -60 + k * 20
        ctx.set_source_rgba(*CYAN, 0.55 + 0.45 * min(1, bouche * 2))
        rrect(ctx, x - 6, 52 - hh / 2, 12, hh, 5)
        ctx.fill()
    ctx.restore()


def robot_main(ctx, x, y, s=1.0, cote=1, t=0.0):
    """Main du robot qui tient le bord du drapeau (dessinee APRES le drapeau)."""
    ctx.save()
    ctx.translate(x, y + 3 * math.sin(t * 2.2))
    ctx.scale(s * cote, s)
    ctx.set_source_rgb(*ACIER2)
    rrect(ctx, -34, -30, 68, 56, 20)
    ctx.fill()
    for k in range(3):
        rrect(ctx, -30 + k * 22, 14, 18, 40, 9)
        ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.15)
    rrect(ctx, -26, -24, 52, 12, 6)
    ctx.fill()
    ctx.restore()
