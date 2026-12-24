"""Fabrique episodes/flag_v3_wide.py (16:9 natif) a partir de episodes/flag_v3.py : memes modules, mise en page paysage."""
import os
EPIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(EPIS, 'flag_v3.py')).read()
R = []
def rep(old, new, n=1):
    R.append((old, new, n))

rep('W, H = 1080, 1920', 'W, H = 1920, 1080')
rep('OUT = "/tmp/w/v3"', 'OUT = "/tmp/w/v3w"')
rep('PX, PY, PW, PH = 540, 960, 980, 1000          # panneau de la carte', 'PX, PY, PW, PH = 960, 620, 1300, 660           # panneau de la carte (16:9)')
rep("ORDRE = [0, 1, 2, 3, 4, 6, 5, 7, 8]           # l'appel a suivre / s'abonner tombe au milieu de la video",
    'ORDRE = [0, 1, 2, 3, 4, 6, 5, 7, 8] if os.environ.get("KEEP_CTA") else [0, 1, 2, 3, 4, 5, 7, 8]   # longue : un seul appel subscribe\nTAG = os.environ.get("RULE_TAG", "")')
rep('VOIX = os.environ.get("VOIX_DIR") or os.path.join(HERE, f"voix_v3_{VAR}")',
    'VOIX = os.environ.get("VOIX_DIR") or os.path.join(HERE, "voix_v2" if VAR == "blue" else f"voix_v3_{VAR}")')
BLUEV = '''    "blue": dict(   # l'episode BLUE (Grece) de flag_v2.py, memes textes et memes voix (voix_v2)
        cle="blue", mot="BLUE...", mot_cov="BLUE...", coul=(70, 150, 255), goutte=(13, 94, 175), reflet=(170, 210, 255),
        masque=lambda r, g, b: (b > 120) & (b - r > 60), ouv="GR",
        noms=[("US", "THE USA? OUT!", "USA? Out!", (-98, 40, 62)), ("FR", "FRANCE? OUT!", "France? Out!", (2, 46, 26)),
              ("BR", "BRAZIL? OUT!", "Brazil? Out!", (-52, -10, 60))],
        vague=("MORE THAN HALF", "THE WORLD, GONE!"),
        pieges=[dict(code="IN", zc=(1200, 900), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="blue wheel."),
                dict(code="PT", zc=(960, 900), caps=("PORTUGAL?", "TINY BLUE SHIELDS"), zoom="Portugal?", trouve="shields.")],
        tampon=("BLUE!", (40, 120, 255)),
        survit=("CA", "CANADA?", "ZERO BLUE", "Zero blue."),
        quiz=dict(rang=["BR", "AR", "FR", "UY", "ES"], barre=True, pil=("ONLY 3 SURVIVE", (60, 200, 90)), pil_mot="survive.",
                  cartes=[("DE", 290, 880, "Germany.", "SAFE"), ("IT", 790, 880, "Italy.", "SAFE")],
                  bulle=("ONE IS MISSING.", "WHICH ONE? COMMENT!"), bulle_mot="missing.", com_mot="Which one?"),
        lignes=["If your flag has blue... it disappears!", "The USA? Out! France? Out! Brazil? Out!", "More than half the world, gone!",
                "India looks safe. Zoom in... a blue wheel. Out!", "Portugal? Tiny blue shields. Out!", "Canada? Zero blue. It survives!",
                CTA_DIT, "World Cup champions. Only three survive.", "Germany. Italy. One is missing. Which one? Comment!"]),
}
CFG = VARIANTES[VAR]'''
rep('}\nCFG = VARIANTES[VAR]', BLUEV)
rep('''    for p, s0 in zip(pistes, t0):
        a = int(s0 * SR)
        voix[a:a + len(p)] += p''', '''    for i_, (p, s0) in enumerate(zip(pistes, t0)):
        if i_ not in ORDRE:
            continue
        a = int(s0 * SR)
        voix[a:a + len(p)] += p''')
rep('(a0, b0, w0), (a1, b1, w1), (a2, b2, w2) = [n[3] for n in CFG["noms"]]',
    '(a0, b0, w0), (a1, b1, w1), (a2, b2, w2) = [(n[3][0], n[3][1], n[3][2] * 1.5) for n in CFG["noms"]]')
