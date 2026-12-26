#!/usr/bin/env python3
"""Formats foot Red Kop Daily (decision de Zak, 26 dec. 2026). Tout en code : pas de photo de joueur,
pas de visage, pas d'ecusson. Noms de clubs et de joueurs en texte, couleurs du club, drapeau du pays.

  career_path  GUESS THE PLAYER BY CAREER : les clubs du joueur apparaissent un par un, 4 choix, revelation.

python3 foot.py stills | video
"""
import math
import os
import sys

import rk
import formats as F
from rk import BODY, GOLD, GREEN, INK, LVL_COL, RED, TITLE, WHITE, W

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

# Couleurs principales des clubs (faits publics), drapeau du pays du club. Jamais d'ecusson.
CLUBS = {
    "Sporting CP": ("PT", "#0A8A4A", "#FFFFFF"),
    "Man United": ("GB-ENG", "#DA020E", "#111111"),
    "Real Madrid": ("ES", "#FFFFFF", "#D4AF37"),
    "Juventus": ("IT", "#111111", "#FFFFFF"),
    "Al Nassr": ("SA", "#FFD200", "#0033A0"),
    "Cannes": ("FR", "#E30613", "#FFFFFF"),
    "Bordeaux": ("FR", "#0B1F4B", "#FFFFFF"),
    "Real Madrid B": ("ES", "#FFFFFF", "#6B2C91"),
    "Dortmund": ("DE", "#FDE100", "#111111"),
    "Inter": ("IT", "#0068A8", "#111111"),
    "PSG": ("FR", "#004170", "#DA291C"),
    "Sao Paulo": ("BR", "#FFFFFF", "#E30613"),
    "AC Milan": ("IT", "#FB090B", "#111111"),
    "Orlando City": ("US", "#633492", "#FFFFFF"),
    "Iwuanyanwu": ("NG", "#1F7A3A", "#FFFFFF"),
    "Ajax": ("NL", "#FFFFFF", "#D2122E"),
    "Arsenal": ("GB-ENG", "#EF0107", "#FFFFFF"),
    "West Brom": ("GB-ENG", "#122F67", "#FFFFFF"),
    "Portsmouth": ("GB-ENG", "#001489", "#FFFFFF"),
}


def ligne_club(ctx, nom, x, y, w, h, a, col_lvl):
    pays, c1, c2 = CLUBS[nom]
    c1, c2 = rk.hx(c1), rk.hx(c2)
    ctx.save()
    ctx.translate(x, y)
    ctx.set_source_rgba(0.06, 0.07, 0.10, 0.92 * a)
    rk.rrect(ctx, -w / 2, -h / 2, w, h, 24)
    ctx.fill()
    # bande aux couleurs du club (2 couleurs, pas d'ecusson)
    ctx.save()
    rk.rrect(ctx, -w / 2, -h / 2, w, h, 24)
    ctx.clip()
    ctx.set_source_rgba(*c1, a)
    ctx.rectangle(-w / 2, -h / 2, 30, h)
    ctx.fill()
    ctx.set_source_rgba(*c2, a)
    ctx.rectangle(-w / 2 + 30, -h / 2, 14, h)
    ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(*col_lvl, 0.55 * a)
    ctx.set_line_width(3)
    rk.rrect(ctx, -w / 2, -h / 2, w, h, 24)
    ctx.stroke()
    fw, fh = 96, 72
    rk.carte(ctx, rk.flag_surface(pays, fw, fh), -w / 2 + 70 + fw / 2, 0, fw, fh, alpha=a, border=4, r=10)
    rk.texte(ctx, nom.upper(), -w / 2 + 200, 2, 50, WHITE, TITLE, anchor="l", alpha=a, maxw=w - 230)
    ctx.restore()


