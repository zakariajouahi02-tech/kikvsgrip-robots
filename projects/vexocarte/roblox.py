#!/usr/bin/env python3
"""VEXO Flag Quiz : BANNED OR ALLOWED? ROBLOX (prototype). Quiz 5 s, 3 verdicts, score. Meme carte et meme VEXO que carte.py.
  python3 roblox.py stills 0 6.8 ...   |   son   |   video     Faits : research/roblox.json (verifies le 26 dec. 2026)"""
import math, os, subprocess, sys
import cairocffi as cairo
import cv2
import numpy as np
import carte as C
from carte import *

FIN = 51.6; VDIR = os.path.join(ICI, "voix", "roblox"); NOM = "vexo_roblox_banned_prototype.mp4"
VERT, AMBRE, CORAIL = map(hx, ("#2EDB7B", "#FFC928", "#FF4467"))
ST = {"ALLOWED": VERT, "RESTRICTED": AMBRE, "BANNED": CORAIL}; ORD = list(ST)
MANCHES = [  # tr = verdict (None = jamais)
    dict(iso="USA", code="us", nom="THE USA", st="ALLOWED", why="NO NATIONAL BAN", niv=("EASY", TURQ), t0=-1.0, tc=0.5, tr=6.3, tf=9.3),
    dict(iso="EGY", code="eg", nom="EGYPT", st="BANNED", why="BLOCKED SINCE FEBRUARY 2026", why2="OFFICIAL REASON: CHILD SAFETY", niv=("MEDIUM", TURQ), pari=(16.3, "ALLOWED!"), t0=13.4, tc=14.4, tr=19.9, tf=26.8),
    dict(iso="VNM", code="vn", nom="VIETNAM", st="RESTRICTED", why="GLOBAL VERSION BLOCKED", why2="LOCAL VERSION AVAILABLE", niv=("TRAP", JAUNE), t0=28.4, tc=29.3, tr=34.8, tf=42.2),
    dict(iso="IDN", code="id", nom="INDONESIA", st=None, niv=("LAST ONE", JAUNE), t0=43.4, tc=44.2, tr=None, tf=99),
]
VOIX = [(0.1, 1), (3.35, 2), (6.35, 3), (10.3, 4), (13.9, 5), (19.95, 6), (23.9, 7), (28.9, 8), (34.85, 9), (40.15, 10), (43.4, 11), (47.6, 12)]
c = M.c["IDN"]; b = c["bb"]; c["box"] = b; c["cen"] = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
c["ann"] = [(p, q) for p, q in c["ann"] if (M.xy[p:q].max(0) - M.xy[p:q].min(0)).max() > 0.028]  # sans les ilots (taches)
C.BLOCS = [q for q in C.BLOCS if q[0] == "blanc"]
FACE = {"VNM": (-78, -118, 62), "IDN": (-72, -78, 66)}; TAMP = {"VNM": (330, 20), "USA": (0, 118), "EGY": (0, 118)}
VUES = {"USA": cadre("USA"), "EGY": cadre("EGY", 760, 400), "VNM": cadre("VNM", 760, 470), "IDN": cadre("IDN", 1050, 420)}
Z1, Z2, Z3, Z4, Z5, Z6 = 9.3, 10.4, 11.1, 12.2, 12.9, 13.9


def derive(v, k): return Vue(v.x, v.y, v.z * k, v.tilt)


def camera(t):
    lon = lerp(-85, 25, io_(seg(t, Z2 - 0.3, Z4 + 0.3))); U, E, V, I = (VUES[k] for k in ("USA", "EGY", "VNM", "IDN"))
    if t < Z1: v = derive(U, 1 + 0.010 * t)
    elif t < Z2: v = zoomer(derive(U, 1 + 0.010 * Z1), C.MONDE_V, io_(seg(t, Z1, Z2)))
    elif t < Z5: v = C.MONDE_V
    elif t < Z6: v = zoomer(C.MONDE_V, E, io_(seg(t, Z5, Z6)))
    elif t < 26.8: v = derive(E, 1 + 0.006 * (t - Z6))
    elif t < 28.9: v = zoomer(derive(E, 1 + 0.006 * (26.8 - Z6)), V, io_(seg(t, 26.8, 28.9)))
    elif t < 42.2: v = derive(V, 1 + 0.005 * (t - 28.9))
    elif t < 43.8: v = zoomer(derive(V, 1 + 0.005 * 13.3), I, io_(seg(t, 42.2, 43.8)))
    else: v = derive(I, 1 + 0.005 * (t - 43.8))
    return v, (io_(seg(t, Z2, Z3)) if t < (Z3 + Z4) / 2 else 1 - io_(seg(t, Z4, Z5))), lon