rep('(ev["rafale"][0] + 0.5, 15, 12, 205),', '(ev["rafale"][0] + 0.5, 10, 8, 320),')
rep('(t0[3] - 0.2, 15, 12, 215)]', '(t0[3] - 0.2, 10, 8, 335)]')
rep('rng.uniform(80, 1000)', 'rng.uniform(80, 1840)')
rep('Q = CFG["quiz"]\n', 'Q = CFG["quiz"]\n    QX, QY, QS = {1: (1385, 675, 0.8), 2: (W / 2, 675, 0.8)}.get(len(Q["cartes"]), (1560, 900, 0.62))\n')
rep('colle_sc(im, g, 190, 1650 + 6 * math.sin(t * 5))', 'colle_sc(im, g, 170, 800 + 6 * math.sin(t * 5))')
rep('colle_sc(im, ks, 880, 1700 - abs(math.sin(t * 9)) * 60 * saut)', 'colle_sc(im, ks, 1750, 840 - abs(math.sin(t * 9)) * 60 * saut)')
rep('colle_sc(im, pilule_sp(f"OUT: {n}", 96), W / 2, 150)', 'colle_sc(im, pilule_sp(f"OUT: {n}", 72), 220, 80)')
rep('def loupe(im, code, t, ta, zc, R=230, pos=(600, 980)):', 'def loupe(im, code, t, ta, zc, R=205, pos=(1050, 770)):')
# scene 0
rep('sc = 1.0 + 0.05 * t / durs[0]', 'sc = 0.78 * (1.0 + 0.05 * t / durs[0])')
rep('colle_sc(im, card, W / 2, 900, sc)', 'colle_sc(im, card, W / 2, 610, sc)')
rep('bas = 900 + (hh + 48) * sc / 2', 'bas = 610 + (hh + 48) * sc / 2')
rep('                y = bas + 10 + ph * 480', '                x = W / 2 + (x - 540) * 0.78\n                y = bas + 6 + ph * 190')
rep('colle_sc(im, txt_sprite("IF YOUR FLAG HAS", 92, WHITE), W / 2, 210)', 'colle_sc(im, txt_sprite("IF YOUR FLAG HAS", 80, WHITE), W / 2, 75)')
rep('colle_sc(im, txt_sprite(CFG["mot"], 190 if len(CFG["mot"]) < 8 else 160, CFG["coul"], 18), W / 2, 345, 1 + 0.06 * math.sin(t * 8))',
    'colle_sc(im, txt_sprite(CFG["mot"], 150 if len(CFG["mot"]) < 8 else 130, CFG["coul"], 18), W / 2, 195, 1 + 0.06 * math.sin(t * 8))')
rep('colle_sc(im, pilule_sp("IT DISAPPEARS!", 96), W / 2, 1380, pop((t - a) * 5))', 'colle_sc(im, pilule_sp("IT DISAPPEARS!", 76), W / 2, 968, pop((t - a) * 5))')
# scenes 1-2
rep('colle_sc(im, txt_sprite(cap, 104 if len(cap) < 15 else 88, WHITE), W / 2, 315, pop((t - a) * 5))',
    'colle_sc(im, txt_sprite(cap, 104 if len(cap) < 15 else 88, WHITE), W / 2, 175, pop((t - a) * 5))')
rep('colle_sc(im, txt_sprite(CFG["vague"][0], 100, YEL), W / 2, 300, pop((t - a) * 5))', 'colle_sc(im, txt_sprite(CFG["vague"][0], 100, YEL), W / 2, 115, pop((t - a) * 5))')
rep('colle_sc(im, txt_sprite(CFG["vague"][1], 80, WHITE), W / 2, 395, pop((t - a - durs[2] * 0.5) * 5))',
    'colle_sc(im, txt_sprite(CFG["vague"][1], 80, WHITE), W / 2, 220, pop((t - a - durs[2] * 0.5) * 5))')
