#!/usr/bin/env python3
"""Formats Red Kop Daily. Chaque format prend un « spec » (dict JSON) et renvoie (draw, total, son).

  guess_flag   GUESS THE FLAG : gros drapeau, 4 choix, 3 s par drapeau, niveaux de plus en plus durs
  odd_flag     FIND THE ODD FLAG : grille du meme drapeau, un seul est faux (couleurs, miroir, nuance)
"""
import json
import math
import os

import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.audio import sons as SONS  # banque commune (CC0 Kenney + synthese maison), profil « redkop »

import rk
from rk import (BODY, BODY2, CARD, GOLD, GREEN, INK, MUTED, RED, TITLE, WHITE, W, H)

HERE = os.path.dirname(os.path.abspath(__file__))
PAYS = json.load(open(os.path.join(HERE, "data", "pays.json")))["pays"]
NIVEAUX = {"EASY": GREEN, "MEDIUM": GOLD, "HARD": RED, "EXPERT": (0.72, 0.45, 1.0), "IMPOSSIBLE": (0.72, 0.45, 1.0)}


def nom(c):
    return PAYS[c]["name"]


def entete(ctx, titre, sous=None, sous_col=RED, y=330):
    rk.logo(ctx)
    rk.texte(ctx, titre, W / 2, y, 88, WHITE, rk.TITLE, stroke=10, maxw=W - 120)
    if sous:
        rk.pastille(ctx, sous, W / 2, y + 92, 32, sous_col, INK if sous_col in (GOLD, GREEN) else WHITE)


def points(ctx, n, cur, y=1555):
    """Progression des manches (petits ronds sous le contenu)."""
    gap = 46
    x0 = W / 2 - (n - 1) * gap / 2
    for i in range(n):
        ctx.set_source_rgb(*(RED if i == cur else (WHITE if i < cur else MUTED)))
        ctx.arc(x0 + i * gap, y, 11 if i == cur else 8, 0, 2 * math.pi)
        ctx.fill()


def fin(ctx, t, t0, question, sous, score=None):
    p = max(0.02, rk.ease_back(rk.prog(t, t0, 0.5)))
    rk.logo(ctx)
    ctx.save()
    ctx.translate(W / 2, 820)
    ctx.scale(p, p)
    rk.texte(ctx, question[0], 0, -160, 92, WHITE, TITLE, stroke=10, maxw=W - 100)
    rk.texte(ctx, question[1], 0, -50, 92, WHITE, TITLE, stroke=10, maxw=W - 100)
    if score:
        rk.texte(ctx, score, 0, 170, 230, GOLD, TITLE, stroke=14)
    ctx.restore()
    a = rk.prog(t, t0 + 0.6, 0.4)
    if a > 0:
        rk.texte(ctx, sous, W / 2, 1330, 40, WHITE, BODY, alpha=a, maxw=W - 140)


