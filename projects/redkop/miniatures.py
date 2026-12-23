#!/usr/bin/env python3
"""Couvertures et miniatures (sans logo tant que le nom n'est pas choisi). Drapeaux exacts flag-icons.
  python3 miniatures.py   -> out/cover_facebook.jpg (1080x1920), out/thumb_youtube_short.jpg (1080x1920), out/thumb_youtube_16x9.jpg (1280x720)"""
import math, os
import cairocffi as cairo
import rk
from rk import W, H, WHITE, GOLD, INK, LVL_COL, TITLE, BODY

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
NIV = [("EASY", "ZA"), ("MEDIUM", "MA"), ("HARD", "RW"), ("IMPOSSIBLE", None)]


def carte_mystere(ctx, cx, cy, w, h, col):
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.45)
    rk.rrect(ctx, cx - w / 2 + 6, cy - h / 2 + 16, w, h, 22)
    ctx.fill()
    ctx.set_source_rgb(*WHITE)
    rk.rrect(ctx, cx - w / 2 - 8, cy - h / 2 - 8, w + 16, h + 16, 30)
    ctx.fill()
    ctx.set_source_rgb(*rk.lerp(col, (0, 0, 0), 0.35))
    rk.rrect(ctx, cx - w / 2, cy - h / 2, w, h, 22)
    ctx.fill()
    rk.texte(ctx, "?", cx, cy + 6, h * 0.72, WHITE, TITLE, stroke=10)
    ctx.restore()


def cover_facebook():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    rk.fond_anime(c, 0.6, LVL_COL["HARD"])
    rk.texte(c, "CAN YOU PASS", W / 2, 300, 112, WHITE, TITLE, stroke=14)
    rk.titre_sport(c, "ALL 4 LEVELS?", 440, GOLD, 120)
    fw, fh = 430, 322
    for k, (lvl, code) in enumerate(NIV):
        cx = 300 if k % 2 == 0 else W - 300
        cy = 700 + k * 262
        col = LVL_COL[lvl]
        c.save()
        c.translate(cx, cy)
        c.rotate(-0.06 if k % 2 == 0 else 0.06)
        c.translate(-cx, -cy)
        if code:
            rk.carte(c, rk.flag_surface(code, fw, fh), cx, cy, fw, fh, ring=col, border=10)
        else:
            carte_mystere(c, cx, cy, fw, fh, col)
        c.restore()
        rk.pastille(c, lvl, cx, cy + fh / 2 + 14, 38, col, INK if lvl in ("EASY", "MEDIUM") else WHITE, padx=28)
    s.write_to_png(os.path.join(OUT, "_c.png"))
    return "_c.png", "cover_facebook.jpg"


def thumb_short():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    col = LVL_COL["IMPOSSIBLE"]
    rk.fond_anime(c, 1.3, col)
    rk.titre_sport(c, "GUESS THE FLAG", 330, LVL_COL["HARD"], 104)
    rk.pastille(c, "EASY  >  IMPOSSIBLE", W / 2, 470, 46, GOLD, INK, padx=34)
    fw, fh = 860, 645
    c.save()
    c.translate(W / 2, 900)
    c.rotate(-0.04)
    c.translate(-W / 2, -900)
    rk.carte(c, rk.flag_surface("LS", fw, fh), W / 2, 900, fw, fh, ring=col, border=12)
    c.restore()
    rk.texte(c, "LEVEL 4", W / 2, 1330, 120, WHITE, TITLE, stroke=14)
    rk.texte(c, "CAN YOU NAME IT?", W / 2, 1460, 84, GOLD, TITLE, stroke=12)
    s.write_to_png(os.path.join(OUT, "_s.png"))
    return "_s.png", "thumb_youtube_short.jpg"


def thumb_16x9():
    w, h = 1280, 720
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, w, h)
    g.add_color_stop_rgb(0, *rk.lerp(LVL_COL["HARD"], (0, 0, 0), 0.25))
    g.add_color_stop_rgb(1, *rk.lerp(LVL_COL["IMPOSSIBLE"], (0, 0, 0), 0.45))
    c.set_source(g)
    c.paint()
    c.save()
    c.translate(360, 360)
    for k in range(0, 16, 2):
        a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
        c.move_to(0, 0)
        c.arc(0, 0, 1200, a0, a1)
        c.close_path()
    c.set_source_rgba(1, 1, 1, 0.06)
    c.fill()
    c.restore()
    rk.texte(c, "GUESS", 330, 190, 140, WHITE, TITLE, stroke=14)
    rk.texte(c, "THE FLAG", 330, 330, 120, WHITE, TITLE, stroke=14)
    rk.pastille(c, "EASY  >  IMPOSSIBLE", 330, 470, 40, GOLD, INK, padx=30)
    rk.texte(c, "8 FLAGS · 4 LEVELS", 330, 570, 44, WHITE, BODY, stroke=6)
    fw, fh = 270, 202
    pos = [(830, 210), (1110, 210), (830, 500), (1110, 500)]
    for (lvl, code), (x, y) in zip(NIV, pos):
        if code:
            rk.carte(c, rk.flag_surface(code, fw, fh), x, y, fw, fh, ring=LVL_COL[lvl], border=8, r=16)
        else:
            carte_mystere(c, x, y, fw, fh, LVL_COL[lvl])
        rk.pastille(c, lvl, x, y + fh / 2 + 28, 26, LVL_COL[lvl], INK if lvl in ("EASY", "MEDIUM") else WHITE, padx=18)
    s.write_to_png(os.path.join(OUT, "_t.png"))
    return "_t.png", "thumb_youtube_16x9.jpg"


if __name__ == "__main__":
    rk.polices()
    from PIL import Image
    for f in (cover_facebook, thumb_short, thumb_16x9):
        src, dst = f()
        Image.open(os.path.join(OUT, src)).convert("RGB").save(os.path.join(OUT, dst), quality=92)
        os.remove(os.path.join(OUT, src))
        print(dst)