# scenes 3-4
rep('colle_sc(im, cards[code], W / 2 + (1 - entree) * 1100, 820)', 'colle_sc(im, cards[code], W / 2 + (1 - entree) * 1500, 640)')
rep('colle_sc(im, st_blue, 860, 740, pop((t - tb) * 4))', 'colle_sc(im, st_blue, 1310, 500, pop((t - tb) * 4))')
rep('colle_sc(im, st_out, W / 2, 1180, pop((t - to) * 4))', 'colle_sc(im, st_out, 640, 905, pop((t - to) * 4))')
rep('texte_haut(im, t, caps, 300, 115)', 'texte_haut(im, t, caps, 90, 105)')
# scene 5
rep('colle_sc(im, lueur, W / 2, 820)', 'colle_sc(im, lueur, W / 2, 640)')
rep('eclats(im, W / 2, 820, 520, 18)', 'eclats(im, W / 2, 640, 480, 18)')
rep('colle_sc(im, cards[SV], W / 2 + (1 - entree) * 1100, 820, 1 + (', 'colle_sc(im, cards[SV], W / 2 + (1 - entree) * 1500, 640, 1 + (')
rep('CFG["survit"][2], 100, YEL)], 300, 125)', 'CFG["survit"][2], 100, YEL)], 90, 105)')
rep('colle_sc(im, st_safe, W / 2, 1230, pop((t - ev["ca_ok"]) * 4))', 'colle_sc(im, st_safe, W / 2, 945, pop((t - ev["ca_ok"]) * 4))')
# scene 6
rep('colle_sc(im, txt_sprite("STILL ON", 120, WHITE), W / 2, 230, pop((t - a) * 5))', 'colle_sc(im, txt_sprite("STILL ON", 100, WHITE), W / 2, 80, pop((t - a) * 5))')
rep('colle_sc(im, txt_sprite("THE MAP?", 120, YEL), W / 2, 370, pop((t - a - 0.15) * 5))', 'colle_sc(im, txt_sprite("THE MAP?", 100, YEL), W / 2, 185, pop((t - a - 0.15) * 5))')
rep('cx, cy, vw = cam_lon(15, 12, 215)', 'cx, cy, vw = cam_lon(10, 8, 335)')
rep('vue = monde.vue(cx, cy, vw)[260:740]', 'vue = monde.vue(cx, cy, vw)[110:550]')
rep('W / 2, 760, min(1.0, ease((t - a) / 0.35) * 0.3 + 0.7))', 'W / 2, 500, min(1.0, ease((t - a) / 0.35) * 0.3 + 0.7))')
rep('colle_sc(im, pilule_sp(cta, 130), W / 2, 1220, sc)', 'colle_sc(im, pilule_sp(cta, 110), W / 2, 850, sc)')
rep('colle_sc(im, cloche, W / 2 + 330, 1080, pop((u - 0.25) * 5), rot=int(12 * math.sin(u * 20)))', 'colle_sc(im, cloche, W / 2 + 400, 760, pop((u - 0.25) * 5), rot=int(12 * math.sin(u * 20)))')
rep('colle_sc(im, main, W / 2 + 250, 1330 + 14 * math.sin(t * 16))', 'colle_sc(im, main, W / 2 + 330, 955 + 14 * math.sin(t * 16))')
# quiz
rep('colle_sc(im, txt_sprite(tq1, 120, YEL), W / 2, 170, pop((t - a) * 5))', 'colle_sc(im, txt_sprite(tq1, 96, YEL), W / 2, 75, pop((t - a) * 5))')
rep('colle_sc(im, txt_sprite(tq2, 120, WHITE), W / 2, 300, pop((t - a - 0.15) * 5))', 'colle_sc(im, txt_sprite(tq2, 96, WHITE), W / 2, 175, pop((t - a - 0.15) * 5))')
rep('colle_sc(im, pilule_sp(Q["pil"][0], 70, WHITE, Q["pil"][1]), W / 2, 440, pop((t - tb) * 5))', 'colle_sc(im, pilule_sp(Q["pil"][0], 60, WHITE, Q["pil"][1]), W / 2, 268, pop((t - tb) * 5))')
rep('                x = 135 + i * 202', '                x = W / 2 - (len(elim_q) - 1) * 101 + i * 202')
rep('colle_sc(im, cd, x, 590, pop((t - ta) * 6))', 'colle_sc(im, cd, x, 382, pop((t - ta) * 6))')
rep('d.line((x - 70, 545, x + 70, 635), fill=BLACK, width=22)', 'd.line((x - 70, 337, x + 70, 427), fill=BLACK, width=22)', 2)
rep('d.line((x - 70, 545, x + 70, 635), fill=RED, width=12)', 'd.line((x - 70, 337, x + 70, 427), fill=RED, width=12)', 2)
rep('            for k, (code, x, y, mot, stp) in enumerate(Q["cartes"]):\n', '            for k, (code, x, y, mot, stp) in enumerate(Q["cartes"]):\n                x, y = W / 2 + (x - 540) * (1.7 if len(Q["cartes"]) < 3 else 1.5), 675\n')
rep('eclats(im, 540, 1200, 230 + 10 * math.sin(t * 8), 14)', 'eclats(im, QX, QY, 230 * QS + 10 * math.sin(t * 8), 14)')
rep('colle_sc(im, ombre_portee(box, 12, 18, 12, 140), 540, 1200, pop((t - tq) * 5) * (1 + 0.03 * math.sin(t * 10)))',
    'colle_sc(im, ombre_portee(box, 12, 18, 12, 140), QX, QY, QS * pop((t - tq) * 5) * (1 + 0.03 * math.sin(t * 10)))')
