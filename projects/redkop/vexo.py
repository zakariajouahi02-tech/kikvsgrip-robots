#!/usr/bin/env python3
"""VEXO, l'animateur de la chaine (personnage original, dessine en code, pas d'IA).
Nom tire de « vexillologie » (l'etude des drapeaux). Robot presentateur de quiz : tete-ecran qui affiche
ses expressions OU un drapeau, petit fanion qui flotte sur l'antenne, torse avec un globe, base qui flotte.
Personnalite : sur de lui, joueur, competitif, taquine le spectateur mais celebre quand il gagne. Jamais enfantin.
Voix : Adam robotise (core/audio, profil redkop).

  vexo(ctx, x, y, s, pose, t, accent, ecran=None, bouche=0)
  poses : salut, pense, bravo, choc, montre, malin, drapeau
"""
import math
import cairocffi as cairo
import rk
from rk import hx, rrect, texte, WHITE, INK, TITLE

COQUE, COQUE2, OMBRE = hx("#F2F4F8"), hx("#C9D0DC"), hx("#8A93A8")
ECRAN, CYAN = hx("#0A0E16"), hx("#3DF5FF")


def _bras(ctx, x0, y0, a1, a2, l1=95, l2=85, main="poing", accent=(1, 0, 0)):
    """Bras en deux segments (angles en radians, 0 = vers la droite, pi/2 = vers le bas)."""
    x1, y1 = x0 + l1 * math.cos(a1), y0 + l1 * math.sin(a1)
    x2, y2 = x1 + l2 * math.cos(a2), y1 + l2 * math.sin(a2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgb(*OMBRE)
    ctx.set_line_width(36)
    ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
    ctx.set_source_rgb(*COQUE2)
    ctx.set_line_width(28)
    ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
    ctx.set_source_rgb(*accent)  # coude
    ctx.arc(x1, y1, 15, 0, 2 * math.pi); ctx.fill()
    # main
    ctx.save()
    ctx.translate(x2, y2)
    ctx.rotate(a2)
    ctx.set_source_rgb(*COQUE)
    ctx.arc(14, 0, 30, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*OMBRE); ctx.set_line_width(4)
    ctx.arc(14, 0, 30, 0, 2 * math.pi); ctx.stroke()
    if main == "index":  # doigt tendu
        ctx.set_source_rgb(*COQUE)
        rrect(ctx, 30, -9, 52, 18, 9); ctx.fill()
        ctx.set_source_rgb(*OMBRE); ctx.set_line_width(3)
        rrect(ctx, 30, -9, 52, 18, 9); ctx.stroke()
    elif main == "pouce":
        ctx.set_source_rgb(*COQUE)
        rrect(ctx, 0, -62, 20, 40, 10); ctx.fill()
        ctx.set_source_rgb(*OMBRE); ctx.set_line_width(3)
        rrect(ctx, 0, -62, 20, 40, 10); ctx.stroke()
    ctx.restore()


def _visage(ctx, humeur, t, bouche):
    ctx.set_source_rgb(*CYAN)
    cl = 1.0
    if (t % 3.3) < 0.12:
        cl = 0.15
    for sx in (-1, 1):
        x = sx * 62
        if humeur == "content":
            ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.arc(x, 0, 30, math.pi + 0.35, 2 * math.pi - 0.35); ctx.stroke()
        elif humeur == "choc":
            ctx.arc(x, -10, 34, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgb(*ECRAN); ctx.arc(x, -10, 14, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgb(*CYAN)
        elif humeur == "malin":
            if sx < 0:
                rrect(ctx, x - 26, -18, 52, 14, 7); ctx.fill()
            else:
                rrect(ctx, x - 22, -40 * cl, 44, 60 * cl, 16); ctx.fill()
        elif humeur == "pense":
            rrect(ctx, x - 22 + 10, -45, 44, 50 * cl, 16); ctx.fill()
        elif humeur == "grimace":
            ctx.set_line_width(13); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            if sx < 0:  # oeil plisse >
                ctx.move_to(x - 26, -36); ctx.line_to(x + 18, -14); ctx.line_to(x - 26, 8); ctx.stroke()
            else:  # gros oeil rond qui louche
                ctx.arc(x, -14, 36, 0, 2 * math.pi); ctx.fill()
                ctx.set_source_rgb(*ECRAN); ctx.arc(x - 14, -6, 13, 0, 2 * math.pi); ctx.fill()
                ctx.set_source_rgb(*CYAN)
        else:
            rrect(ctx, x - 22, -38 * cl - 8, 44, 64 * cl, 16); ctx.fill()
    # bouche
    if humeur == "choc":
        ctx.set_line_width(10); ctx.arc(0, 62, 18, 0, 2 * math.pi); ctx.stroke()
    elif humeur == "content":
        ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.arc(0, 40, 34, 0.35, math.pi - 0.35); ctx.stroke()
    elif humeur == "malin":
        ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-30, 62); ctx.curve_to(-5, 72, 20, 66, 36, 50); ctx.stroke()
    elif humeur == "pense":
        ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-20, 64); ctx.line_to(24, 58); ctx.stroke()
    elif humeur == "grimace":  # grand sourire de travers, langue sortie
        ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-56, 40); ctx.curve_to(-30, 74, 30, 78, 60, 36); ctx.stroke()
        ctx.set_source_rgb(*hx("#FF5C8A"))
        ctx.move_to(-2, 66); ctx.curve_to(-6, 104, 34, 108, 34, 70); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(*hx("#C2185B")); ctx.set_line_width(4)
        ctx.move_to(15, 72); ctx.line_to(15, 94); ctx.stroke()
    else:
        for k in range(7):
            amp = bouche * (0.45 + 0.55 * abs(math.sin(t * 23 + k * 1.7)))
            hh = 8 + 40 * amp
            rrect(ctx, -66 + k * 22 - 6, 60 - hh / 2, 12, hh, 5); ctx.fill()