def icone(ctx, st, s, col=BLANC):
    """coche, triangle avec !, X : dessinees en blanc, contour nuit."""
    ctx.save(); ctx.scale(s, s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    def trace():
        if st == "ALLOWED": ctx.move_to(-.55, .02); ctx.line_to(-.16, .42); ctx.line_to(.58, -.42)
        elif st == "BANNED": ctx.move_to(-.45, -.45); ctx.line_to(.45, .45); ctx.move_to(.45, -.45); ctx.line_to(-.45, .45)
        else: ctx.move_to(0, -.5); ctx.line_to(0, .12); ctx.move_to(0, .52); ctx.line_to(0, .521)
    for w, k in ((.52, NUIT), (.30, col)):
        trace(); ctx.set_source_rgb(*k); ctx.set_line_width(w); ctx.stroke()
    ctx.restore()


def bloc(ctx, st, x, y, s, rot=0, sq=1.0, al=1.0):
    """cube jouet du verdict."""
    col = ST[st]; som = tuple(v * 0.62 for v in col); ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * (2 - sq), s * sq)
    rr(ctx, -92, -92, 184, 208, 36); ctx.set_source_rgb(*NUIT); ctx.set_line_width(20); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve(); ctx.set_source_rgb(*som); ctx.fill()
    rr(ctx, -92, -92, 184, 184, 36); ctx.set_source_rgb(*col); ctx.fill()
    rr(ctx, -74, -80, 148, 26, 13); ctx.set_source_rgba(1, 1, 1, 0.45); ctx.fill()
    icone(ctx, st, 80); ctx.restore()


def drapeau(code):
    a = np.ascontiguousarray(drap(code)); return cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, a.shape[1], a.shape[0], a.shape[1] * 4)


def cubes(ctx, t, m):
    tr = m["tr"]
    for k, st in enumerate(ORD):
        u = 1.0 if m["t0"] < 0 else clamp((t - m["t0"] - 0.35 - 0.12 * k) / 0.45)
        if u <= 0: continue
        x, sc = RANG[k], back(u); y = YB - 96 - (1 - out3(u)) * 200; att = t - tr if tr else -1; bon = st == m["st"]; rot = 0.04 * math.sin(t * 2.2 + k); g = 1.0
        if att > 0 and not bon:
            w = max(0, att - 0.08 * k); y += 1500 * w * w; rot = 4 * w * (1 if k else -1)
        if att > 0 and bon:
            g = 1 + 0.18 * back(clamp(att / 0.3))
            x = lerp(x, 1080, io_(clamp((att - 0.25) / 0.45))); y -= 18 * abs(math.sin(att * 4.5)) * math.exp(-0.5 * att)
        f = clamp((t - (40.05 if m["iso"] == "VNM" else m["tf"])) / 0.3); y += 700 * f * f
        ys = YB + (1500 * max(0, att) ** 2 if att > 0 and not bon else 0) + 700 * f * f
        if ys < H + 100: socle(ctx, x if bon else RANG[k], ys, sc)
        if y < H + 200: bloc(ctx, st, x, y - (9 * abs(math.sin(t * 3.1 + k * 0.9)) if att <= 0 else 0), sc * g * 0.92, rot)
        if att <= 0: puce(ctx, "ABC"[k] + "  " + st, RANG[k], YB + 98, 38, BLANC, sc=sc, pad=26)