rep('                bx0, by0, bx1, by1 = 330, 1450, 1050, 1690\n                d = ImageDraw.Draw(im)\n                d.rounded_rectangle((bx0 + 8, by0 + 12, bx1 + 8, by1 + 12), radius=50, fill=(0, 0, 0, 120))',
    '                bx0, by0, bx1, by1 = 330, 852, 1050, 1028\n                d = ImageDraw.Draw(im)\n                d.rounded_rectangle((bx0 + 8, by0 + 12, bx1 + 8, by1 + 12), radius=50, fill=(0, 0, 0, 120))')
rep('                d.text(((bx0 + bx1) / 2, by0 + 80), Q["bulle"][0], font=font(70), fill=BLACK, anchor="mm")', '                d.text(((bx0 + bx1) / 2, by0 + 56), Q["bulle"][0], font=font(58), fill=BLACK, anchor="mm")')
rep('                    d.text(((bx0 + bx1) / 2, by0 + 170), Q["bulle"][1], font=font(64), fill=RED, anchor="mm")', '                    d.text(((bx0 + bx1) / 2, by0 + 124), Q["bulle"][1], font=font(54), fill=RED, anchor="mm")')
rep('colle_sc(im, pilule_sp(str(n), 120, WHITE, RED), 910, 1230, pop(((t - fv) % (DECOMPTE / 3)) * 6))', 'colle_sc(im, pilule_sp(str(n), 100, WHITE, RED), 1240, 940, pop(((t - fv) % (DECOMPTE / 3)) * 6))')
rep('colle_sc(im, grips[("smug", bouche(fi))], 190, 1650 + 6 * math.sin(t * 5))', 'colle_sc(im, grips[("smug", bouche(fi))], 170, 800 + 6 * math.sin(t * 5))')
# barre, etiquette, pastille RULE
rep('d.rounded_rectangle((40, 1868, W - 40, 1896), radius=14, fill=(0, 0, 0, 160))', 'd.rounded_rectangle((40, 1044, W - 40, 1068), radius=12, fill=(0, 0, 0, 160))')
rep('d.rounded_rectangle((46, 1873, 46 + (W - 92) * u, 1891), radius=9, fill=YEL)', 'd.rounded_rectangle((46, 1049, 46 + (W - 92) * u, 1063), radius=7, fill=YEL)')
rep('colle_sc(im, kik_mini, 46 + (W - 92) * u, 1882)', 'colle_sc(im, kik_mini, 46 + (W - 92) * u, 1056)')
rep('            colle_sc(im, etiquette, W / 2, 1560 + 6 * math.sin(t * 6), 1 + 0.04 * math.sin(t * 9))\n',
    '            colle_sc(im, etiquette, 1700, 165 + 4 * math.sin(t * 6), 0.8 * (1 + 0.04 * math.sin(t * 9)))\n        if TAG:\n            colle_sc(im, pilule_sp(f"RULE {TAG}", 56, WHITE, RED), 1700, 72)\n')
rep('    add(ev["abonne"], ton(1568, 0.5, 0.25, 7) + ton(2093, 0.5, 0.12, 7))', '    if 6 in ORDRE:\n        add(ev["abonne"], ton(1568, 0.5, 0.25, 7) + ton(2093, 0.5, 0.12, 7))')
rep('"""Kik vs Grip : « IF YOUR FLAG HAS ... IT DISAPPEARS », version 3', '"""VERSION 16:9 (1920x1080) POUR LA LONGUE, fabriquee depuis flag_v3.py par outils (ne pas editer a la main : memes modules, mise en page paysage).\nVariables : RULE_TAG="3/10" (pastille), KEEP_CTA=1 (garde l\'appel subscribe du milieu).\n\nKik vs Grip : « IF YOUR FLAG HAS ... IT DISAPPEARS », version 3')
ok = True
for old, new, n in R:
    c = src.count(old)
    if c != n:
        print('!! compte', c, 'attendu', n, ':', old[:90].replace('\n', ' | ')); ok = False
    src = src.replace(old, new)
assert ok
open(os.path.join(EPIS, 'flag_v3_wide.py'), 'w').write(src)
print('ok', len(R), 'remplacements')