def career_path(spec):
    """spec = {"rounds": [{"clubs": [...], "options": [4 noms], "answer": nom, "nat": "PT", "level": "EASY"}]}"""
    rounds = spec["rounds"]
    R = F.rythme(spec, 6.0, 1.7, 0.35)
    THINK, REVEAL, IN = R["think"], R["reveal"], R["intro"]
    per = IN + THINK + REVEAL
    n = len(rounds)
    F.CTA = spec.get("cta_d", 2.6)
    fin_d = spec.get("fin_d", 2.8) if spec.get("comment_end") else R["fin_d"]
    segs, total = F.plan(rounds, per, spec.get("cta", R["cta"]), R["slams"], R["slam"], fin_d)
    CE = spec.get("comment_end", False)  # dernier joueur sans reponse : les fans repondent en commentaire
    titre = spec.get("title", "GUESS THE PLAYER")
    opt_pos = [(290, 1490), (790, 1490), (290, 1620), (790, 1620)]
    LW, LH, Y0 = 880, 112, 600

    def t_club(r, k):  # moment ou le club k apparait (les clubs arrivent pendant les ~60 premiers % du temps)
        m = len(r["clubs"])
        return IN + (THINK * 0.6) * k / max(1, m - 1) if m > 1 else IN

    son = F.SONS.Mixeur(total, "redkop")
    son.musique()
    F.dire(son, 0.05, spec.get("hook", "fixe_02"))
    for kind, t0, d, i in segs:
        if kind == "slam":
            son.evenement(t0, "transition")
            son.evenement(t0 + 0.12, "niveau_suivant")
            F.dire(son, t0 + 0.1, F.V_NIVEAU.get(rounds[i].get("level", "EASY"), "fixe_16"))
        elif kind == "cta":
            son.evenement(t0 + 0.05, "cta")
        elif kind == "fin":
            son.evenement(t0 + 0.05, "victoire")
            if not CE:
                F.dire(son, t0 + 0.15, "fixe_18")
        elif kind == "round":
            r = rounds[i]
            if i == n - 1:
                F.dire(son, t0 + 0.05, "fixe_15")
            for k in range(len(r["clubs"])):
                son.evenement(t0 + t_club(r, k), "apparition", 0.8)
            if r.get("level") in F.DURS:
                son.evenement(t0 + IN + THINK - 2.0, "suspense")
            for k in range(int(THINK) - 2, int(THINK)):
                son.evenement(t0 + IN + k, "tic_final" if k == int(THINK) - 1 else "tic")
            if not (CE and i == n - 1):
                son.evenement(t0 + IN + THINK, "bonne_reponse")
            else:
                son.evenement(t0 + IN + THINK, "transition")

    def draw(ctx, t):
        kind, t0, d, i = F.seg_at(segs, t)
        u = t - t0
        if kind == "fin" and CE:
            rk.fond_anime(ctx, t, LVL_COL["IMPOSSIBLE"])
            p = max(0.02, rk.ease_back(rk.prog(u, 0, 0.4)))
            ctx.save()
            ctx.translate(W / 2, 700)
            ctx.scale(p, p)
            rk.texte(ctx, "WHO IS IT?", 0, -160, 120, WHITE, TITLE, stroke=12)
            b = 1 + 0.05 * math.sin(u * 8)
            ctx.scale(b, b)
            rk.texte(ctx, "TELL US IN", 0, 40, 96, GOLD, TITLE, stroke=11)
            rk.texte(ctx, "THE COMMENTS!", 0, 150, 96, GOLD, TITLE, stroke=11)
            ctx.restore()
            s_ = max(0.02, rk.ease_back(rk.prog(u, 0.3, 0.3)))
            rk.bouton_follow(ctx, W / 2, 1250, s_ * 0.85)
            F.boucler(ctx, draw, u, d)
            return
        if kind == "cta":
            prevc = LVL_COL.get(rounds[i - 1].get("level", "EASY"), RED)
            rk.fond_anime(ctx, t, prevc)
            rk.logo(ctx)
            p = max(0.02, rk.ease_back(rk.prog(u, 0, 0.35)))
            ctx.save()
            ctx.translate(W / 2, 720)
            ctx.scale(p, p)
            rk.texte(ctx, f"{i}/{i} SO FAR?", 0, -170, 104, WHITE, TITLE, stroke=12)
            rk.texte(ctx, "COMMENT", 0, 0, 84, GOLD, TITLE, stroke=10)
            rk.texte(ctx, "YOUR BEST TEAM!", 0, 100, 84, GOLD, TITLE, stroke=10)
            ctx.restore()
            s_ = max(0.02, rk.ease_back(rk.prog(u, 0.35, 0.3)))
            rk.bouton_follow(ctx, W / 2, 1150, s_ * (1 + 0.05 * math.sin(u * 14)))
            return
        if kind == "fin":
            rk.fond_anime(ctx, t, GOLD)
            F.fin(ctx, t, u, n, ("WHAT'S", "YOUR SCORE?"), 77, follow=R["rapide"])
            if R["boucle"]:
                F.boucler(ctx, draw, u, d)
            return
        r = rounds[min(i, n - 1)]
        lvl = r.get("level", "EASY")
        col = LVL_COL.get(lvl, RED)
        if kind == "slam":
            prevc = LVL_COL.get(rounds[i - 1].get("level", "EASY"), RED)
            rk.fond_anime(ctx, t, rk.lerp(prevc, col, rk.ease_out(u / 0.3)))
            rk.carton_niveau(ctx, u, F.TIER.get(lvl, i + 1), lvl, col, d)
            return
        rk.fond_anime(ctx, t, col)
        t_rev = IN + THINK
        mystere = CE and i == n - 1
        reveal = u >= t_rev and not mystere
        dx, dy = rk.secousse(u, t_rev, 14)
        ctx.save()
        rk.camera(ctx, 1.0 + 0.03 * (u / per), dx, dy, cy=900)
        F.hud(ctx, t, titre, i, n, lvl, col)
        m = len(r["clubs"])
        gap = min(LH + 16, (1260 - Y0) / max(1, m))
        for k, club in enumerate(r["clubs"]):
            tk = t_club(r, k)
            if i == 0 and k == 0:
                a = 1.0  # image 0 : le premier club est deja la
            else:
                a = rk.ease_out(rk.prog(u, tk, 0.25))
            if a <= 0:
                continue
            sx = (1 - a) * 700
            ligne_club(ctx, club, W / 2 + sx, Y0 + k * gap, LW, min(LH, gap - 12), a, col)
            if k < m - 1 and rk.prog(u, t_club(r, k + 1), 0.2) > 0:
                pass
        if mystere and u >= t_rev:
            pm = max(0.02, rk.ease_back(rk.prog(u, t_rev, 0.35)))
            ctx.save()
            ctx.translate(W / 2, 1360)
            ctx.scale(pm, pm)
            ctx.set_source_rgba(*col, 0.95)
            rk.rrect(ctx, -440, -58, 880, 116, 30)
            ctx.fill()
            rk.texte(ctx, "???", 0, 2, 70, WHITE, TITLE, stroke=8)
            ctx.restore()
        elif not reveal:
            left = THINK - max(0.0, u - IN)
            rk.barre_temps(ctx, min(1, left / THINK), str(max(1, math.ceil(left - 1e-6))), y=1360, t=max(0.0, u - IN))
        else:
            rv = rk.ease_back(rk.prog(u, t_rev, 0.35))
            ctx.save()
            ctx.translate(W / 2, 1360)
            ctx.scale(max(0.02, rv), max(0.02, rv))
            ctx.set_source_rgba(*GREEN, 0.95)
            rk.rrect(ctx, -440, -58, 880, 116, 30)
            ctx.fill()
            rk.carte(ctx, rk.flag_surface(r["nat"], 104, 78), -360, 0, 104, 78, border=4, r=10)
            rk.texte(ctx, r["answer"].upper(), 50, 2, 58, INK, TITLE, maxw=680)
            ctx.restore()
        for k, c in enumerate(r["options"]):
            x, y = opt_pos[k]
            ok = c == r["answer"]
            a = 1.0 if (i == 0 and u < IN) else rk.ease_out(rk.prog(u, 0.08 + 0.06 * k, 0.22))
            sx = (-1 if k % 2 == 0 else 1) * (1 - a) * 600
            alpha, sc = 1.0, 1.0
            if reveal:
                rvp = rk.prog(u, t_rev, 0.25)
                if ok:
                    sc = 1 + 0.07 * rk.ease_back(rvp)
                else:
                    alpha = 1 - 0.65 * rvp
            ctx.save()
            ctx.translate(x + sx, y)
            ctx.scale(sc, sc)
            ctx.set_source_rgba(*(GREEN if (reveal and ok) else (0.06, 0.07, 0.10)), 0.92 * alpha)
            rk.rrect(ctx, -238, -54, 476, 108, 26)
            ctx.fill()
            ctx.set_source_rgba(*(WHITE if not (reveal and ok) else INK), alpha)
            rk.rrect(ctx, -222, -36, 72, 72, 18)
            ctx.fill()
            rk.texte(ctx, "ABCD"[k], -186, 0, 38, INK if not (reveal and ok) else GREEN, TITLE, alpha=alpha)
            rk.texte(ctx, c, 40, 0, 36, INK if (reveal and ok) else WHITE, BODY, alpha=alpha, maxw=300)
            ctx.restore()
        ctx.restore()
        rk.logo(ctx)
        if reveal:
            rk.confettis(ctx, t, t0 + t_rev, W / 2, 1300, n=60, seed=i + 3, d=1.1)
            rk.flash(ctx, u, t_rev, 0.16, WHITE, 0.45)
        if not reveal and IN < u < t_rev and THINK - (u - IN) < 1.0:
            rk.flash(ctx, (u - IN) % 1.0, 0.0, 0.25, RED, 0.18)
        F.accroche(ctx, t, spec.get("hook_text"))

    return draw, total, son


