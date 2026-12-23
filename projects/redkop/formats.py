#!/usr/bin/env python3
"""Formats Red Kop Daily, theme « Arena » (v2, 22 dec. 2026). Chaque format prend un « spec » (dict JSON)
et renvoie (draw, total, son). Le son est synchronise par evenements (core/audio, profil « redkop »).

  guess_flag   GUESS THE FLAG : gros drapeau, 4 choix, 3 s par drapeau, niveaux EASY -> IMPOSSIBLE
  odd_flag     FIND THE ODD FLAG : grille du meme drapeau, un seul est faux (couleurs, miroir, nuance)

Mode rapide (spec "rapide": true, 23 dec.) : vise 70 % de retention : moins de 25 s, pas de CTA au milieu,
un seul carton (niveau 4), texte d'accroche en haut, fin courte avec Follow, fondu qui boucle sur la 1re image.

Rythme : premier drapeau visible des l'image 0, carton plein ecran a chaque nouveau niveau, CTA « follow »
entre MEDIUM et HARD (spec "cta": false pour le tester sans), fin sur une vraie question (le score).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.audio import sons as SONS  # banque commune (CC0 Kenney + synthese maison), profil « redkop »

import rk
from rk import BODY, BODY2, GOLD, GREEN, INK, LVL_COL, MUTED, RED, TITLE, WHITE, W, H

HERE = os.path.dirname(os.path.abspath(__file__))
PAYS = json.load(open(os.path.join(HERE, "data", "pays.json")))["pays"]
DURS = ("HARD", "EXPERT", "IMPOSSIBLE")
TIER = {"EASY": 1, "MEDIUM": 2, "HARD": 3, "EXPERT": 4, "IMPOSSIBLE": 4}
VOIX = os.path.join(HERE, "voix")  # banque de voix (annonceur Adam, data/voix_lignes.json)
V_NIVEAU = {"EASY": "fixe_06", "MEDIUM": "fixe_07", "HARD": "fixe_08", "EXPERT": "fixe_09", "IMPOSSIBLE": "fixe_09"}


def dire(son, t, cle, gain=1.0):
    """Place une ligne de la banque de voix si elle existe (sinon rien : le reel reste correct sans voix)."""
    f = os.path.join(VOIX, cle + ".ogg")
    if os.path.exists(f):
        return son.parole(t, f, gain=gain)
    return 0.0
SLAM, CTA, FIN = 0.75, 3.3, 3.8


def nom(c):
    return PAYS[c]["name"]


def plan(rounds, per, cta=True, slams="all", slam=SLAM, fin_d=FIN):
    """Segments du temps : manches, cartons de niveau, CTA du milieu, fin.
    slams = "all" (carton a chaque niveau), "last" (seulement avant le niveau 4, mode rapide) ou "none"."""
    segs, t, prev = [], 0.0, None
    cta_fait = not cta
    for i, r in enumerate(rounds):
        lvl = r.get("level", "EASY")
        if i and lvl != prev:
            if not cta_fait and lvl in DURS:
                segs.append(("cta", t, CTA, i))
                t += CTA
                cta_fait = True
            if slams == "all" or (slams == "last" and TIER.get(lvl, 1) >= 4):
                segs.append(("slam", t, slam, i))
                t += slam
        segs.append(("round", t, per, i))
        t += per
        prev = lvl
    segs.append(("fin", t, fin_d, len(rounds)))
    return segs, t + fin_d


def rythme(spec, think, reveal, intro):
    """Mode « rapide » (spec "rapide": true) : pense pour la retention (moins de 25 s, pas de CTA au milieu,
    un seul carton de niveau avant le niveau 4, fin courte, boucle vers le debut)."""
    rap = spec.get("rapide", False)
    return dict(
        think=spec.get("think", think), reveal=spec.get("reveal", reveal), intro=spec.get("intro", intro),
        cta=spec.get("cta", not rap), slams=spec.get("slams", "last" if rap else "all"),
        slam=0.6 if rap else SLAM, fin_d=1.7 if rap else FIN, boucle=spec.get("boucle", rap), rapide=rap)


def boucler(ctx, draw, u, fin_d):
    """Dernieres 0,3 s : fondu vers la premiere image, la video repart sans coupure (relectures)."""
    a = rk.prog(u, fin_d - 0.3, 0.3)
    if a > 0:
        ctx.push_group()
        draw(ctx, 0.0)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)


def accroche(ctx, t, texte_):
    """Texte d'accroche en haut de l'ecran pendant les 2,5 premieres secondes."""
    if not texte_ or t > 2.6:
        return
    p = 1 + 0.06 * math.sin(t * 9)  # visible des l'image 0 (c'est l'accroche), petit battement
    a = 1 - rk.prog(t, 2.3, 0.3)
    ctx.save()
    ctx.translate(W / 2, 165)
    ctx.scale(p, p)
    rk.texte(ctx, texte_, 0, 0, 54, GOLD, TITLE, stroke=9, alpha=a, maxw=W - 80)
    ctx.restore()


def seg_at(segs, t):
    for s in segs:
        if t < s[1] + s[2]:
            return s
    return segs[-1]


def hud(ctx, t, titre, i, n, lvl, col):
    rk.segments(ctx, n, i, col, t, y=250)
    rk.titre_sport(ctx, titre, 370, col)
    rk.pastille(ctx, f"LEVEL {TIER.get(lvl, 1)}  ·  {lvl}", W / 2, 465, 34, INK, col, padx=30)


def cta_milieu(ctx, u, col, n_ok):
    p = max(0.02, rk.ease_back(rk.prog(u, 0, 0.35)))
    ctx.save()
    ctx.translate(W / 2, 760)
    ctx.scale(p, p)
    rk.texte(ctx, f"{n_ok}/{n_ok} SO FAR?", 0, -120, 110, WHITE, TITLE, stroke=12)
    rk.texte(ctx, "THE HARD FLAGS", 0, 40, 76, GOLD, TITLE, stroke=10)
    rk.texte(ctx, "ARE COMING", 0, 130, 76, GOLD, TITLE, stroke=10)
    ctx.restore()
    s = max(0.02, rk.ease_back(rk.prog(u, 0.35, 0.3)))
    pulse = 1 + 0.05 * math.sin(u * 14)
    rk.bouton_follow(ctx, W / 2, 1180, s * pulse)


def fin(ctx, t, u, n, question, seed, follow=False):
    rk.logo(ctx)
    p = max(0.02, rk.ease_back(rk.prog(u, 0, 0.45)))
    ctx.save()
    ctx.translate(W / 2, 760)
    ctx.scale(p, p)
    rk.texte(ctx, question[0], 0, -200, 104, WHITE, TITLE, stroke=12, maxw=W - 100)
    rk.texte(ctx, question[1], 0, -80, 104, WHITE, TITLE, stroke=12, maxw=W - 100)
    b = 1 + 0.06 * math.sin(u * 7)
    ctx.scale(b, b)
    rk.texte(ctx, f"?/{n}", 0, 170, 250, GOLD, TITLE, stroke=16)
    ctx.restore()
    rk.confettis(ctx, t, t - u, W / 2, 900, n=90, seed=seed)
    a = rk.prog(u, 0.6, 0.4)
    if follow:
        s = max(0.02, rk.ease_back(rk.prog(u, 0.3, 0.3)))
        rk.bouton_follow(ctx, W / 2, 1290, s * 0.85)
    elif a > 0:
        rk.texte(ctx, "New challenge every day", W / 2, 1300, 44, WHITE, BODY, alpha=a)


# ------------------------------------------------------------------ GUESS THE FLAG
def guess_flag(spec):
    """spec = {"title": "GUESS THE FLAG", "cta": true,
               "rounds": [{"code": "MA", "options": ["MA","TN","DZ","LY"], "level": "EASY"}, ...]}"""
    rounds = spec["rounds"]
    R = rythme(spec, 3.0, 1.5, 0.35)
    THINK, REVEAL, IN = R["think"], R["reveal"], R["intro"]
    per = IN + THINK + REVEAL
    n = len(rounds)
    segs, total = plan(rounds, per, R["cta"], R["slams"], R["slam"], R["fin_d"])
    carton_avant_dernier = any(k == "slam" and i == n - 1 for k, _, _, i in segs)
    FW, FH, FCY = 760, 570, 845
    opt_pos = [(290, 1325), (790, 1325), (290, 1457), (790, 1457)]
    titre = spec.get("title", "GUESS THE FLAG")

    son = SONS.Mixeur(total, "redkop")
    son.musique()
    dire(son, 0.05, spec.get("hook", "fixe_02"))
    for kind, t0, d, i in segs:
        if kind == "slam":
            son.evenement(t0, "transition")
            son.evenement(t0 + 0.12, "niveau_suivant")
            dire(son, t0 + 0.1, V_NIVEAU.get(rounds[i].get("level", "EASY"), "fixe_16"))
        elif kind == "cta":
            son.evenement(t0 + 0.05, "cta")
            dire(son, t0 + 0.1, "fixe_17")
        elif kind == "fin":
            son.evenement(t0 + 0.05, "victoire")
            dire(son, t0 + (0.15 if R["rapide"] else 0.5), "fixe_18")
        else:
            lvl = rounds[i].get("level", "EASY")
            son.evenement(t0 + 0.02, "apparition")
            if i == len(rounds) - 1 and not carton_avant_dernier:
                dire(son, t0 + 0.05, "fixe_15")
            if lvl in DURS:
                son.evenement(t0 + IN + THINK - 2.0, "suspense")
            for k in range(int(THINK)):
                son.evenement(t0 + IN + k, "tic_final" if k == int(THINK) - 1 else "tic")
            son.evenement(t0 + IN + THINK, "bonne_reponse")
            dire(son, t0 + IN + THINK + 0.12, "cest_" + rounds[i]["code"])

    def draw(ctx, t):
        kind, t0, d, i = seg_at(segs, t)
        u = t - t0
        if kind == "fin":
            rk.fond_anime(ctx, t, GOLD)
            fin(ctx, t, u, n, ("WHAT'S", "YOUR SCORE?"), 99, follow=R["rapide"])
            if R["boucle"]:
                boucler(ctx, draw, u, d)
            return
        r = rounds[min(i, n - 1)]
        lvl = r.get("level", "EASY")
        col = LVL_COL.get(lvl, RED)
        if kind == "slam":
            prevc = LVL_COL.get(rounds[i - 1].get("level", "EASY"), RED)
            rk.fond_anime(ctx, t, rk.lerp(prevc, col, rk.ease_out(u / 0.3)))
            rk.carton_niveau(ctx, u, TIER.get(lvl, i + 1), lvl, col, d)
            return
        if kind == "cta":
            rk.fond_anime(ctx, t, LVL_COL.get(rounds[i - 1].get("level", "EASY"), RED))
            rk.logo(ctx)
            cta_milieu(ctx, u, col, i)
            return
        rk.fond_anime(ctx, t, col)
        t_rev = IN + THINK
        reveal = u >= t_rev
        # camera : pousse doucement, coup de zoom et secousse a la revelation
        zoom = 1.0 + 0.035 * (u / per)
        if reveal:
            zoom += 0.05 * max(0.0, 1 - (u - t_rev) / 0.35)
        dx, dy = rk.secousse(u, t_rev, 16)
        ctx.save()
        rk.camera(ctx, zoom, dx, dy, cy=FCY)
        hud(ctx, t, titre, i, n, lvl, col)
        # drapeau : arrive en rebondissant, bat a chaque seconde
        if i == 0 and u < IN:
            s_in, rot = 1.0, 0.0
        else:
            q = rk.prog(u, 0, IN + 0.1)
            s_in, rot = max(0.02, rk.ease_back(q, 2.2)), -0.16 * (1 - rk.ease_out(q))
        beat = 0.0
        if IN <= u < t_rev:
            beat = 0.025 * max(0.0, 1 - ((u - IN) % 1.0) / 0.2)
        ctx.save()
        ctx.translate(W / 2, FCY)
        ctx.rotate(rot)
        ctx.translate(-W / 2, -FCY)
        rk.carte(ctx, rk.flag_surface(r["code"], FW, FH), W / 2, FCY, FW, FH, scale=s_in + beat,
                 ring=(GREEN if reveal else WHITE), border=10)
        ctx.restore()
        if reveal:
            rk.coche(ctx, W / 2 + FW / 2 - 10, FCY - FH / 2 + 10, 64, True, rk.ease_back(rk.prog(u, t_rev, 0.3)))
        # temps
        if not reveal:
            left = THINK - max(0.0, u - IN)
            rk.barre_temps(ctx, min(1, left / THINK), str(max(1, math.ceil(left - 1e-6))), y=1200, t=max(0.0, u - IN))
        # choix
        for k, c in enumerate(r["options"]):
            x, y = opt_pos[k]
            ok = c == r["code"]
            if i == 0 and u < IN:
                a = 1.0
            else:
                a = rk.ease_out(rk.prog(u, 0.08 + 0.06 * k, 0.22))
            sx = (-1 if k % 2 == 0 else 1) * (1 - a) * 600
            sc, alpha, sh = 1.0, 1.0, 0.0
            if reveal:
                rv = rk.prog(u, t_rev, 0.25)
                if ok:
                    sc = 1 + 0.07 * rk.ease_back(rv)
                else:
                    alpha = 1 - 0.65 * rv
                    sh = 10 * math.sin((u - t_rev) * 60) * max(0.0, 1 - (u - t_rev) / 0.3)
            ctx.save()
            ctx.translate(x + sx + sh, y)
            ctx.scale(sc, sc)
            bg = GREEN if (reveal and ok) else (0.06, 0.07, 0.10)
            ctx.set_source_rgba(*bg, 0.92 * alpha)
            rk.rrect(ctx, -238, -56, 476, 112, 26)
            ctx.fill()
            ctx.set_source_rgba(*(WHITE if not (reveal and ok) else GREEN), 0.35 * alpha)
            ctx.set_line_width(3)
            rk.rrect(ctx, -238, -56, 476, 112, 26)
            ctx.stroke()
            ctx.set_source_rgba(*(col if not (reveal and ok) else WHITE), alpha)
            rk.rrect(ctx, -222, -38, 76, 76, 18)
            ctx.fill()
            rk.texte(ctx, "ABCD"[k], -184, 0, 40, INK if not (reveal and ok) else GREEN, TITLE, alpha=alpha)
            rk.texte(ctx, nom(c), 40, 0, 40, INK if (reveal and ok) else WHITE, BODY, alpha=alpha, maxw=300)
            ctx.restore()
        ctx.restore()
        rk.logo(ctx)
        if reveal:
            rk.confettis(ctx, t, t0 + t_rev, W / 2, FCY - 100, n=60, seed=i + 1, d=1.1)
            rk.flash(ctx, u, t_rev, 0.16, WHITE, 0.45)
        if not reveal and THINK - (u - IN) < 1.0 and u > IN:
            rk.flash(ctx, (u - IN) % 1.0, 0.0, 0.25, RED, 0.18)
        accroche(ctx, t, spec.get("hook_text"))

    return draw, total, son


# ------------------------------------------------------------------ FIND THE ODD FLAG
GRILLES = {4: (2, 2, 440), 6: (2, 3, 340), 9: (3, 3, 300)}


def odd_flag(spec):
    """spec = {"cta": true, "rounds": [{"code": "TD", "odd": "RO", "n": 6, "fake": 4, "level": "HARD"}, ...]}
    « odd » = un vrai drapeau d'un autre pays qui ressemble (on dit lequel a la revelation : « IT'S ROMANIA, NOT CHAD! »).
    Ancien mode sans « odd » : « mode » swap / mirror / shade (faux drapeau invente)."""
    rounds = spec["rounds"]
    R = rythme(spec, 5.0, 1.6, 0.45)
    THINK, REVEAL, IN = R["think"], R["reveal"], R["intro"]
    per = IN + THINK + REVEAL
    n = len(rounds)
    segs, total = plan(rounds, per, R["cta"], R["slams"], R["slam"], R["fin_d"])
    apres_carton = {i for k, _, _, i in segs if k == "slam"}  # en rapide, la voix du niveau suffit
    GCY = 940

    son = SONS.Mixeur(total, "redkop")
    son.musique()
    for kind, t0, d, i in segs:
        if kind == "slam":
            son.evenement(t0, "transition")
            son.evenement(t0 + 0.12, "niveau_suivant")
            dire(son, t0 + 0.1, V_NIVEAU.get(rounds[i].get("level", "EASY"), "fixe_16"))
        elif kind == "cta":
            son.evenement(t0 + 0.05, "cta")
            dire(son, t0 + 0.1, "fixe_17")
        elif kind == "fin":
            son.evenement(t0 + 0.05, "victoire")
            dire(son, t0 + (0.15 if R["rapide"] else 0.5), "fixe_19")
        else:
            lvl = rounds[i].get("level", "EASY")
            if "odd" in rounds[i] and not (R["rapide"] and i in apres_carton):
                dire(son, t0 + 0.1, "pasca_" + rounds[i]["code"])
            for k in range(rounds[i]["n"]):
                if k < 4:
                    son.evenement(t0 + 0.03 + 0.06 * k, "apparition", 0.6)
            if lvl in DURS:
                son.evenement(t0 + IN + THINK - 2.0, "suspense")
            for k in range(int(THINK)):
                son.evenement(t0 + IN + k, "tic_final" if k >= int(THINK) - 2 else "tic")
            son.evenement(t0 + IN + THINK, "faux_trouve")
            if "odd" in rounds[i]:
                dire(son, t0 + IN + THINK + 0.3, "cest_" + rounds[i]["odd"])

    def layout(r):
        cols, rows, cw = GRILLES[r["n"]]
        ch = cw * 3 / 4
        gx, gy = 40, 46
        tw, th = cols * cw + (cols - 1) * gx, rows * ch + (rows - 1) * gy
        x0, y0 = W / 2 - tw / 2 + cw / 2, GCY - th / 2 + ch / 2
        pos = [(x0 + (k % cols) * (cw + gx), y0 + (k // cols) * (ch + gy)) for k in range(r["n"])]
        return pos, cw, ch

    def draw(ctx, t):
        kind, t0, d, i = seg_at(segs, t)
        u = t - t0
        if kind == "fin":
            rk.fond_anime(ctx, t, GOLD)
            fin(ctx, t, u, n, ("HOW MANY", "DID YOU SPOT?") if R["rapide"] else ("HOW MANY FAKES", "DID YOU SPOT?"), 77,
                follow=R["rapide"])
            if R["boucle"]:
                boucler(ctx, draw, u, d)
            return
        r = rounds[min(i, n - 1)]
        lvl = r.get("level", "EASY")
        col = LVL_COL.get(lvl, RED)
        if kind == "slam":
            prevc = LVL_COL.get(rounds[i - 1].get("level", "EASY"), RED)
            rk.fond_anime(ctx, t, rk.lerp(prevc, col, rk.ease_out(u / 0.3)))
            rk.carton_niveau(ctx, u, TIER.get(lvl, i + 1), lvl, col, d)
            return
        if kind == "cta":
            rk.fond_anime(ctx, t, LVL_COL.get(rounds[i - 1].get("level", "EASY"), RED))
            rk.logo(ctx)
            cta_milieu(ctx, u, col, i)
            return
        rk.fond_anime(ctx, t, col)
        pos, cw, ch = layout(r)
        t_rev = IN + THINK
        reveal = u >= t_rev
        fx, fy = pos[r["fake"]]
        # camera : pousse doucement ; a la revelation, zoom vers le faux drapeau + secousse
        zoom, cx, cy = 1.0 + 0.03 * (u / per), W / 2, GCY
        if reveal:
            k = rk.ease_out(rk.prog(u, t_rev, 0.35))
            zoom += 0.14 * k
            cx, cy = W / 2 + (fx - W / 2) * k, GCY + (fy - GCY) * k
        dx, dy = rk.secousse(u, t_rev, 18)
        sosie = "odd" in r
        hud(ctx, t, f"WHICH ONE ISN'T {nom(r['code']).upper()}?" if sosie else "FIND THE ODD FLAG", i, n, lvl, col)
        ctx.save()
        rk.camera(ctx, zoom, dx, dy, cx=cx, cy=cy)
        real = rk.flag_surface(r["code"], int(cw), int(ch))
        if sosie:  # un vrai drapeau d'un autre pays qui ressemble (on peut dire lequel a la revelation)
            fake = rk.flag_surface(r["odd"], int(cw), int(ch))
        else:
            force = {"HARD": 0.32, "EXPERT": 0.22, "IMPOSSIBLE": 0.16}.get(lvl, 0.45)
            fake = rk.flag_surface(r["code"], int(cw), int(ch), r["mode"], force)
        for k, (x, y) in enumerate(pos):
            if i == 0 and u < IN:
                s, rot = 1.0, 0.0
            else:
                q = rk.prog(u, 0.04 * k, IN)
                s, rot = max(0.02, rk.ease_back(q, 2.0)), 0.25 * (1 - rk.ease_out(q)) * (1 if k % 2 else -1)
            isf = k == r["fake"]
            alpha = 1.0 if (not reveal or isf) else 1 - 0.7 * rk.prog(u, t_rev, 0.3)
            ctx.save()
            ctx.translate(x, y)
            ctx.rotate(rot)
            ctx.translate(-x, -y)
            rk.carte(ctx, fake if isf else real, x, y, cw, ch, scale=s, alpha=alpha, border=6, r=16,
                     ring=(RED if (reveal and isf) else None))
            ctx.restore()
        if reveal:
            p = rk.prog(u, t_rev, 0.4)
            rk.cercle_revele(ctx, fx, fy, cw * 0.66, p)
            if p >= 1:
                sc = max(0.02, rk.ease_back(rk.prog(u, t_rev + 0.4, 0.25)))
                ctx.save()
                ctx.translate(fx, fy - ch / 2 - 40)
                ctx.rotate(-0.08)
                ctx.scale(sc, sc)
                rk.pastille(ctx, (nom(r["odd"]).upper() + "!") if sosie else "FAKE!", 0, 0, 42, RED, WHITE)
                ctx.restore()
        ctx.restore()
        rk.logo(ctx)
        if not reveal:
            left = THINK - max(0.0, u - IN)
            rk.barre_temps(ctx, min(1, left / THINK), str(max(1, math.ceil(left - 1e-6))), y=1450, t=max(0.0, u - IN))
        else:
            if sosie:
                hint = f"IT'S {nom(r['odd']).upper()}, NOT {nom(r['code']).upper()}!"
            else:
                hint = {"swap": "COLORS SWAPPED", "mirror": "FLIPPED", "shade": "WRONG SHADE"}[r["mode"]]
            rk.pastille(ctx, hint, W / 2, 1450, 40 if len(hint) < 30 else 32, WHITE, INK)
            rk.flash(ctx, u, t_rev, 0.16, WHITE, 0.4)
        if not reveal and THINK - (u - IN) < 1.0 and u > IN:
            rk.flash(ctx, (u - IN) % 1.0, 0.0, 0.25, RED, 0.18)
        accroche(ctx, t, spec.get("hook_text"))

    return draw, total, son


FORMATS = {"guess_flag": guess_flag, "odd_flag": odd_flag}