def visage2(ctx, x, y, s, u, t, hu):
    """visage du pays : content, triste ou neutre."""
    if hu == "content": return visage(ctx, x, y, s, u, t + 1.0)
    k = max(0.01, back(u) * s); cl = 0.12 if (t + 1.0) % 2.3 < 0.1 else 1; ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):
        for rx, ry, col in ((0.36, 0.45, NUIT), (0.30, 0.39, BLANC)):
            ctx.save(); ctx.translate(sx * 0.42, 0); ctx.scale(rx, ry * cl); ctx.arc(0, 0, 1, 0, 7); ctx.restore(); ctx.set_source_rgb(*col); ctx.fill()
        if cl == 1:
            ctx.save(); ctx.translate(sx * 0.37 + (0.09 * math.sin(t * 1.7) if hu == "neutre" else 0), 0.08 if hu == "triste" else 0.02); ctx.scale(0.15, 0.19); ctx.arc(0, 0, 1, 0, 7); ctx.restore(); ctx.set_source_rgb(0.03, 0.03, 0.07); ctx.fill()
        if hu == "triste":
            ctx.move_to(sx * 0.18, -0.62); ctx.line_to(sx * 0.68, -0.44); ctx.set_source_rgb(*NUIT); ctx.set_line_width(0.13); ctx.stroke()
    ctx.set_source_rgb(*NUIT); ctx.set_line_width(0.13)
    if hu == "triste": ctx.arc(0, 0.86, 0.24, 1.18 * math.pi, 1.82 * math.pi)
    else: ctx.move_to(-0.17, 0.64); ctx.line_to(0.17, 0.60)
    ctx.stroke(); ctx.restore()


def tampon(ctx, st, x, y, u, t):
    """tampon incline BANNED / ALLOWED / RESTRICTED qui claque sur le pays."""
    if u <= 0: return
    k = lerp(2.6, 1.0, out3(clamp(u / 0.22))); al = clamp(u / 0.1); px = 84; ctx.save(); ctx.translate(x, y); ctx.rotate(-0.10); ctx.scale(k, k)
    w = mesure(ctx, st, px) + 190; h = 138
    rr(ctx, -w / 2, -h / 2 + 12, w, h, 40); ctx.set_source_rgba(*NUIT, al); ctx.set_line_width(24); ctx.stroke_preserve(); ctx.fill()
    rr(ctx, -w / 2, -h / 2, w, h, 40); ctx.set_source_rgba(*NUIT, al); ctx.stroke_preserve(); ctx.set_source_rgba(*ST[st], al); ctx.fill()
    rr(ctx, -w / 2 + 14, -h / 2 + 14, w - 28, h - 28, 28); ctx.set_source_rgba(1, 1, 1, 0.75 * al); ctx.set_line_width(6); ctx.stroke()
    ctx.save(); ctx.translate(-w / 2 + 82, 0); icone(ctx, st, 46); ctx.restore(); ctx.restore()
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.10); txt(ctx, st, 52 * k, 0, px, al, k, 13); ctx.restore()


def vexo(ctx, t):
    x, y = C.HOLD; rot, larg, p = -0.03 + 0.03 * math.sin(t * 1.9), 640, "pilote"
    for a, b, q in ((3.3, 6.3, "cherche"), (6.3, 9.3, "joie"), (9.3, 12.9, "clin"), (14.4, 16.2, "cherche"), (16.2, 19.9, "clin"), (19.9, 23.9, "wow"), (23.9, 26.8, "pilote"), (29.0, 34.8, "cherche"), (34.8, 37.5, "wow"), (37.5, 42.2, "joie"), (43.8, 47.4, "cherche"), (47.4, 99, "joie")):
        if a <= t < b: p = q
    vol = 0
    for a, b in ((Z1, Z6), (26.8, 28.9), (42.2, 43.8)):
        u = seg(t, a, b)
        if 0 < u < 1:
            vol = math.sin(math.pi * u)
            if a == Z1: x += 60 * vol; y -= 90 * vol; larg = lerp(640, 430, vol)
            else: x += 640 * vol; y -= 110 * vol; rot += 0.16 * math.sin(2 * math.pi * u)
    y += 11 * math.sin(t * 2.4)
    if vol > 0.15:
        for k in range(5):
            f = (t * 2.2 + k / 5) % 1; ctx.arc(x - larg * 0.36 - f * 210 * vol, y + larg * 0.02 + 14 * math.sin(k * 2 + t), (26 - 15 * f) * vol, 0, 7); ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - f)); ctx.fill()
    pose(ctx, f"vexo_{p}_{int(t * FPS) % 3}", x, y, larg, rot, 1)


def compteurs(ctx, t):
    """tableau en bas a gauche : combien de pays par statut."""
    for k, st in enumerate(ORD):
        ts = [m["tr"] for m in MANCHES if m["st"] == st and t >= m["tr"]]; x, y = 92 + 158 * k, 985
        s = 1 + (0.35 * max(0, 1 - (t - ts[-1]) / 0.4) if ts else 0); bloc(ctx, st, x, y, 0.30 * s); txt(ctx, str(len(ts)), x + 66, y, 56, sc=s, tr=9)