def vexo(ctx, x, y, s=1.0, pose="salut", t=0.0, accent=hx("#FF3347"), ecran=None, bouche=0.0, humeur=None):
    """Dessine VEXO, centre du torse en (x, y). ecran = surface cairo (drapeau) a afficher dans la tete."""
    hum = {"salut": "neutre", "pense": "pense", "bravo": "content", "choc": "choc", "montre": "neutre",
           "malin": "malin", "drapeau": "neutre"}[pose]
    hum = humeur or hum
    ctx.save()
    ctx.translate(x, y + 10 * math.sin(t * 2.0))
    ctx.scale(s, s)
    # base qui flotte (lueur)
    for r, a in ((120, 0.10), (85, 0.18), (55, 0.30)):
        ctx.set_source_rgba(*accent, a)
        ctx.save(); ctx.scale(1, 0.28); ctx.arc(0, 330 / 0.28 * 0.28 + 760, r, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgb(*COQUE2)
    rrect(ctx, -70, 175, 140, 50, 25); ctx.fill()
    ctx.set_source_rgb(*accent)
    rrect(ctx, -46, 196, 92, 12, 6); ctx.fill()
    # bras arriere selon la pose
    epaule_g, epaule_d = (-110, -40), (110, -40)
    bras = {
        "salut": ((2.1, 2.0, "poing"), (-0.9, -1.9, "poing")),
        "pense": ((2.0, 1.6, "poing"), (2.4, -2.2, "index")),
        "bravo": ((-2.3, -1.9, "poing"), (-0.8, -1.2, "poing")),
        "choc": ((-2.5, -2.0, "poing"), (-0.6, -1.1, "poing")),
        "montre": ((2.0, 1.7, "poing"), (-0.15, -0.05, "index")),
        "malin": ((2.6, 0.5, "poing"), (0.55, 2.6, "poing")),
        "drapeau": ((2.0, 1.7, "poing"), (-0.6, -1.4, "pouce")),
    }[pose]
    # torse
    g = cairo.LinearGradient(0, -110, 0, 170)
    g.add_color_stop_rgb(0, *COQUE); g.add_color_stop_rgb(1, *COQUE2)
    ctx.set_source(g)
    rrect(ctx, -115, -100, 230, 270, 70); ctx.fill()
    ctx.set_source_rgb(*OMBRE); ctx.set_line_width(5)
    rrect(ctx, -115, -100, 230, 270, 70); ctx.stroke()
    # globe sur le torse
    ctx.set_source_rgb(*accent); ctx.arc(0, 45, 48, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(5)
    ctx.arc(0, 45, 48, 0, 2 * math.pi); ctx.stroke()
    ctx.save(); ctx.translate(0, 45); ctx.scale(0.45, 1); ctx.arc(0, 0, 48, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
    ctx.move_to(-48, 45); ctx.line_to(48, 45); ctx.stroke()
    for (sx, (a1, a2, m)) in zip((-1, 1), bras):
        ex, ey = epaule_g if sx < 0 else epaule_d
        _bras(ctx, ex, ey, a1, a2, main=m, accent=accent)
    # cou
    ctx.set_source_rgb(*OMBRE); rrect(ctx, -30, -130, 60, 40, 12); ctx.fill()
    # tete-ecran
    ctx.save()
    ctx.translate(0, -255)
    ctx.rotate(0.05 * math.sin(t * 1.4) + (0.12 if pose == "pense" else 0) - (0.08 if pose == "malin" else 0))
    # antenne + fanion qui flotte
    ctx.set_source_rgb(*OMBRE); ctx.set_line_width(9)
    ctx.move_to(70, -140); ctx.line_to(90, -235); ctx.stroke()
    ctx.set_source_rgb(*accent)
    w = 10 * math.sin(t * 7)
    ctx.move_to(90, -235); ctx.curve_to(120, -228 + w, 135, -222 - w, 160, -212 + w)
    ctx.line_to(92, -190); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*WHITE); ctx.arc(90, -240, 11, 0, 2 * math.pi); ctx.fill()
    # coque de la tete
    ctx.set_source_rgb(*OMBRE); rrect(ctx, -195, -150, 390, 300, 70); ctx.fill()
    g = cairo.LinearGradient(0, -145, 0, 145)
    g.add_color_stop_rgb(0, *COQUE); g.add_color_stop_rgb(1, *COQUE2)
    ctx.set_source(g); rrect(ctx, -188, -143, 376, 286, 64); ctx.fill()
    # oreilles accent
    for sx in (-1, 1):
        ctx.set_source_rgb(*accent); rrect(ctx, sx * 196 - 14, -48, 28, 96, 14); ctx.fill()
    # ecran
    ctx.set_source_rgb(*ECRAN); rrect(ctx, -158, -112, 316, 224, 44); ctx.fill()
    ctx.save(); rrect(ctx, -158, -112, 316, 224, 44); ctx.clip()
    if pose == "drapeau" and ecran is not None:
        ctx.save(); ctx.translate(-158, -112)
        ctx.scale(316 / ecran.get_width(), 224 / ecran.get_height())
        ctx.set_source_surface(ecran, 0, 0); ctx.paint(); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.18)
        for yy in range(-112, 112, 8):
            ctx.rectangle(-158, yy, 316, 3)
        ctx.fill()
    elif pose == "pense":
        _visage(ctx, hum, t, bouche)
        texte(ctx, "?", 120, -70, 70, CYAN, TITLE)
    else:
        _visage(ctx, hum, t, bouche)
    # reflet
    ctx.set_source_rgba(1, 1, 1, 0.07)
    ctx.move_to(-158, -112); ctx.line_to(20, -112); ctx.line_to(-80, 112); ctx.line_to(-158, 112); ctx.close_path(); ctx.fill()
    ctx.restore()
    ctx.restore()
    ctx.restore()


if __name__ == "__main__":
    import os
    from PIL import Image
    rk.polices()
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    poses = [("salut", "EASY", "\"Guess the flag!\""), ("pense", "MEDIUM", "\"Hmm... too easy?\""),
             ("bravo", "EASY", "\"Correct!\""), ("choc", "IMPOSSIBLE", "\"Level four?!\""),
             ("montre", "HARD", "\"Follow!\""), ("malin", "HARD", "\"Nobody passes level 4.\""),
             ("drapeau", "MEDIUM", "\"Which one is this?\"")]
    cw, ch = 540, 860
    sheet = cairo.ImageSurface(cairo.FORMAT_ARGB32, cw * 4, ch * 2 + 120)
    c = cairo.Context(sheet)
    c.set_source_rgb(0.05, 0.05, 0.08); c.paint()
    texte(c, "VEXO  ·  THE FLAG QUIZ HOST", cw * 2, 62, 64, WHITE, TITLE)
    flag = rk.flag_surface("GH", 320, 240)
    for k, (p, lvl, line) in enumerate(poses):
        col = rk.LVL_COL[lvl]
        x0, y0 = (k % 4) * cw, 120 + (k // 4) * ch
        c.save(); c.rectangle(x0 + 8, y0 + 8, cw - 16, ch - 16); c.clip()
        g = cairo.RadialGradient(x0 + cw / 2, y0 + ch / 2, 20, x0 + cw / 2, y0 + ch / 2, ch * 0.7)
        g.add_color_stop_rgb(0, *rk.lerp((0.02, 0.02, 0.04), col, 0.55)); g.add_color_stop_rgb(1, 0.03, 0.03, 0.05)
        c.set_source(g); c.paint()
        vexo(c, x0 + cw / 2, y0 + ch * 0.62, 0.62, p, t=1.0 + k, accent=col, ecran=flag, bouche=0.7 if p in ("salut", "montre") else 0)
        texte(c, p.upper(), x0 + cw / 2, y0 + 50, 40, WHITE, TITLE)
        texte(c, line, x0 + cw / 2, y0 + ch - 50, 30, rk.GOLD, rk.BODY, maxw=cw - 60)
        c.restore()
    # 8e case : profil (photo de page)
    x0, y0 = 3 * cw, 120 + ch
    c.save(); c.rectangle(x0 + 8, y0 + 8, cw - 16, ch - 16); c.clip()
    c.set_source_rgb(*rk.RED); c.paint()
    c.save(); c.translate(x0 + cw / 2, y0 + ch / 2 + 40); c.arc(0, 0, 230, 0, 2 * math.pi); c.clip()
    c.set_source_rgb(*rk.hx("#1B2030")); c.paint()
    vexo(c, 0, 330, 0.95, "malin", t=2.0, accent=rk.RED)
    c.restore()
    texte(c, "PHOTO DE PROFIL", x0 + cw / 2, y0 + 50, 36, WHITE, TITLE)
    c.restore()
    p = os.path.join(OUT, "_vexo.png"); sheet.write_to_png(p)
    Image.open(p).convert("RGB").save(os.path.join(OUT, "vexo_planche.jpg"), quality=88); os.remove(p)
    print("ok")