# Carrieres verifiees dans 2 sources (26 dec. 2026) : Wikipedia + Goal/SI, MLS/Soccerway, Guardian NG, PSG.fr
CP1 = {"rapide": True, "think": 6.0, "reveal": 1.7, "intro": 0.35, "title": "GUESS THE PLAYER",
       "cta": True, "comment_end": True,
       "hook_text": "NOBODY GETS #5!", "rounds": [
    {"clubs": ["Sporting CP", "Man United", "Real Madrid", "Juventus", "Man United", "Al Nassr"],
     "options": ["Messi", "Cristiano Ronaldo", "Neymar", "Benzema"], "answer": "Cristiano Ronaldo", "nat": "PT", "level": "EASY"},
    {"clubs": ["Cannes", "Bordeaux", "Juventus", "Real Madrid"],
     "options": ["Henry", "Platini", "Zidane", "Pirlo"], "answer": "Zidane", "nat": "FR", "level": "EASY"},
    {"clubs": ["Real Madrid B", "Real Madrid", "Dortmund", "Inter", "PSG"],
     "options": ["Mazraoui", "Hakimi", "Ziyech", "Mendy"], "answer": "Hakimi", "nat": "MA", "level": "MEDIUM"},
    {"clubs": ["Sao Paulo", "AC Milan", "Real Madrid", "AC Milan", "Orlando City"],
     "options": ["Ronaldinho", "Kaka", "Robinho", "Pato"], "answer": "Kaka", "nat": "BR", "level": "HARD"},
    {"clubs": ["Iwuanyanwu", "Ajax", "Inter", "Arsenal", "West Brom", "Portsmouth"],
     "options": ["Okocha", "Yakubu", "Kanu", "Martins"], "answer": "Kanu", "nat": "NG", "level": "IMPOSSIBLE"},
]}

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    d, T, s = career_path(CP1)
    print("career_path duree", round(T, 2))
    out = os.path.join(OUT, "foot_career_01.mp4")
    if mode == "stills":
        print(rk.rendu(d, T, s, out, stills=[0.0, 3.0, 6.9, 16.0, T - 6.0, T - 1.0]))
    else:
        print(rk.rendu(d, T, s, out))