def image(t):
    v, pli, lon = camera(t); m = None
    for q in MANCHES:
        if q["t0"] <= t < q["tf"] + 0.4: m = q
    sel, cible = None, (C.CX, C.CY)
    if m:
        u = 1.0 if m["t0"] < 0 else back(clamp((t - m["t0"]) / 0.5), 2.2); h = 62 * u + 6 * math.sin(t * 2.6); tr = m["tr"]; ech = 1.0; sec = 0
        if tr and m["tc"] + 5 < t < tr: sec = 7 * math.sin(t * 55)
        if tr and 0.12 < t - tr < 0.42: ech = 1 - 0.06 * math.sin(math.pi * (t - tr - 0.12) / 0.3)
        ech *= 1 - io_(clamp((t - m["tf"]) / 0.35)); cible = v.proj(np.array(M.c[m["iso"]]["cen"])[None], h)[0]
        if h > 1 and ech > 0.02: sel = (m["iso"], max(h, 1), ech, 1.0, m["code"], sec)
    img = np.ascontiguousarray(dessine_carte(t, v, pli, lon, sel))
    surf = cairo.ImageSurface.create_for_data(memoryview(img).cast("B"), cairo.FORMAT_ARGB32, W, H, W * 4); ctx = cairo.Context(surf)
    decor(ctx, t, v, pli)
    if m:
        tr, tc = m["tr"], m["tc"]; fini = 1 - clamp((t - m["tf"]) / 0.25); vu = 1.0 if m["t0"] < 0 else clamp((t - m["t0"] - 0.5) / 0.3)
        hu = {"ALLOWED": "content", "BANNED": "triste", "RESTRICTED": "neutre"}[m["st"]] if tr and t > tr else "neutre"
        dy = 92 * io_(clamp((t - tr) / 0.3)) if tr else 0
        if vu > 0 and fini > 0: fx, fy, fs = FACE.get(m["iso"], (0, -dy, 104)); visage2(ctx, cible[0] + fx, cible[1] + fy, fs * fini, vu, t, hu)
        if m["iso"] == "VNM" and vu > 0 and fini > 0:  # le pays est trop mince pour montrer l'etoile : petit drapeau a cote
            f = drapeau("vn"); ctx.save(); ctx.translate(cible[0] - 265, cible[1] + 70); ctx.rotate(-0.05); k = back(vu) * fini; ctx.scale(k, k)
            rr(ctx, -112, -76, 224, 164, 20); ctx.set_source_rgb(*NUIT); ctx.fill(); rr(ctx, -104, -72, 208, 144, 14); ctx.set_source_rgb(*BLANC); ctx.fill()
            rr(ctx, -96, -64, 192, 128, 8); ctx.clip(); ctx.scale(0.16, 0.16); ctx.set_source_surface(f, -600, -450); ctx.paint(); ctx.restore()
        cubes(ctx, t, m)
        if tr and fini > 0: tampon(ctx, m["st"], cible[0] + TAMP[m["iso"]][0], cible[1] + TAMP[m["iso"]][1], t - tr if fini == 1 else 0, t)
        if tr and m["st"] == "ALLOWED": confettis(ctx, cible[0], cible[1] - 40, t - tr)
    vexo(ctx, t); compteurs(ctx, t)
    if m:
        n = MANCHES.index(m) + 1; lab, col = m["niv"]; a = puce(ctx, f"{n} / {len(MANCHES)}", 118, 92, 38, VIOLET, BLANC, pad=24); w2 = mesure(ctx, lab, 38) + 48; puce(ctx, lab, 118 + a / 2 + 18 + w2 / 2, 92, 38, col, pad=24)
        e = 1 if m["t0"] < 0 else back(clamp((t - m["t0"]) / 0.35))
        if tr and t > tr:
            if t < m["tf"]:
                txt(ctx, [(m["nom"].replace("THE ", "") + ": ", BLANC), (m["st"], ST[m["st"]])], 1090, 88, 78, sc=back(clamp((t - tr) / 0.3)))
                s1 = m["why2"] if m.get("why2") and t > tr + 3.3 else m["why"]; t1 = tr + 3.3 if s1 != m["why"] else tr + 0.4
                puce(ctx, s1, 1090, 182, 42, BLANC, sc=back(clamp((t - t1) / 0.3)), pad=28)
                if tr + 0.9 < t and not 40.1 < t < 42.3: puce(ctx, "+1 IF YOU GOT IT!", 1080, 1010, 46, TURQ, sc=back(clamp((t - tr - 0.9) / 0.3)), pad=24)
        elif tr is None and t > 47.4:
            txt(ctx, [("COMMENT ", BLANC), ("A, B OR C!", JAUNE)], 1090, 98, 92, sc=back(clamp((t - 47.4) / 0.35)))
        else:
            mots = [("IS ", BLANC), ("ROBLOX", JAUNE), (" BANNED IN " + m["nom"] + "?", BLANC)]; px = 62; px = min(px, px * 1060 / sum(mesure(ctx, s, px) for s, _ in mots)); txt(ctx, mots, 1085, 92, px, sc=e)
        if not (tr and t > tr) and t < tc + 5.05: chrono(ctx, clamp(5 - (t - tc), 0.001, 5), sc=e)
        if m.get("pari") and m["pari"][0] < t < tr: bulle(ctx, m["pari"][1], 430, 330, 58, clamp((t - m["pari"][0]) / 0.25))
        if m.get("pari") and tr < t < tr + 2: bulle(ctx, "OOPS!", 430, 330, 66, clamp((t - tr) / 0.25))
    if 40.1 < t < 42.2: txt(ctx, [("YOUR SCORE: ", BLANC), ("? / 3", JAUNE)], 1080, 860, 120, sc=back(clamp((t - 40.1) / 0.3)))
    if 10.2 < t < 13.2: abonne(ctx, 960, 905 + 320 * io_(seg(t, 12.8, 13.2)), t, 10.2)
    if t > 48.6: abonne(ctx, 318, 850, t, 48.6, 0.68)
    ctx.select_font_face(FONT); ctx.set_font_size(22); s = "VERIFIED DEC 26, 2026"; ctx.move_to(W - 30 - ctx.text_extents(s)[4], H - 26); ctx.text_path(s); ctx.set_source_rgba(*NUIT, 0.75); ctx.fill()
    if t > FIN - 0.3 and not image.boucle:
        image.boucle = True; b0 = image(0.0); image.boucle = False; surf.flush(); return cv2.addWeighted(b0, seg(t, FIN - 0.3, FIN), img, 1 - seg(t, FIN - 0.3, FIN), 0)
    surf.flush(); return img