# ------------------------------------------------------------------ GUESS THE FLAG
def guess_flag(spec):
    """spec = {"title": "GUESS THE FLAG", "rounds": [{"code": "MA", "options": ["MA","TN","DZ","LY"], "level": "EASY"}, ...]}"""
    rounds = spec["rounds"]
    THINK, REVEAL, IN = spec.get("think", 3.0), 1.4, 0.35
    per = IN + THINK + REVEAL
    n = len(rounds)
    t_fin = n * per
    total = t_fin + 3.6
    FW, FH, FCY = 760, 570, 760
    opt_pos = [(290, 1300), (790, 1300), (290, 1440), (790, 1440)]

    son = SONS.Mixeur(total, "redkop")
    son.musique()
    prev = None
    for i in range(n):
        t0 = i * per
        lvl = rounds[i].get("level", "EASY")
        if i:
            son.evenement(t0 - 0.15, "transition")
            son.evenement(t0 + 0.05, "apparition")
        if lvl != prev and i:
            son.evenement(t0 + 0.2, "niveau_suivant")
        prev = lvl
        if lvl in ("HARD", "EXPERT", "IMPOSSIBLE"):
            son.evenement(t0 + IN + THINK - 2.0, "suspense")
        for k in range(int(THINK)):
            son.evenement(t0 + IN + k, "tic_final" if k == int(THINK) - 1 else "tic")
        son.evenement(t0 + IN + THINK, "bonne_reponse")
    son.evenement(t_fin + 0.1, "victoire")

    def draw(ctx, t):
        rk.fond(ctx)
        if t >= t_fin:
            fin(ctx, t, t_fin, ("HOW MANY", "DID YOU GET?"), "Write your score. New challenge every day.", f"?/{n}")
            return
        i = min(n - 1, int(t // per))
        r = rounds[i]
        lt = t - i * per
        lvl = r.get("level", "EASY")
        entete(ctx, spec.get("title", "GUESS THE FLAG"), f"LEVEL {i + 1} · {lvl}", NIVEAUX.get(lvl, RED))
        reveal = lt >= IN + THINK
        pin = 1.0 if (i == 0 and lt < IN) else rk.ease_back(rk.prog(lt, 0, IN))
        ring = GREEN if reveal else None
        rk.carte(ctx, rk.flag_surface(r["code"], FW, FH), W / 2, FCY, FW, FH, scale=pin, ring=ring)
        # minuteur
        if not reveal:
            left = THINK - max(0.0, lt - IN)
            rk.minuteur(ctx, W / 2, 1135, 62, min(1, left / THINK), str(max(1, math.ceil(left - 1e-6))))
        else:
            rk.coche(ctx, W / 2, 1135, 62, True, rk.ease_back(rk.prog(lt, IN + THINK, 0.3)))
        # choix
        for k, c in enumerate(r["options"]):
            x, y = opt_pos[k]
            ok = c == r["code"]
            a = max(0.02, rk.ease_out(rk.prog(lt, 0.1 + 0.05 * k, 0.25))) if i else 1.0
            if reveal:
                bg = GREEN if ok else CARD
                fg = INK if ok else MUTED
            else:
                bg, fg = CARD, WHITE
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(a, a)
            ctx.set_source_rgb(*bg)
            rk.rrect(ctx, -235, -55, 470, 110, 55)
            ctx.fill()
            if not reveal:
                ctx.set_source_rgba(1, 1, 1, 0.18)
                ctx.set_line_width(3)
                rk.rrect(ctx, -235, -55, 470, 110, 55)
                ctx.stroke()
            rk.texte(ctx, "ABCD"[k], -185, 0, 34, RED if not reveal else fg, TITLE)
            rk.texte(ctx, nom(c), 20, 0, 38, fg, BODY, maxw=330)
            ctx.restore()
        points(ctx, n, i)

    return draw, total, son


# ------------------------------------------------------------------ FIND THE ODD FLAG
GRILLES = {4: (2, 2, 440), 6: (2, 3, 340), 9: (3, 3, 300)}


def odd_flag(spec):
    """spec = {"rounds": [{"code": "MA", "n": 4, "mode": "swap", "fake": 2, "level": "EASY"}, ...]}"""
    rounds = spec["rounds"]
    THINK, REVEAL, IN = spec.get("think", 5.0), 1.8, 0.4
    per = IN + THINK + REVEAL
    n = len(rounds)
    t_fin = n * per
    total = t_fin + 3.6
    son = SONS.Mixeur(total, "redkop")
    son.musique()
    for i in range(n):
        t0 = i * per
        lvl = rounds[i].get("level", "EASY")
        if i:
            son.evenement(t0 - 0.15, "transition")
        son.evenement(t0 + 0.05, "apparition")
        if lvl in ("HARD", "EXPERT", "IMPOSSIBLE"):
            son.evenement(t0 + IN + THINK - 2.0, "suspense")
        for k in range(int(THINK)):
            son.evenement(t0 + IN + k, "tic_final" if k >= int(THINK) - 2 else "tic")
        son.evenement(t0 + IN + THINK, "faux_trouve")
    son.evenement(t_fin + 0.1, "victoire")

    def draw(ctx, t):
        rk.fond(ctx)
        if t >= t_fin:
            fin(ctx, t, t_fin, ("HOW MANY FAKES", "DID YOU SPOT?"), "Write your score. New challenge every day.", f"?/{n}")
            return
        i = min(n - 1, int(t // per))
        r = rounds[i]
        lt = t - i * per
        lvl = r.get("level", "EASY")
        entete(ctx, "FIND THE ODD FLAG", f"{nom(r['code']).upper()} · {lvl}", NIVEAUX.get(lvl, RED), y=320)
        cols, rows, cw = GRILLES[r["n"]]
        ch = cw * 3 / 4
        gx, gy = 40, 46
        tw, th = cols * cw + (cols - 1) * gx, rows * ch + (rows - 1) * gy
        x0, y0 = W / 2 - tw / 2 + cw / 2, 900 - th / 2 + ch / 2
        reveal = lt >= IN + THINK
        real = rk.flag_surface(r["code"], int(cw), int(ch))
        fake = rk.flag_surface(r["code"], int(cw), int(ch), r["mode"], {"HARD": 0.32, "EXPERT": 0.22, "IMPOSSIBLE": 0.16}.get(lvl, 0.45))
        for k in range(r["n"]):
            cx, cy = x0 + (k % cols) * (cw + gx), y0 + (k // cols) * (ch + gy)
            s = 1.0 if (i == 0 and lt < IN) else rk.ease_back(rk.prog(lt, 0.03 * k, IN))
            isf = k == r["fake"]
            alpha = 1.0 if (not reveal or isf) else 0.35
            rk.carte(ctx, fake if isf else real, cx, cy, cw, ch, scale=s, alpha=alpha, border=6, r=16,
                     ring=(RED if (reveal and isf) else None))
            if reveal and isf:
                p = rk.prog(lt, IN + THINK, 0.45)
                rk.cercle_revele(ctx, cx, cy, cw * 0.66, p)
                if p >= 1:
                    rk.pastille(ctx, "FAKE", cx, cy - ch / 2 - 34, 34, RED, WHITE)
        if not reveal:
            left = THINK - max(0.0, lt - IN)
            rk.minuteur(ctx, W / 2, 1440, 62, min(1, left / THINK), str(max(1, math.ceil(left - 1e-6))))
        else:
            hint = {"swap": "COLORS SWAPPED", "mirror": "FLIPPED", "shade": "WRONG SHADE"}[r["mode"]]
            rk.pastille(ctx, hint, W / 2, 1440, 40, WHITE, INK)
        points(ctx, n, i)

    return draw, total, son


FORMATS = {"guess_flag": guess_flag, "odd_flag": odd_flag}