image.boucle = False


def son(path):
    from core.audio import sons
    x = sons.Mixeur(FIN, "ballia"); x.musique(gain=0.30); ev = x.evenement
    for r in MANCHES:
        if r["t0"] > 0: ev(r["t0"], "apparition"); [ev(r["t0"] + 0.35 + 0.12 * k, "apparition", 0.8) for k in range(3)]
        for k in range(5): ev(r["tc"] + k, "tic_final" if k == 4 else "tic", 0.8)
        if r["tr"]: ev(r["tr"] - 0.4, "transition", 0.5); ev(r["tr"], "bonne_reponse" if r["st"] == "ALLOWED" else "niveau_suivant")
    for t in (Z1, Z4, 26.8, 42.2): ev(t, "transition")
    ev(47.4, "suspense", 0.6); ev(10.2, "cta"); ev(48.6, "cta")
    for t, n in VOIX: x.parole(t, os.path.join(VDIR, f"{n:02d}.mp3")); print(f"{n:02d} {x.journal[-1][0]:.2f} -> {x._fin_voix:.2f}")
    x.ecrire(path)


def video():
    son(os.path.join(OUT, "rson.wav")); n = os.cpu_count() or 2
    ps = [subprocess.Popen([sys.executable, __file__, "part", str(k), str(n)]) for k in range(n)]
    if any([p.wait() for p in ps]): sys.exit("rendu incomplet")
    open(os.path.join(OUT, "l.txt"), "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(n))); f = os.path.join(OUT, NOM)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(OUT, "l.txt"), "-i", os.path.join(OUT, "rson.wav"), "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f], check=True); print(f)


if __name__ == "__main__":
    C.FIN, C.image, C.son = FIN, image, son
    video() if sys.argv[1] == "video" else C.main()
