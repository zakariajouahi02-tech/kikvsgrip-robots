#!/usr/bin/env python3
"""Kik vs Grip : « IF YOUR FLAG HAS ... IT DISAPPEARS », version 3 = le moteur du BLUE (Grece, viral) avec variantes.

  python3 flag_v3.py <star|yellow|sun|red|black|stripes|bird|weapon|plant|triangle|circle> test 3 10 ...   images de controle
  python3 flag_v3.py <star|yellow|sun|red> go               rendu YouTube + TikTok/Facebook
  python3 flag_v3.py <star|yellow|sun|red> mini             miniature (style Grece)

Meme serie que flag_serie.py (qu'on ne touche pas), mais une carte du monde ou chaque pays porte son drapeau,
une camera qui bouge, des tampons qui rebondissent, une loupe sur les pieges et un quiz ferme a la fin.

Donnees : flag_serie_data.json, liste « blue » (Factbook + dessin flag-icons, verifiee le 20 dec. 2026).
Pays de pays_exclus : ils tombent sur la carte en gris, sans leur drapeau, et ne sont jamais nommes.

  python3 flag_v2.py stills        4 images de controle dans /tmp/w/v2
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "archives-code/ff"))
import flag_disparait as FD  # noqa: E402
import last_one_standing as L  # noqa: E402
import flag_serie as S  # noqa: E402

W, H = 1080, 1920
OUT = "/tmp/w/v3"
FONT = os.path.join(ROOT, "fonts", "LuckiestGuy-Regular.ttf")
if not os.path.exists(FONT):
    FONT = "/home/claude/work/fonts/package/files/luckiest-guy-latin-400-normal.woff"
YEL, WHITE, BLACK, RED = (255, 222, 0), (255, 255, 255), (12, 12, 20), (226, 30, 40)
BLUE, GREEN, GREY = (40, 120, 255), (60, 200, 90), (70, 76, 96)
DATA = json.load(open(os.path.join(HERE, "flag_serie_data.json")))
VAR = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "red"
CTA_DIT = "Still on the map? Subscribe, and comment your country!"   # le subscribe se DIT au milieu (regle de Zak)
VARIANTES = {
    "red": dict(
        cle="red", mot="RED...", mot_cov="RED...", coul=(255, 60, 60), goutte=(190, 20, 30), reflet=(255, 150, 150),
        masque=lambda r, g, b: (r > 150) & (g < 110) & (b < 110), ouv="ID",
        noms=[("US", "THE USA? OUT!", "USA? Out!", (-98, 40, 62)), ("JP", "JAPAN? OUT!", "Japan? Out!", (138, 37, 34)),
              ("CA", "CANADA? OUT!", "Canada? Out!", (-100, 58, 60))],
        vague=("ALMOST THE", "WHOLE WORLD, GONE!"),
        pieges=[dict(code="AU", zc=(600, 450), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="red crosses."),
                dict(code="NZ", zc=(1840, 440), caps=("NEW ZEALAND?", "TINY RED STARS"), zoom="New Zealand?", trouve="stars.")],
        tampon=("RED!", (226, 30, 40)),
        survit=("GR", "GREECE?", "ZERO RED", "Zero red."),
        quiz=dict(rang=["DE", "IT", "FR", "ES", "GB-ENG"], barre=True, pil=("ONLY 3 SURVIVE", (60, 200, 90)), pil_mot="survive.",
                  cartes=[("BR", 290, 880, "Brazil.", "SAFE"), ("AR", 790, 880, "Argentina.", "SAFE")],
                  bulle=("ONE IS MISSING.", "WHICH ONE? COMMENT!"), bulle_mot="missing.", com_mot="Which one?"),
        lignes=["If your flag has red... it disappears!", "The USA? Out! Japan? Out! Canada? Out!", "Almost the whole world, gone!",
                "Australia looks safe. Zoom in... red crosses. Out!", "New Zealand? Tiny red stars. Out!", "Greece? Zero red. It survives!",
                CTA_DIT, "World Cup champions. Only three survive.", "Brazil. Argentina. One is missing. Which one? Comment!"]),
    "star": dict(
        cle="star", mot="A STAR...", mot_cov="A STAR...", coul=(255, 222, 0), goutte=(235, 185, 0), reflet=(255, 245, 170),
        masque=lambda r, g, b: (r > 200) & (g > 160) & (b < 110), ouv="VN",
        noms=[("US", "THE USA? OUT!", "USA? Out!", (-98, 40, 62)), ("AU", "AUSTRALIA? OUT!", "Australia? Out!", (134, -25, 44)),
              ("CL", "CHILE? OUT!", "Chile? Out!", (-71, -35, 40))],
        vague=("A THIRD OF", "THE WORLD, GONE!"),
        pieges=[dict(code="MA", zc=(1200, 872), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="green star."),
                dict(code="ET", zc=(1200, 900), caps=("ETHIOPIA?", "A GOLDEN STAR"), zoom="Ethiopia?", trouve="star.")],
        tampon=("STAR!", (235, 170, 0)),
        survit=("CA", "CANADA?", "ZERO STARS", "Zero stars."),
        quiz=dict(rang=["DE", "IT", "FR", "ES", "AR"], barre=False, pil=("ONLY 1 IS OUT", (226, 30, 40)), pil_mot="out.",
                  cartes=[("BR", 200, 860, "Brazil,", "?"), ("GB-ENG", 540, 860, "England", "?"), ("UY", 880, 860, "Uruguay?", "?")],
                  taille=300, bulle=("WHICH ONE IS OUT?", "COMMENT!"), bulle_mot="Uruguay?", com_mot="Comment!"),
        lignes=["If your flag has a star... it disappears!", "The USA? Out! Australia? Out! Chile? Out!", "A third of the world, gone!",
                "Morocco looks safe. Zoom in... a green star. Out!", "Ethiopia? A golden star. Out!", "Canada? Zero stars. It survives!",
                CTA_DIT, "World Cup champions. Only one is out.", "Brazil, England or Uruguay? Comment!"]),
    "black": dict(
        cle="black", mot="BLACK...", mot_cov="BLACK...", coul=(235, 235, 240), goutte=(20, 20, 26), reflet=(110, 110, 125),
        masque=lambda r, g, b: (r < 70) & (g < 70) & (b < 70), ouv="DE",
        noms=[("KE", "KENYA? OUT!", "Kenya? Out!", (38, 0, 30)), ("JM", "JAMAICA? OUT!", "Jamaica? Out!", (-77, 18, 26)),
              ("ZA", "SOUTH AFRICA? OUT!", "South Africa? Out!", (25, -29, 34))],
        vague=("ALMOST A THIRD", "OF THE WORLD, GONE!"),
        pieges=[dict(code="AL", zc=(1200, 900), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="black eagle."),
                dict(code="BB", zc=(1200, 900), caps=("BARBADOS?", "A BLACK TRIDENT"), zoom="Barbados?", trouve="trident.")],
        tampon=("BLACK!", (30, 30, 36)),
        survit=("PH", "PHILIPPINES?", "ZERO BLACK", "Zero black."),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["DE", "BE", "EE", "JM", "ZA"], barre=True, pil=("5 FLAGS GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("KE", 200, 860, "Kenya,", "?"), ("EG", 540, 860, "Egypt", "?"), ("NG", 880, 860, "Nigeria?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Nigeria?", com_mot="Comment!"),
        lignes=["If your flag has black... it disappears!", "Kenya? Out! Jamaica? Out! South Africa? Out!", "Almost a third of the world, gone!",
                "Albania looks safe. Zoom in... a black eagle. Out!", "Barbados? A black trident. Out!", "The Philippines? Zero black. It survives!",
                CTA_DIT, "Five flags gone. Only one of these survives.", "Kenya, Egypt or Nigeria? Comment!"]),
    "stripes": dict(
        cle="three", mot="3 STRIPES...", mot_cov="3 STRIPES...", coul=(255, 222, 0), goutte=(70, 120, 230), reflet=(190, 210, 255),
        masque=lambda r, g, b: r >= 0, ouv="FR",
        noms=[("IT", "ITALY? OUT!", "Italy? Out!", (12, 43, 26)), ("DE", "GERMANY? OUT!", "Germany? Out!", (10, 51, 26)),
              ("MX", "MEXICO? OUT!", "Mexico? Out!", (-102, 23, 40))],
        vague=("A THIRD OF", "THE WORLD, GONE!"),
        pieges=[dict(code="AR", zc=(300, 600), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="three stripes!"),
                dict(code="IE", zc=(800, 900), caps=("IRELAND?", "GREEN, WHITE, ORANGE"), zoom="Ireland?", trouve="orange.")],
        tampon=("3 STRIPES!", (60, 120, 255)),
        survit=("ID", "INDONESIA?", "ONLY TWO", "Only two stripes."),
        quiz=dict(rang=["DE", "IT", "FR", "AR"], barre=True, pil=("4 ARE OUT", (226, 30, 40)), pil_mot="out.",
                  cartes=[("BR", 290, 880, "Brazil", "SAFE"), ("GB-ENG", 790, 880, "England", "SAFE")],
                  bulle=("AND SPAIN?", "OUT OR SAFE? COMMENT!"), bulle_mot="Spain?", com_mot="Comment!"),
        lignes=["If your flag has three stripes... it disappears!", "Italy? Out! Germany? Out! Mexico? Out!", "A third of the world, gone!",
                "Argentina looks safe. Zoom in... three stripes! Out!", "Ireland? Green, white, orange. Out!", "Indonesia? Only two stripes. It survives!",
                CTA_DIT, "World Cup champions. Four are out.", "Brazil and England are safe. But Spain? Out or safe? Comment!"]),
    "yellow": dict(
        cle="yellow", mot="YELLOW...", mot_cov="YELLOW...", coul=(255, 222, 0), goutte=(235, 185, 0), reflet=(255, 245, 170),
        masque=lambda r, g, b: (r > 200) & (g > 160) & (b < 110), ouv="BR",
        noms=[("DE", "GERMANY? OUT!", "Germany? Out!", (10, 51, 30)), ("ES", "SPAIN? OUT!", "Spain? Out!", (-4, 40, 30)),
              ("PH", "PHILIPPINES? OUT!", "Philippines? Out!", (122, 12, 30))],
        vague=("HALF THE WORLD,", "GONE!"),
        pieges=[dict(code="EG", zc=(1200, 860), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="golden eagle."),
                dict(code="PT", zc=(630, 840), caps=("PORTUGAL?", "A GOLDEN GLOBE"), zoom="Portugal?", trouve="globe.")],
        tampon=("YELLOW!", (235, 170, 0)),
        survit=("JP", "JAPAN?", "ZERO YELLOW", "Zero yellow."),
        quiz=dict(rang=["BR", "DE", "ES", "AR", "UY"], barre=True, pil=("ONLY 3 SURVIVE", (60, 200, 90)), pil_mot="survive.",
                  cartes=[("FR", 290, 880, "France.", "SAFE"), ("IT", 790, 880, "Italy.", "SAFE")],
                  bulle=("ONE IS MISSING.", "WHICH ONE? COMMENT!"), bulle_mot="missing.", com_mot="Which one?"),
        lignes=["If your flag has yellow... it disappears!", "Germany? Out! Spain? Out! The Philippines? Out!", "Half the world, gone!",
                "Egypt looks safe. Zoom in... a golden eagle. Out!", "Portugal? A golden globe. Out!", "Japan? Zero yellow. It survives!",
                CTA_DIT, "World Cup champions. Only three survive.", "France. Italy. One is missing. Which one? Comment!"]),
    "sun": dict(
        cle="sun", mot="A SUN...", mot_cov="A SUN...", coul=(255, 190, 0), goutte=(235, 185, 0), reflet=(255, 245, 170),
        masque=lambda r, g, b: (r > 200) & (g > 160) & (b < 110), ouv="PH",
        noms=[("JP", "JAPAN? OUT!", "Japan? Out!", (138, 37, 34)), ("AR", "ARGENTINA? OUT!", "Argentina? Out!", (-64, -36, 46)),
              ("NP", "NEPAL? OUT!", "Nepal? Out!", (84, 28, 30))],
        vague=("ONLY 14 FLAGS!", "IS YOURS ONE?"),
        pieges=[dict(code="UY", zc=(500, 500), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="a face."),
                dict(code="KZ", zc=(1360, 760), caps=("KAZAKHSTAN?", "A GOLDEN SUN"), zoom="Kazakhstan?", trouve="sun.")],
        tampon=("SUN!", (240, 150, 0)),
        survit=("ID", "INDONESIA?", "NO SUN", "No sun."),
        quiz=dict(rang=["BR", "DE", "IT", "FR", "ES"], barre=False, pil=("2 ARE OUT", (226, 30, 40)), pil_mot="out.",
                  cartes=[("AR", 290, 880, "Argentina", "OUT!")],
                  bulle=("WHO'S THE OTHER?", "COMMENT!"), bulle_mot="other?", com_mot="Comment!"),
        lignes=["If your flag has a sun... it disappears!", "Japan? Out! Argentina? Out! Nepal? Out!", "Only fourteen flags. Is yours one of them?",
                "Uruguay looks safe. Zoom in... a sun with a face. Out!", "Kazakhstan? A golden sun. Out!", "Indonesia? No sun. It survives!",
                CTA_DIT, "World Cup champions. Two are out.", "Argentina is one. Which is the other? Comment!"]),
    # ---- 24 dec. 2026 : bird, weapon, plant, triangle, circle. Verifs : description Factbook + dessin flag-icons regarde un par un.
    # Listes corrigees (plant3, triangle3, circle3) : Perou retire (drapeau sans armoiries), Mexique et Vanuatu ajoutes (cactus, feuilles) ;
    # Uruguay et Slovenie retires des triangles, Salvador ajoute ; Costa Rica et Singapour retires des cercles, Bresil et Coree du Sud ajoutes.
    "bird": dict(
        cle="bird", mot="A BIRD...", mot_cov="A BIRD...", coul=(255, 170, 60), goutte=(20, 20, 26), reflet=(110, 110, 125),
        masque=lambda r, g, b: (r < 70) & (g < 70) & (b < 70), ouv="AL",
        noms=[("MX", "MEXICO? OUT!", "Mexico? Out!", (-102, 23, 40)), ("EG", "EGYPT? OUT!", "Egypt? Out!", (30, 27, 30)),
              ("UG", "UGANDA? OUT!", "Uganda? Out!", (32, 1, 26))],
        vague=("ONLY A FEW FLAGS!", "IS YOURS ONE?"),
        pieges=[dict(code="ZM", zc=(1925, 350), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="eagle."),
                dict(code="DM", zc=(1225, 890), caps=("DOMINICA?", "A PURPLE PARROT"), zoom="Dominica?", trouve="parrot.")],
        tampon=("BIRD!", (240, 150, 0)),
        survit=("US", "THE USA?", "ZERO BIRDS", "Zero birds."),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["AL", "MX", "EG", "UG", "ZM"], barre=True, pil=("5 FLAGS GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("ZW", 200, 860, "Zimbabwe,", "?"), ("GH", 540, 860, "Ghana", "?"), ("PG", 880, 860, "Guinea?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Guinea?", com_mot="Comment!"),
        lignes=["If your flag has a bird... it disappears!", "Mexico? Out! Egypt? Out! Uganda? Out!", "Only a few flags have one. Is yours one of them?",
                "Zambia looks safe. Zoom in... an orange eagle. Out!", "Dominica? A purple parrot. Out!", "The USA? Zero birds. It survives!",
                CTA_DIT, "Five flags gone. Only one of these survives.", "Zimbabwe, Ghana or Papua New Guinea? Comment!"]),
    "weapon": dict(
        cle="weapon", mot="A WEAPON...", mot_cov="A WEAPON...", coul=(255, 90, 70), goutte=(235, 185, 0), reflet=(255, 245, 170),
        masque=lambda r, g, b: (r > 200) & (g > 160) & (b < 110), ouv="AO",
        noms=[("KE", "KENYA? OUT!", "Kenya? Out!", (38, 0, 30)), ("LK", "SRI LANKA? OUT!", "Sri Lanka? Out!", (81, 8, 22)),
              ("OM", "OMAN? OUT!", "Oman? Out!", (56, 21, 26))],
        vague=("JUST A HANDFUL!", "IS YOURS ONE?"),
        pieges=[dict(code="GT", zc=(1200, 960), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="rifles."),
                dict(code="MZ", zc=(520, 900), caps=("MOZAMBIQUE?", "A RIFLE ON THE FLAG"), zoom="Mozambique?", trouve="flag.")],
        tampon=("WEAPON!", (226, 30, 40)), tampon_taille=92,
        survit=("CH", "SWITZERLAND?", "NO KNIFE HERE", "No knife"),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["AO", "KE", "LK", "OM", "MZ"], barre=True, pil=("5 FLAGS GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("SZ", 200, 860, "Eswatini,", "?"), ("JO", 540, 860, "Jordan", "?"), ("HT", 880, 860, "Haiti?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Haiti?", com_mot="Comment!"),
        lignes=["If your flag has a weapon... it disappears!", "Kenya? Out! Sri Lanka? Out! Oman? Out!", "Just a handful of flags. Is yours one of them?",
                "Guatemala looks safe. Zoom in... crossed rifles. Out!", "Mozambique? A rifle on the flag. Out!", "Switzerland? No knife here. It survives!",
                CTA_DIT, "Five flags gone. Only one of these survives.", "Eswatini, Jordan or Haiti? Comment!"]),
    "plant": dict(
        cle="plant3", mot="A PLANT...", mot_cov="A PLANT...", coul=(90, 220, 120), goutte=(190, 20, 30), reflet=(255, 150, 150),
        masque=lambda r, g, b: (r > 150) & (g < 110) & (b < 110), ouv="CA",
        noms=[("LB", "LEBANON? OUT!", "Lebanon? Out!", (36, 34, 18)), ("ER", "ERITREA? OUT!", "Eritrea? Out!", (39, 15, 24)),
              ("BZ", "BELIZE? OUT!", "Belize? Out!", (-88.7, 17, 20))],
        vague=("TREES, LEAVES,", "BRANCHES... GONE!"),
        pieges=[dict(code="MX", zc=(1200, 950), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="cactus."),
                dict(code="GD", zc=(440, 900), caps=("GRENADA?", "A TINY NUTMEG"), zoom="Grenada?", trouve="nutmeg.")],
        tampon=("PLANT!", (40, 160, 70)),
        survit=("IE", "IRELAND?", "NO SHAMROCK", "No shamrock"),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["CA", "LB", "ER", "BZ", "MX"], barre=True, pil=("5 FLAGS GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("CY", 200, 860, "Cyprus,", "?"), ("HT", 540, 860, "Haiti", "?"), ("JM", 880, 860, "Jamaica?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Jamaica?", com_mot="Comment!"),
        lignes=["If your flag has a plant... it disappears!", "Lebanon? Out! Eritrea? Out! Belize? Out!", "Trees, leaves, branches. All gone!",
                "Mexico looks safe. Zoom in... a cactus. Out!", "Grenada? A tiny nutmeg. Out!", "Ireland? No shamrock here. It survives!",
                CTA_DIT, "Five flags gone. Only one of these survives.", "Cyprus, Haiti or Jamaica? Comment!"]),
    "triangle": dict(
        cle="triangle3", mot="A TRIANGLE...", mot_cov="A TRIANGLE...", coul=(255, 222, 0), goutte=(40, 90, 190), reflet=(170, 210, 255),
        masque=lambda r, g, b: (b > 100) & (b - r > 60), ouv="CZ",
        noms=[("PH", "PHILIPPINES? OUT!", "Philippines? Out!", (122, 12, 30)), ("ZA", "SOUTH AFRICA? OUT!", "South Africa? Out!", (25, -29, 34)),
              ("JO", "JORDAN? OUT!", "Jordan? Out!", (36, 31, 22))],
        vague=("TRIANGLES", "EVERYWHERE!"),
        pieges=[dict(code="NI", zc=(1200, 880), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="triangle."),
                dict(code="JM", zc=(1200, 540), caps=("JAMAICA?", "COUNT THEM: 4 TRIANGLES"), zoom="Jamaica?", trouve="triangles.")],
        tampon=("TRIANGLE!", (60, 120, 255)), tampon_taille=80,
        survit=("EG", "EGYPT?", "NO PYRAMID", "No pyramid"),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["CZ", "PH", "ZA", "JO", "JM"], barre=True, pil=("5 FLAGS GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("TL", 200, 860, "Timor-Leste,", "?"), ("TH", 540, 860, "Thailand", "?"), ("BS", 880, 860, "Bahamas?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Bahamas?", com_mot="Comment!"),
        lignes=["If your flag has a triangle... it disappears!", "The Philippines? Out! South Africa? Out! Jordan? Out!", "Triangles everywhere! Is yours gone too?",
                "Nicaragua looks safe. Zoom in... a tiny triangle. Out!", "Jamaica? Count them. Four triangles. Out!", "Egypt? No pyramid here. It survives!",
                CTA_DIT, "Five flags gone. Only one of these survives.", "Timor-Leste, Thailand or the Bahamas? Comment!"]),
    "circle": dict(
        cle="circle3", mot="A CIRCLE...", mot_cov="A CIRCLE...", coul=(255, 90, 90), goutte=(190, 20, 30), reflet=(255, 150, 150),
        masque=lambda r, g, b: (r > 150) & (g < 110) & (b < 110), ouv="JP",
        noms=[("BD", "BANGLADESH? OUT!", "Bangladesh? Out!", (90, 24, 22)), ("IN", "INDIA? OUT!", "India? Out!", (79, 22, 36)),
              ("BR", "BRAZIL? OUT!", "Brazil? Out!", (-52, -10, 60))],
        vague=("CIRCLES ALL", "OVER THE MAP!"),
        pieges=[dict(code="UG", zc=(1200, 900), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="circle."),
                dict(code="KR", zc=(1200, 900), caps=("SOUTH KOREA?", "YIN AND YANG: A CIRCLE"), zoom="Korea?", trouve="circle.")],
        tampon=("CIRCLE!", (226, 30, 40)),
        survit=("DZ", "ALGERIA?", "JUST A CRESCENT", "crescent."),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["JP", "BD", "IN", "BR", "KR"], barre=True, pil=("5 FLAGS GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("LA", 200, 860, "Laos,", "?"), ("VN", 540, 860, "Vietnam", "?"), ("PW", 880, 860, "Palau?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Palau?", com_mot="Comment!"),
        lignes=["If your flag has a circle... it disappears!", "Bangladesh? Out! India? Out! Brazil? Out!", "Circles all over the map! Is yours gone too?",
                "Uganda looks safe. Zoom in... a white circle. Out!", "South Korea? Yin and yang, in a circle. Out!", "Algeria? Just a crescent. It survives!",
                CTA_DIT, "Five flags gone. Only one of these survives.", "Laos, Vietnam or Palau? Comment!"]),
    # ---- 26 dec. 2026 : white (dessins flag-icons + Factbook) et coast (world-countries + Factbook : 43 membres de l'ONU + Vatican, sans Kosovo)
    "white": dict(
        cle="white", mot="WHITE...", mot_cov="WHITE...", coul=(255, 255, 255), goutte=(240, 243, 250), reflet=(255, 255, 255), vide=(52, 58, 80),
        masque=lambda r, g, b: (r > 170) & (g > 170) & (b > 170), ouv="GB", longue=True,
        noms=[("US", "THE USA? OUT!", "USA? Out!", (-98, 40, 62)), ("PH", "PHILIPPINES? OUT!", "Philippines? Out!", (122, 12, 30)),
              ("CA", "CANADA? OUT!", "Canada? Out!", (-100, 58, 60))],
        vague=("MORE THAN HALF", "THE WORLD, GONE!"),
        pieges=[dict(code="BR", zc=(1200, 900), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="white stars."),
                dict(code="PT", zc=(960, 900), caps=("PORTUGAL?", "A WHITE SHIELD"), zoom="Portugal?", trouve="shield.")],
        tampon=("WHITE!", (90, 110, 160)),
        survit=("DE", "GERMANY?", "ZERO WHITE", "Zero white."),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["US", "PH", "CA", "BR", "PT"], barre=True, pil=("5 FLAGS GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("MX", 200, 860, "Mexico,", "?"), ("SE", 540, 860, "Sweden", "?"), ("AR", 880, 860, "Argentina?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Argentina?", com_mot="Comment!"),
        lignes=["If your flag has white... it disappears!", "The USA? Out! The Philippines? Out! Canada? Out!", "More than half the world, gone!",
                "Brazil looks safe. Zoom in... white stars. Out!", "Portugal? Tiny white shield. Out!", "Germany? Zero white. It survives!",
                "Still on the map? Subscribe, then watch the full game below!", "Five flags gone. Only one of these survives.",
                "Mexico, Sweden or Argentina? Comment!"]),
    "coast": dict(
        cle="no_coast", titre="IF YOUR COUNTRY HAS", mot="NO COASTLINE...", mot_cov="NO COASTLINE...", taille_mot=122, coul=(120, 210, 255),
        goutte=(226, 30, 40), reflet=(255, 150, 150), masque=lambda r, g, b: (r > 150) & (g < 110) & (b < 110), ouv="CH", longue=True, vide=(52, 58, 80),
        carte=True, compte_tout=True,
        noms=[("CH", "SWITZERLAND? OUT!", "Switzerland? Out!", (8.3, 46.8, 18)), ("AT", "AUSTRIA? OUT!", "Austria? Out!", (14, 47.6, 20)),
              ("NP", "NEPAL? OUT!", "Nepal? Out!", (84, 28, 30))],
        vague=("44 COUNTRIES,", "GONE!"),
        pieges=[dict(code="BO", vue=(-66, -17, 34), caps=("LOOKS SAFE?", "IT HAS A NAVY!"), zoom="navy!", trouve="no coast."),
                dict(code="KZ", vue=(63, 47, 50), caps=("KAZAKHSTAN?", "THE CASPIAN DOESN'T COUNT"), taille2=62, zoom="Kazakhstan?", trouve="count.")],
        tampon=("NO COAST!", (30, 110, 220)), tampon_taille=84,
        survit=("JO", "JORDAN?", "16 MILES OF COAST", "of coast."),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["CH", "AT", "NP", "BO", "KZ"], barre=True, pil=("5 COUNTRIES GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("HU", 200, 860, "Hungary,", "?"), ("SI", 540, 860, "Slovenia", "?"), ("LA", 880, 860, "Laos?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Laos?", com_mot="Comment!"),
        lignes=["If your country has no coastline... it disappears!", "Switzerland? Out! Austria? Out! Nepal? Out!",
                "Forty-four countries, gone! Is yours one of them?", "Bolivia looks safe. It even has a navy! But no coast. Out!",
                "Kazakhstan? The Caspian Sea doesn't count. Out!", "Jordan? Just sixteen miles of coast. It survives!",
                "Still on the map? Subscribe, then watch the full game below!", "Five countries gone. Only one of these survives.",
                "Hungary, Slovenia or Laos? Comment!"]),
    "roblox": dict(
        cle="roblox", titre="IF ROBLOX IS BANNED IN", mot="YOUR COUNTRY...", mot_cov="YOUR COUNTRY...", taille_mot=122, coul=(255, 90, 90),
        goutte=(226, 30, 40), reflet=(255, 150, 150), masque=lambda r, g, b: (r > 150) & (g < 110) & (b < 110), ouv="EG", longue=True, vide=(52, 58, 80),
        carte=True, compte_tout=True,
        noms=[("EG", "EGYPT? OUT!", "Egypt? Out!", (30, 27, 22)), ("OM", "OMAN? OUT!", "Oman? Out!", (56, 21, 16)),
              ("QA", "QATAR? OUT!", "Qatar? Out!", (51.2, 25.3, 6))],
        vague=("IS YOUR COUNTRY", "STILL HERE?"),
        pieges=[dict(code="ID", vue=(118, -2, 44), caps=("LOOKS SAFE?", "UNDER 16? BLOCKED!"), taille2=70, zoom="safe.", trouve="Blocked."),
                dict(code="VN", vue=(106, 16, 22), caps=("VIETNAM?", "UNDER 12? BLOCKED!"), taille2=70, zoom="Vietnam?", trouve="Blocked.")],
        tampon=("BLOCKED!", (226, 30, 40)), tampon_taille=92,
        survit=("KW", "KUWAIT?", "BANNED, THEN BACK!", "back."),
        quiz=dict(titre=("ONLY ONE", "IS BANNED"), rang=["EG", "OM", "QA", "ID", "VN"], barre=True, pil=("5 COUNTRIES GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("DZ", 200, 860, "Algeria,", "?"), ("MA", 540, 860, "Morocco", "?"), ("BR", 880, 860, "Brazil?", "?")],
                  taille=300, bulle=("WHICH ONE IS BANNED?", "COMMENT!"), bulle_mot="Brazil?", com_mot="Comment!"),
        lignes=["If Roblox is banned in your country... it disappears!", "Egypt? Out! Oman? Out! Qatar? Out!",
                "Is your country still here?", "Indonesia looks safe. But under sixteen? Blocked. Out!",
                "Vietnam? Under twelve? Blocked. Out!", "Kuwait? Banned, then back. It survives!",
                "Still on the map? Subscribe, then check all 195 countries below!", "Five countries gone. Only one of these is banned.",
                "Algeria, Morocco or Brazil? Comment!"]),
    "green": dict(
        cle="green", mot="GREEN...", mot_cov="GREEN...", coul=(80, 220, 110), goutte=(20, 140, 60), reflet=(150, 230, 170),
        masque=lambda r, g, b: (g > 100) & (r < 110) & (b < 130) & (g > r + 30), ouv="NG",
        noms=[("BR", "BRAZIL? OUT!", "Brazil? Out!", (-52, -12, 60)), ("MX", "MEXICO? OUT!", "Mexico? Out!", (-102, 23, 40)),
              ("IN", "INDIA? OUT!", "India? Out!", (79, 22, 40))],
        vague=("HALF THE WORLD,", "GONE!"),
        pieges=[dict(code="CY", zc=(1200, 1320), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="branches."),
                dict(code="GT", zc=(1200, 900), caps=("GUATEMALA?", "A GREEN WREATH"), zoom="Guatemala?", trouve="wreath.")],
        tampon=("GREEN!", (40, 160, 70)),
        survit=("US", "THE USA?", "ZERO GREEN", "Zero green."),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["BR", "MX", "IT", "IN", "NG"], barre=True, pil=("5 FLAGS GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("PT", 200, 860, "Portugal,", "?"), ("IE", 540, 860, "Ireland", "?"), ("AR", 880, 860, "Argentina?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Argentina?", com_mot="Comment!"),
        lignes=["If your flag has green... it disappears!", "Brazil? Out! Mexico? Out! India? Out!", "Half the world, gone!",
                "Cyprus looks safe. Zoom in... green olive branches. Out!", "Guatemala? A green wreath. Out!", "The USA? Zero green. It survives!",
                CTA_DIT, "Five flags gone. Only one of these survives.", "Portugal, Ireland or Argentina? Comment!"]),
    "cross": dict(
        cle="cross", mot="A CROSS...", mot_cov="A CROSS...", coul=(255, 222, 0), goutte=(226, 30, 40), reflet=(255, 150, 150),
        masque=lambda r, g, b: r >= 0, ouv="CH",
        noms=[("GB", "THE UK? OUT!", "UK? Out!", (-2, 54, 20)), ("CH", "SWITZERLAND? OUT!", "Switzerland? Out!", (8.3, 46.8, 18)),
              ("SE", "SWEDEN? OUT!", "Sweden? Out!", (16, 62, 30))],
        vague=("ONLY A FEW FLAGS...", "ALL GONE!"),
        pieges=[dict(code="AU", zc=(600, 450), caps=("LOOKS SAFE?", "ZOOM IN..."), zoom="Zoom in...", trouve="corner."),
                dict(code="TO", zc=(520, 450), caps=("TONGA?", "A TINY RED CROSS"), zoom="Tonga?", trouve="cross.")],
        tampon=("CROSS!", (226, 30, 40)),
        survit=("CA", "CANADA?", "ZERO CROSSES", "Zero crosses."),
        quiz=dict(titre=("ONLY ONE", "SURVIVES"), rang=["GB", "CH", "SE", "DK", "NO"], barre=True, pil=("5 FLAGS GONE", (226, 30, 40)), pil_mot="gone.",
                  cartes=[("GR", 200, 860, "Greece,", "?"), ("FI", 540, 860, "Finland", "?"), ("NL", 880, 860, "Netherlands?", "?")],
                  taille=300, bulle=("WHICH ONE SURVIVES?", "COMMENT!"), bulle_mot="Netherlands?", com_mot="Comment!"),
        lignes=["If your flag has a cross... it disappears!", "The UK? Out! Switzerland? Out! Sweden? Out!", "Only a few flags... all gone!",
                "Australia looks safe. Zoom in... crosses in the corner. Out!", "Tonga? A tiny red cross. Out!", "Canada? Zero crosses. It survives!",
                CTA_DIT, "Five flags gone. Only one of these survives.", "Greece, Finland or the Netherlands? Comment!"]),
}
CFG = VARIANTES[VAR]
BLEUS = set(DATA[CFG["cle"]])
EXCLUS = {"IR", "IQ", "SY", "AF", "RU", "BY", "UA", "KP", "CN", "TW", "CU", "VE", "IL", "PS", "RS", "XK", "TR", "PK"}


# ------------------------------------------------------------------ outils de dessin
def font(size):
    return ImageFont.truetype(FONT, size)


def texte(img, xy, txt, size, col, ep=14, rot=0, ombre=True):
    f = font(size)
    tmp = Image.new("RGBA", (int(ImageDraw.Draw(img).textlength(txt, font=f)) + ep * 4 + 40, size * 2 + ep * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    c = (tmp.width // 2, tmp.height // 2)
    if ombre:
        d.text((c[0] + 8, c[1] + 10), txt, font=f, fill=BLACK, anchor="mm", stroke_width=ep, stroke_fill=BLACK)
    d.text(c, txt, font=f, fill=col, anchor="mm", stroke_width=ep, stroke_fill=BLACK)
    tmp = tmp.crop(tmp.getbbox())
    if rot:
        tmp = tmp.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.paste(tmp, (int(xy[0] - tmp.width / 2), int(xy[1] - tmp.height / 2)), tmp)


def fond():
    """Plateau de jeu televise : rayons, trame comic, vignette."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H * 0.45
    r = np.hypot(x - cx, y - cy) / np.hypot(W, H)
    base = np.stack([18 + 50 * (1 - r), 48 + 110 * (1 - r), 150 + 90 * (1 - r)], -1)
    ang = np.arctan2(y - cy, x - cx)
    rays = (np.sin(ang * 12) > 0.5).astype(np.float32) * (0.18 + 0.4 * (1 - r))
    base = base + rays[..., None] * np.array([40, 90, 120])
    pas = 22
    gx, gy = (x % pas) - pas / 2, (y % pas) - pas / 2
    dots = (np.hypot(gx, gy) < 2.6 + 3 * r).astype(np.float32) * 0.16
    base = base * (1 - dots[..., None]) + np.array([5, 20, 90]) * dots[..., None]
    base *= (1 - 0.45 * np.clip(r * 1.6 - 0.35, 0, 1))[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")


def ombre_portee(sp, dx=12, dy=16, flou=10, a=130):
    sh = Image.new("RGBA", (sp.width + 80, sp.height + 80), (0, 0, 0, 0))
    m = sp.split()[3].point(lambda v: v * a // 255)
    sh.paste((0, 0, 0, 255), (40 + dx, 40 + dy), m)
    sh = sh.filter(ImageFilter.GaussianBlur(flou))
    sh.alpha_composite(sp, (40, 40))
    return sh


def colle(base, sp, cx, cy):
    base.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


def carte_drapeau(code, w, arrondi=34, cadre=16):
    fl = FD.flag_img(code, w).convert("RGBA")
    h = fl.height
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=arrondi, fill=255)
    fl.putalpha(m)
    b = cadre
    out = Image.new("RGBA", (w + 3 * b, h + 3 * b), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w + 3 * b - 1, h + 3 * b - 1), radius=arrondi + 16, fill=WHITE)
    d.rounded_rectangle((b * 0.5, b * 0.5, w + 2.5 * b, h + 2.5 * b), radius=arrondi + 10, fill=BLACK)
    out.alpha_composite(fl, (int(1.5 * b), int(1.5 * b)))
    return out


def tampon(txt, size, col=RED, rot=-12):
    f = font(size)
    tw = int(ImageDraw.Draw(Image.new("RGB", (9, 9))).textlength(txt, font=f))
    im = Image.new("RGBA", (tw + 110, size + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 6, im.height - 6), radius=26, fill=WHITE, outline=col, width=18)
    d.rounded_rectangle((26, 26, im.width - 26, im.height - 26), radius=16, outline=col, width=5)
    d.text((im.width / 2, im.height / 2 + 8), txt, font=f, fill=col, anchor="mm")
    return ombre_portee(im.rotate(rot, resample=Image.BICUBIC, expand=True), 8, 12, 8)


def pilule(img, cx, cy, txt, size, fg=WHITE, bg=RED):
    f = font(size)
    tw = ImageDraw.Draw(img).textlength(txt, font=f)
    d = ImageDraw.Draw(img)
    x0, x1 = cx - tw / 2 - 40, cx + tw / 2 + 40
    d.rounded_rectangle((x0 + 6, cy - size * 0.75 + 10, x1 + 6, cy + size * 0.75 + 10), radius=size, fill=(0, 0, 0, 140))
    d.rounded_rectangle((x0, cy - size * 0.75, x1, cy + size * 0.75), radius=size, fill=BLACK)
    d.rounded_rectangle((x0 + 8, cy - size * 0.75 + 8, x1 - 8, cy + size * 0.75 - 8), radius=size, fill=bg)
    d.text((cx, cy + 4), txt, font=f, fill=fg, anchor="mm", stroke_width=6, stroke_fill=BLACK)


def eclats(img, cx, cy, r, n, col=YEL):
    d = ImageDraw.Draw(img)
    for i in range(n):
        a = 2 * math.pi * i / n
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        x2, y2 = cx + (r + 60) * math.cos(a), cy + (r + 60) * math.sin(a)
        d.line((x1, y1, x2, y2), fill=BLACK, width=24)
        d.line((x1, y1, x2, y2), fill=col, width=12)


def grip(expr="smug", bouche=2, h=420):
    sp = S.grip_parle(expr, bouche, (int(h * 477 / 792), h)).convert("RGBA")
    return ombre_portee(sp, 10, 14, 10, 110)


def kik(expr="shocked", w=230):
    sp = L.K.kik_sprite(expr, (0.3, -0.5))
    sp = sp.crop(sp.getbbox())
    sp = sp.resize((w, round(w * sp.height / sp.width)), Image.LANCZOS).convert("RGBA")
    if os.environ.get("NOEL"):                    # temps des Fetes (jusqu'au 26 dec.) : Kik porte une tuque
        from noel import coiffe
        sp = coiffe(sp, w // 2, round(w * 0.15), round(w * 0.83), garde_centre=True)
    return ombre_portee(sp, 10, 14, 10, 110)


# ------------------------------------------------------------------ la carte ou chaque pays porte son drapeau
_PAYS = None


def pays():
    global _PAYS
    if _PAYS is None:
        _PAYS = FD.charge_carte()
    return _PAYS


def carte_region(lon0, lon1, lat0, lat1, w, h, sortis=(), flash=None, ss=2):
    """Carte equirectangulaire corrigee (cos lat) de la region, chaque pays rempli de son drapeau.
    sortis : pays elimines (noircis + X rouge) ; flash : pays en surbrillance."""
    latc = math.radians((lat0 + lat1) / 2)
    kx = math.cos(latc)
    sx = w * ss / ((lon1 - lon0) * kx)
    sy = h * ss / (lat1 - lat0)
    s = min(sx, sy)
    ox = (w * ss - (lon1 - lon0) * kx * s) / 2
    oy = (h * ss - (lat1 - lat0) * s) / 2

    def P(lo, la):
        return (ox + (lo - lon0) * kx * s, oy + (lat1 - la) * s)

    im = Image.new("RGBA", (w * ss, h * ss), (32, 96, 196, 255))
    # vagues legeres sur l'ocean
    d = ImageDraw.Draw(im)
    for yy in range(0, h * ss, 46 * ss):
        for xx in range(-40, w * ss, 120 * ss):
            d.arc((xx, yy, xx + 60 * ss, yy + 24 * ss), 200, 340, fill=(70, 140, 230, 255), width=3 * ss)
    croix = []
    for code, rings in pays().items():
        if code == "AQ":
            continue
        polys = []
        for ring in rings:
            lons = [p[0] for p in ring]
            if max(lons) - min(lons) > 180:
                ring = [(lo + 360 if lo < 0 else lo, la) for lo, la in ring]
            pts = [P(lo, la) for lo, la in ring]
            if len(pts) >= 3:
                polys.append(pts)
        if not polys:
            continue
        xs = [p[0] for pl in polys for p in pl]
        ys = [p[1] for pl in polys for p in pl]
        bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
        if bx1 < 0 or by1 < 0 or bx0 > w * ss or by0 > h * ss:
            continue
        mask = Image.new("L", im.size, 0)
        md = ImageDraw.Draw(mask)
        for pl in polys:
            md.polygon(pl, fill=255)
        bw, bh = max(2, int(bx1 - bx0) + 2), max(2, int(by1 - by0) + 2)
        if code in EXCLUS or code.startswith("??") or code not in DATA["pays"]:
            tex = Image.new("RGBA", (bw, bh), (150, 156, 170, 255))
        elif code in sortis:
            tex = Image.new("RGBA", (bw, bh), (34, 36, 46, 255))
        else:
            fw = max(bw, int(bh * 4 / 3)) + 4
            fl = FD.flag_img(code, max(8, fw)).convert("RGBA")
            tex = fl.crop(((fl.width - bw) // 2, (fl.height - bh) // 2, (fl.width - bw) // 2 + bw, (fl.height - bh) // 2 + bh))
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
        layer.paste(tex, (int(bx0), int(by0)))
        im.paste(layer, (0, 0), Image.composite(mask, Image.new("L", im.size, 0), mask))
        for pl in polys:
            d.line(pl + [pl[0]], fill=(10, 14, 30, 255), width=2 * ss)
        if code in sortis and code not in EXCLUS and (bx1 - bx0) * (by1 - by0) > (26 * ss) ** 2:
            croix.append(((bx0 + bx1) / 2, (by0 + by1) / 2, min(bx1 - bx0, by1 - by0)))
        if flash == code:
            for pl in polys:
                d.line(pl + [pl[0]], fill=YEL + (255,), width=7 * ss)
    for cx, cy, sz in croix:
        r = min(sz * 0.32, 40 * ss)
        for a, b in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
            d.line((cx + a[0] * r, cy + a[1] * r, cx + b[0] * r, cy + b[1] * r), fill=BLACK, width=int(r * 0.42))
            d.line((cx + a[0] * r, cy + a[1] * r, cx + b[0] * r, cy + b[1] * r), fill=RED, width=int(r * 0.26))
    im = im.resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=40, fill=255)
    im.putalpha(m)
    cadre = Image.new("RGBA", (w + 28, h + 28), (0, 0, 0, 0))
    ImageDraw.Draw(cadre).rounded_rectangle((0, 0, w + 27, h + 27), radius=52, fill=BLACK)
    cadre.alpha_composite(im, (14, 14))
    ImageDraw.Draw(cadre).rounded_rectangle((14, 14, w + 13, h + 13), radius=40, outline=WHITE, width=5)
    return ombre_portee(cadre, 12, 18, 12, 140), P


# ------------------------------------------------------------------ les 4 images de controle
def image0():
    """0 s : un gros drapeau tres bleu dont le bleu se vide et coule."""
    im = fond()
    code, w = "GR", 900
    fl = FD.flag_img(code, w).convert("RGBA")
    a = np.asarray(fl).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bleu = (b > 120) & (b - r > 60)
    hh, ww = bleu.shape
    yy, xx = np.mgrid[0:hh, 0:ww]
    niveau = hh * 0.42 + 26 * np.sin(xx / 70.0) + 14 * np.sin(xx / 23.0 + 1.3)
    vide = bleu & (yy < niveau)
    arr = np.asarray(fl).copy()
    arr[vide] = (228, 232, 240, 255)
    fl = Image.fromarray(arr)
    d = ImageDraw.Draw(fl)
    # surface du liquide : un liseré plus clair qui suit la vague
    for x in range(0, ww, 3):
        y = niveau[0, x]
        if bleu[min(hh - 1, int(y) + 8), x]:
            d.line((x, y, x + 3, y), fill=(90, 160, 240, 255), width=7)
    m = Image.new("L", fl.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, ww - 1, hh - 1), radius=34, fill=255)
    fl.putalpha(m)
    card = Image.new("RGBA", (ww + 48, hh + 48), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, ww + 47, hh + 47), radius=50, fill=WHITE)
    cd.rounded_rectangle((8, 8, ww + 39, hh + 39), radius=44, fill=BLACK)
    card.alpha_composite(fl, (24, 24))
    card = ombre_portee(card, 14, 20, 14, 150)
    cy = 900
    colle(im, card, W / 2, cy)
    # gouttes qui tombent sous le drapeau
    d = ImageDraw.Draw(im)
    bas = cy + hh / 2 + 24
    for x, l, y in ((240, 90, 30), (420, 140, 70), (610, 70, 20), (760, 120, 110), (880, 60, 40)):
        d.rounded_rectangle((x - 12, bas - 10, x + 12, bas + l), radius=12, fill=(13, 94, 175))
        d.ellipse((x - 20, bas + l + y, x + 20, bas + l + y + 52), fill=(13, 94, 175), outline=BLACK, width=5)
        d.ellipse((x - 8, bas + l + y + 10, x + 2, bas + l + y + 22), fill=(170, 210, 255))
    texte(im, (W / 2, 210), "IF YOUR FLAG HAS", 92, WHITE)
    texte(im, (W / 2, 345), "BLUE...", 190, (70, 150, 255), ep=18)
    pilule(im, W / 2, 1380, "IT DISAPPEARS!", 96)
    colle(im, grip("smug", 2, 430), 210, 1650)
    colle(im, kik("shocked", 250), 880, 1700)
    return im


def image_elimination():
    """~6 s : la camera sur l'Europe, chaque pays porte son drapeau, la France vient de tomber."""
    im = fond()
    deja = sorted(c for c in BLEUS if c not in ("FR",))[:0]
    europe = ["GB", "NL", "NO", "SE", "FI", "EE", "LU", "CZ", "SK", "SI", "HR", "BA", "ME", "RO", "MD", "GR", "IS", "LI", "SM",
              "FR"]
    hors = [c for c in BLEUS if c not in europe]
    sortis = set(europe) | set(hors[:4])
    n = len(sortis)
    carte, _ = carte_region(-14, 42, 34, 66, 980, 1000, sortis=sortis, flash="FR")
    colle(im, carte, W / 2, 960)
    pilule(im, W / 2, 175, f"OUT: {n}", 110)
    texte(im, (W / 2, 315), "FRANCE? OUT!", 104, WHITE)
    st = tampon("OUT!", 150)
    colle(im, st, 360, 1110)
    colle(im, kik("shocked", 250), 870, 1640)
    colle(im, grip("grumpy", 2, 400), 200, 1640)
    return im, n


def image_piege():
    """~12 s : l'Inde a l'air sans bleu... la loupe trouve la roue bleue."""
    im = fond()
    w = 860
    card = ombre_portee(carte_drapeau("IN", w), 14, 20, 14, 150)
    cy = 820
    colle(im, card, W / 2, cy)
    big = FD.flag_img("IN", 2400).convert("RGBA")
    # la roue au centre du drapeau, grossie
    R = 230
    zc = (1200, 900)
    zoom = big.crop((zc[0] - 330, zc[1] - 330, zc[0] + 330, zc[1] + 330)).resize((2 * R, 2 * R), Image.LANCZOS)
    m = Image.new("L", zoom.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
    lens = Image.new("RGBA", (2 * R + 60, 2 * R + 60), (0, 0, 0, 0))
    lens.paste(zoom, (30, 30), m)
    ld = ImageDraw.Draw(lens)
    ld.ellipse((14, 14, 2 * R + 46, 2 * R + 46), outline=BLACK, width=30)
    ld.ellipse((20, 20, 2 * R + 40, 2 * R + 40), outline=(205, 210, 220), width=16)
    ld.arc((70, 70, 2 * R - 10, 2 * R - 10), 200, 250, fill=(255, 255, 255), width=14)
    lx, ly = 600, 1000
    # manche de la loupe
    d = ImageDraw.Draw(im)
    ang = math.radians(135)
    x1, y1 = lx + (R + 30) * math.cos(ang), ly + (R + 30) * math.sin(ang)
    x2, y2 = lx + (R + 230) * math.cos(ang), ly + (R + 230) * math.sin(ang)
    d.line((x1, y1, x2, y2), fill=BLACK, width=70)
    d.line((x1, y1, x2, y2), fill=(150, 80, 40), width=48)
    colle(im, ombre_portee(lens, 12, 18, 12, 140), lx, ly)
    # fleche vers le bleu
    texte(im, (W / 2, 200), "LOOKS SAFE?", 112, WHITE)
    texte(im, (W / 2, 330), "ZOOM IN...", 104, YEL)
    colle(im, tampon("BLUE!", 120, BLUE, 10), 870, 760)
    colle(im, grip("smug", 1, 430), 180, 1640)
    colle(im, kik("shocked", 230), 880, 1690)
    return im


def image_quiz():
    """Fin : quiz ferme. Champions du monde de foot : 3 survivent, 2 reveles, le 3e reste « ? »."""
    im = fond()
    texte(im, (W / 2, 170), "WORLD CUP", 120, YEL)
    texte(im, (W / 2, 300), "CHAMPIONS", 120, WHITE)
    pilule(im, W / 2, 440, "ONLY 3 SURVIVE", 70, fg=WHITE, bg=GREEN)
    # les eliminees, en petit, barrees
    elim = ["BR", "AR", "FR", "UY", "ES"]
    d = ImageDraw.Draw(im)
    for i, c in enumerate(elim):
        x = 135 + i * 202
        fl = FD.flag_img(c, 170).convert("RGBA")
        fl = Image.blend(fl, Image.new("RGBA", fl.size, (30, 30, 40, 255)), 0.55)
        cd = Image.new("RGBA", (fl.width + 16, fl.height + 16), BLACK)
        cd.paste(fl, (8, 8))
        colle(im, cd, x, 590)
        d.line((x - 70, 545, x + 70, 635), fill=BLACK, width=22)
        d.line((x - 70, 545, x + 70, 635), fill=RED, width=12)
    # les 3 cases
    cases = [("DE", 290, 880), ("IT", 790, 880), (None, 540, 1200)]
    for code, x, y in cases:
        if code:
            c = carte_drapeau(code, 380, 24, 12)
            colle(im, ombre_portee(c, 10, 14, 10, 130), x, y)
            colle(im, tampon("SAFE", 60, GREEN, 8), x + 120, y - 120)
        else:
            box = Image.new("RGBA", (420, 330), (0, 0, 0, 0))
            bd = ImageDraw.Draw(box)
            bd.rounded_rectangle((0, 0, 419, 329), radius=40, fill=WHITE)
            bd.rounded_rectangle((10, 10, 409, 319), radius=34, fill=BLACK)
            bd.rounded_rectangle((22, 22, 397, 307), radius=26, fill=(250, 200, 0))
            bd.text((210, 172), "?", font=font(230), fill=WHITE, anchor="mm", stroke_width=12, stroke_fill=BLACK)
            eclats(im, x, y, 230, 14)
            colle(im, ombre_portee(box, 12, 18, 12, 140), x, y)
    # bulle de Grip
    bx0, by0, bx1, by1 = 330, 1450, 1050, 1690
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((bx0 + 8, by0 + 12, bx1 + 8, by1 + 12), radius=50, fill=(0, 0, 0, 120))
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=50, fill=WHITE, outline=BLACK, width=10)
    d.polygon(((bx0 + 40, by1 - 70), (bx0 - 70, by1 + 40), (bx0 + 110, by1 - 20)), fill=WHITE, outline=BLACK)
    d.line(((bx0 + 40, by1 - 70), (bx0 - 70, by1 + 40), (bx0 + 110, by1 - 20)), fill=BLACK, width=10)
    d.rectangle((bx0 + 30, by1 - 80, bx0 + 120, by1 - 12), fill=WHITE)
    d.text(((bx0 + bx1) / 2, by0 + 80), "ONE IS MISSING.", font=font(70), fill=BLACK, anchor="mm")
    d.text(((bx0 + bx1) / 2, by0 + 170), "WHICH ONE? COMMENT!", font=font(64), fill=RED, anchor="mm")
    colle(im, grip("smug", 2, 420), 170, 1700)
    return im


# ================================================================== LE FILM (30 s)
import subprocess  # noqa: E402
import wave  # noqa: E402

import cv2  # noqa: E402

FPS, SR, TEMPO = 30, 44100, 1.18
VOIX = os.environ.get("VOIX_DIR") or os.path.join(HERE, f"voix_v3_{VAR}")
LIGNES = CFG["lignes"]
GAP, DECOMPTE = 0.10, 2.1
ORDRE = [0, 1, 2, 3, 4, 6, 5, 7, 8]           # l'appel a suivre / s'abonner tombe au milieu de la video
PX, PY, PW, PH = 540, 960, 980, 1000          # panneau de la carte


def frac(i, mot):
    """Moment (0..1) dans la ligne i juste apres le mot donne, estime par la position des lettres."""
    t = LIGNES[i]
    return (t.index(mot) + len(mot)) / len(t)


def voix_brute():
    pistes = []
    for i in range(9):
        af = f"atempo={TEMPO}"
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOIX}/l{i + 1}.mp3", "-af", af, "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        pistes.append(np.frombuffer(raw, dtype=np.float32))
    return pistes


# ------------------------------------------------------------------ la grande carte du monde (une seule fois)
GX0, GLAT1, KX, KY, PAD = -170.0, 84.0, 20.0, 24.0, 600
OCEAN = (32, 96, 196)


def gproj(lo, la):
    if lo < GX0:
        lo += 360
    return ((lo - GX0) * KX, PAD + (GLAT1 - la) * KY)


class Monde:
    def __init__(self):
        Wc, Hc = int(360 * KX), int(PAD * 2 + 142 * KY)
        im = Image.new("RGB", (Wc, Hc), OCEAN)
        d = ImageDraw.Draw(im)
        for yy in range(0, Hc, 60):
            for xx in range((yy // 60) % 2 * 70, Wc, 140):
                d.arc((xx, yy, xx + 70, yy + 26), 200, 340, fill=(70, 140, 230), width=4)
        self.zones = {}
        for code, rings in pays().items():
            if code == "AQ":
                continue
            grise = code in EXCLUS or code.startswith("??") or code not in DATA["pays"]
            parts = []
            for ring in rings:
                lons = [p[0] for p in ring]
                if max(lons) - min(lons) > 180:
                    ring = [(lo + 360 if lo < 0 else lo, la) for lo, la in ring]
                pts = [gproj(lo, la) for lo, la in ring]
                if len(pts) < 3:
                    continue
                if max(p[0] for p in pts) - min(p[0] for p in pts) > 180 * KX:
                    pts = [(x + 360 * KX if x < 180 * KX else x, y) for x, y in pts]
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 2, int(max(ys)) + 2
                if x0 >= Wc:
                    continue
                if x1 > Wc:
                    pts = [(min(x, Wc - 1), y) for x, y in pts]
                    xs = [p[0] for p in pts]
                    x1 = Wc
                m = Image.new("L", (x1 - x0, y1 - y0), 0)
                ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pts], fill=255)
                if grise:
                    tex = Image.new("RGB", m.size, (150, 156, 170))
                else:
                    bw, bh = m.size
                    fw = max(bw, int(bh * 4 / 3)) + 4
                    fl = FD.flag_img(code, max(8, fw))
                    ox, oy = (fl.width - bw) // 2, (fl.height - bh) // 2
                    tex = fl.crop((ox, oy, ox + bw, oy + bh))
                im.paste(tex, (x0, y0), m)
                d.line(pts + [pts[0]], fill=(10, 14, 30), width=3)
                parts.append((x0, y0, np.asarray(m) > 127, pts, (x1 - x0) * (y1 - y0)))
            if parts:
                self.zones[code] = parts
        self.base = np.asarray(im).copy()
        self.reset()

    def reset(self):
        self.img = self.base.copy()
        self.sortis = []

    def centre(self, code):
        x0, y0, m, pts, a = max(self.zones[code], key=lambda z: z[4])
        return x0 + m.shape[1] / 2, y0 + m.shape[0] / 2

    def sort(self, code):
        if code in self.sortis or code not in self.zones:
            if code not in self.sortis:
                self.sortis.append(code)
            return
        self.sortis.append(code)
        if code in EXCLUS:
            return
        for x0, y0, m, pts, a in self.zones[code]:
            sub = self.img[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
            sub[m] = (34, 36, 46)
            cv2.polylines(self.img, [np.int32(pts)], True, (10, 14, 30), 3, cv2.LINE_AA)
        x0, y0, m, pts, a = max(self.zones[code], key=lambda z: z[4])
        cx, cy = x0 + m.shape[1] / 2, y0 + m.shape[0] / 2
        r = max(6, min(m.shape) * 0.28)
        for a_, b_ in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
            p1 = (int(cx + a_[0] * r), int(cy + a_[1] * r))
            p2 = (int(cx + b_[0] * r), int(cy + b_[1] * r))
            cv2.line(self.img, p1, p2, (12, 12, 20), max(3, int(r * 0.42)), cv2.LINE_AA)
            cv2.line(self.img, p1, p2, RED, max(2, int(r * 0.26)), cv2.LINE_AA)

    def vue(self, cx, cy, vw):
        """Ce que voit la camera (centre et largeur en pixels de la grande carte), a la taille du panneau."""
        vh = vw * PH / PW
        x0, y0 = int(cx - vw / 2), int(cy - vh / 2)
        x1, y1 = int(x0 + vw), int(y0 + vh)
        Hc, Wc = self.img.shape[:2]
        cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(Wc, x1), min(Hc, y1)
        crop = self.img[cy0:cy1, cx0:cx1]
        crop = cv2.copyMakeBorder(crop, cy0 - y0, y1 - cy1, cx0 - x0, x1 - cx1, cv2.BORDER_CONSTANT, value=OCEAN)
        inter = cv2.INTER_AREA if vw > PW * 1.3 else cv2.INTER_LINEAR
        return cv2.resize(crop, (PW, PH), interpolation=inter)


def cam_lon(lon, lat, larg):
    x, y = gproj(lon, lat)
    return x, y, larg * KX


# ------------------------------------------------------------------ petits caches
_tx = {}


def txt_sprite(t, size, col, ep=14):
    k = (t, size, col, ep)
    if k not in _tx:
        f = font(size)
        tw = int(ImageDraw.Draw(Image.new("RGB", (9, 9))).textlength(t, font=f))
        tmp = Image.new("RGBA", (tw + ep * 4 + 40, size * 2 + ep * 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(tmp)
        c = (tmp.width // 2, tmp.height // 2)
        d.text((c[0] + 8, c[1] + 10), t, font=f, fill=BLACK, anchor="mm", stroke_width=ep, stroke_fill=BLACK)
        d.text(c, t, font=f, fill=col, anchor="mm", stroke_width=ep, stroke_fill=BLACK)
        _tx[k] = tmp.crop(tmp.getbbox())
    return _tx[k]


def colle_sc(base, sp, cx, cy, sc=1.0, rot=0):
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(sc - 1) > 0.01:
        sp = sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.BILINEAR)
    base.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


def pop(u):
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return 1 + 0.35 * math.sin(u * math.pi) * (1 - u) + (u - 1) * 0 if u > 0.35 else u / 0.35 * 1.25


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def pilule_sp(t, size, fg=WHITE, bg=RED):
    k = ("pil", t, size, fg, bg)
    if k not in _tx:
        f = font(size)
        tw = ImageDraw.Draw(Image.new("RGB", (9, 9))).textlength(t, font=f)
        w, h = int(tw + 100), int(size * 1.5 + 20)
        im = Image.new("RGBA", (w + 12, h + 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((8, 12, w + 8, h + 10), radius=h // 2, fill=(0, 0, 0, 140))
        d.rounded_rectangle((0, 0, w, h), radius=h // 2, fill=BLACK)
        d.rounded_rectangle((8, 8, w - 8, h - 8), radius=h // 2 - 8, fill=bg)
        d.text((w / 2, h / 2 + 4), t, font=f, fill=fg, anchor="mm", stroke_width=6, stroke_fill=BLACK)
        _tx[k] = im
    return _tx[k]


# ------------------------------------------------------------------ le plan
def plan():
    pistes = voix_brute()
    durs = [len(p) / SR for p in pistes]
    t0, t = [0.0] * 9, 0.15
    tenue = {3: 0.4, 4: 0.45, 5: 0.3, 6: 1.1}          # on laisse le tampon OUT! / SURVIVES! respirer avant la scene suivante
    for i in ORDRE:
        t0[i] = t
        t += durs[i] + GAP + tenue.get(i, 0.0)
    fin_voix = t
    total = fin_voix + DECOMPTE + 0.5
    T = lambda i, f: t0[i] + durs[i] * f  # noqa: E731
    ev = dict(
        n0=T(1, frac(1, CFG["noms"][0][2])) - 0.15, n1=T(1, frac(1, CFG["noms"][1][2])) - 0.15, n2=T(1, frac(1, CFG["noms"][2][2])) - 0.1,
        rafale=(t0[2] - 0.05, T(2, 0.85)),
        in_zoom=T(3, frac(3, CFG["pieges"][0]["zoom"])) - 0.25, in_bleu=T(3, frac(3, CFG["pieges"][0]["trouve"])) - 0.2, in_out=T(3, 0.9),
        pt_zoom=T(4, frac(4, CFG["pieges"][1]["zoom"])), pt_bleu=T(4, frac(4, CFG["pieges"][1]["trouve"])) - 0.15, pt_out=T(4, 0.88),
        ca_ok=T(5, frac(5, "It survives!")) - 0.35, abonne=T(6, frac(6, "map?")) + 0.05, fin_voix=fin_voix)
    for k, (c, x, y, mot, stp) in enumerate(CFG["quiz"]["cartes"]):
        ev[f"q{k}"] = T(8, frac(8, mot)) - 0.1
    # ordre de la rafale : tous les drapeaux bleus sauf les 3 nommes et les 2 pieges, d'ouest en est
    return pistes, durs, t0, total, ev


def lv(i, t, t0, durs):
    return t0[i] - 0.2 <= t < (t0[i + 1] - 0.2 if i < 8 else 1e9)


def scene_de(t, t0):
    k = 0
    for i in ORDRE:
        if t >= t0[i] - 0.2:
            k = i
    return k


def rend(stills_t=None, out="/tmp/w/v2/flag_v2_blue.mp4", cta="SUBSCRIBE"):
    pistes, durs, t0, total, ev = plan()
    voix = np.zeros(int((total + 1) * SR), dtype=np.float32)
    for p, s0 in zip(pistes, t0):
        a = int(s0 * SR)
        voix[a:a + len(p)] += p
    hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(voix[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(int(total * FPS) + 2)])

    monde = Monde()
    NOMS = [n[0] for n in CFG["noms"]]
    P0, P1 = CFG["pieges"][0]["code"], CFG["pieges"][1]["code"]
    SV = CFG["survit"][0]
    ordre = [c for c in DATA[CFG["cle"]] if c not in NOMS + [P0, P1]]
    ordre.sort(key=lambda c: monde.centre(c)[0] if c in monde.zones else 0)
    bg = fond()
    grips = {(e, b): grip(e, b, 400) for e in ("smug", "grumpy", "panicked") for b in (0, 1, 2)}
    kiks = {e: kik(e, 230) for e in ("shocked", "cheer", "happy", "determined")}
    st_out = tampon("OUT!", 150)
    st_blue = tampon(CFG["tampon"][0], CFG.get("tampon_taille", 120), CFG["tampon"][1], 10)   # mots longs : tampon_taille plus petit
    st_safe = tampon("SURVIVES!", 110, GREEN, 8)
    cards = {c: ombre_portee(carte_drapeau(c, 860), 14, 20, 14, 150) for c in (P0, P1, SV)}
    if CFG.get("carte"):                          # regle de geographie : le piege se montre sur la carte, pas sur le drapeau
        for pg_ in CFG["pieges"]:
            cx_, cy_, vw_ = cam_lon(*pg_["vue"])
            v_ = Image.fromarray(monde.vue(cx_, cy_, vw_)).convert("RGBA").crop((0, 110, PW, 110 + 780)).resize((860, 684), Image.LANCZOS)
            m_ = Image.new("L", v_.size, 0)
            ImageDraw.Draw(m_).rounded_rectangle((0, 0, v_.width - 1, v_.height - 1), radius=34, fill=255)
            c_ = Image.new("RGBA", (v_.width + 48, v_.height + 48), (0, 0, 0, 0))
            ImageDraw.Draw(c_).rounded_rectangle((0, 0, c_.width - 1, c_.height - 1), radius=50, fill=WHITE)
            ImageDraw.Draw(c_).rounded_rectangle((8, 8, c_.width - 9, c_.height - 9), radius=44, fill=BLACK)
            c_.paste(v_, (24, 24), m_)
            cards[pg_["code"]] = ombre_portee(c_, 14, 20, 14, 150)
    bigs = {c: FD.flag_img(c, 2400).convert("RGBA") for c in (P0, P1)}
    gr = FD.flag_img(CFG["ouv"], 900).convert("RGBA")
    gra = np.asarray(gr).astype(np.int16)
    gbleu = CFG["masque"](gra[..., 0], gra[..., 1], gra[..., 2])
    hh, ww = gbleu.shape
    yy, xx = np.mgrid[0:hh, 0:ww]
    vague = 26 * np.sin(xx / 70.0) + 14 * np.sin(xx / 23.0 + 1.3)
    rng = np.random.default_rng(7)
    confettis = [(rng.uniform(80, 1000), rng.uniform(-400, 0), rng.uniform(250, 520), rng.uniform(0, 6.28),
                  [(255, 70, 70), (255, 220, 0), (70, 200, 255), (90, 220, 120), (255, 255, 255)][i % 5]) for i in range(70)]
    Q = CFG["quiz"]
    elim_q = Q["rang"]
    qflags = {c: FD.flag_img(c, 170).convert("RGBA") for c in elim_q}
    qcards = {c[0]: ombre_portee(carte_drapeau(c[0], Q.get("taille", 380), 24, 12), 10, 14, 10, 130) for c in Q["cartes"]}
    qst = {"SAFE": tampon("SAFE", 60, GREEN, 8), "OUT!": tampon("OUT!", 70), "?": tampon("?", 70, (255, 170, 0), 8)}
    km = L.K.kik_sprite("happy", (0.3, -0.5))
    km = km.crop(km.getbbox())
    kik_mini = km.resize((54, round(54 * km.height / km.width)), Image.LANCZOS).convert("RGBA")
    etiquette = pilule_sp("QUIZ AT THE END", 50, WHITE, (255, 170, 0))

    # trajectoire de la camera sur la grande carte : (temps, lon, lat, largeur en degres)
    (a0, b0, w0), (a1, b1, w1), (a2, b2, w2) = [n[3] for n in CFG["noms"]]
    cles = [(t0[1] - 0.25, a0, b0, w0 * 1.12), (ev["n0"] + 0.35, a0, b0, w0), (ev["n0"] + 0.7, a1, b1, w1 * 1.1), (ev["n1"] + 0.3, a1, b1, w1),
            (ev["n1"] + 0.65, a2, b2, w2 * 1.1), (ev["n2"] + 0.25, a2, b2, w2), (ev["rafale"][0] + 0.5, 15, 12, 205),
            (t0[3] - 0.2, 15, 12, 215)]

    def camera(t):
        if t <= cles[0][0]:
            k = cles[0]
            return cam_lon(k[1], k[2], k[3])
        for a, b in zip(cles, cles[1:]):
            if t < b[0]:
                u = ease((t - a[0]) / (b[0] - a[0]))
                return cam_lon(a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, a[3] * (b[3] / a[3]) ** u)
        k = cles[-1]
        return cam_lon(k[1], k[2], k[3])

    def compteur(t):
        n = 0
        for c in ("n0", "n1", "n2"):
            n += t >= ev[c]
        r0, r1 = ev["rafale"]
        if CFG.get("compte_tout"):                # le chiffre dit a voix haute inclut deja les 2 pieges
            return n + int((len(ordre) + 2) * max(0.0, min(1.0, (t - r0) / (r1 - r0))))
        n += int(len(ordre) * max(0.0, min(1.0, (t - r0) / (r1 - r0))))
        n += t >= ev["in_out"]
        n += t >= ev["pt_out"]
        return n

    def bouche(fi):
        v = rms[min(fi, len(rms) - 1)]
        return 2 if v > 0.09 else (1 if v > 0.025 else 0)

    def persos(im, t, fi, ge="smug", ke="shocked", saut=0.0):
        g = grips[(ge, bouche(fi))]
        colle_sc(im, g, 190, 1650 + 6 * math.sin(t * 5))
        ks = kiks[ke]
        colle_sc(im, ks, 880, 1700 - abs(math.sin(t * 9)) * 60 * saut)

    def texte_haut(im, t, lignes, y0=200, dy=125):
        """lignes = [(debut, texte, taille, couleur)] : chaque texte apparait avec un petit rebond."""
        for j, (a, tx, sz, col) in enumerate(lignes):
            if t >= a:
                sc = pop((t - a) * 5)
                colle_sc(im, txt_sprite(tx, sz, col), W / 2, y0 + j * dy, sc)

    def compteur_pil(im, t):
        n = compteur(t)
        colle_sc(im, pilule_sp(f"OUT: {n}", 96), W / 2, 150)

    def loupe(im, code, t, ta, zc, R=230, pos=(600, 980)):
        u = ease((t - ta) / 0.45)
        if u <= 0:
            return
        f = 1 + 1.6 * u
        src = bigs[code]
        half = int(330 / (1.3 * u + 0.4))
        zoom = src.crop((zc[0] - half, zc[1] - half, zc[0] + half, zc[1] + half)).resize((2 * R, 2 * R), Image.BILINEAR)
        m = Image.new("L", zoom.size, 0)
        ImageDraw.Draw(m).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
        lens = Image.new("RGBA", (2 * R + 60, 2 * R + 60), (0, 0, 0, 0))
        lens.paste(zoom, (30, 30), m)
        ld = ImageDraw.Draw(lens)
        ld.ellipse((14, 14, 2 * R + 46, 2 * R + 46), outline=BLACK, width=30)
        ld.ellipse((20, 20, 2 * R + 40, 2 * R + 40), outline=(205, 210, 220), width=16)
        ld.arc((70, 70, 2 * R - 10, 2 * R - 10), 200, 250, fill=(255, 255, 255), width=14)
        lx, ly = pos[0] + (1 - u) * 300, pos[1] + (1 - u) * 400
        d = ImageDraw.Draw(im)
        ang = math.radians(135)
        x1, y1 = lx + (R + 30) * math.cos(ang), ly + (R + 30) * math.sin(ang)
        x2, y2 = lx + (R + 230) * math.cos(ang), ly + (R + 230) * math.sin(ang)
        d.line((x1, y1, x2, y2), fill=BLACK, width=70)
        d.line((x1, y1, x2, y2), fill=(150, 80, 40), width=48)
        colle_sc(im, lens, lx, ly, 0.6 + 0.4 * u)

    etat_rafale = [0]

    def image(fi):
        t = fi / FPS
        s = scene_de(t, t0)
        im = bg.copy()
        # ---------------------------------------------------------- 0 : l'accroche
        if s == 0:
            niveau = hh * min(1.05, 0.08 + t / durs[0] * 1.0) + vague
            arr = np.asarray(gr).copy()
            vide = gbleu & (yy < niveau)
            arr[vide] = CFG.get("vide", (228, 232, 240)) + (255,)
            fl = Image.fromarray(arr)
            m = Image.new("L", fl.size, 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, ww - 1, hh - 1), radius=34, fill=255)
            fl.putalpha(m)
            card = Image.new("RGBA", (ww + 48, hh + 48), (0, 0, 0, 0))
            cd = ImageDraw.Draw(card)
            cd.rounded_rectangle((0, 0, ww + 47, hh + 47), radius=50, fill=WHITE)
            cd.rounded_rectangle((8, 8, ww + 39, hh + 39), radius=44, fill=BLACK)
            card.alpha_composite(fl, (24, 24))
            sc = 1.0 + 0.05 * t / durs[0]
            colle_sc(im, card, W / 2, 900, sc)
            d = ImageDraw.Draw(im)
            bas = 900 + (hh + 48) * sc / 2
            for j, (x, v0) in enumerate(((240, 0.0), (420, 0.3), (610, 0.15), (760, 0.5), (880, 0.25))):
                ph = (t * 1.6 + v0) % 1.0
                y = bas + 10 + ph * 480
                d.ellipse((x - 20, y, x + 20, y + 52), fill=CFG["goutte"], outline=BLACK, width=5)
                d.ellipse((x - 8, y + 10, x + 2, y + 22), fill=CFG["reflet"])
            colle_sc(im, txt_sprite(CFG.get("titre", "IF YOUR FLAG HAS"), 92, WHITE), W / 2, 210)
            colle_sc(im, txt_sprite(CFG["mot"], CFG.get("taille_mot") or (190 if len(CFG["mot"]) < 8 else 160), CFG["coul"], 18), W / 2, 345, 1 + 0.06 * math.sin(t * 8))
            a = t0[0] + durs[0] * frac(0, "...")
            if t >= a:
                colle_sc(im, pilule_sp("IT DISAPPEARS!", 96), W / 2, 1380, pop((t - a) * 5))
            persos(im, t, fi, "smug", "shocked")
        # ---------------------------------------------------------- 1-2 : la carte qui se vide
        elif s in (1, 2):
            for code, k in zip(NOMS, ("n0", "n1", "n2")):
                if t >= ev[k] and code not in monde.sortis:
                    monde.sort(code)
            r0, r1 = ev["rafale"]
            k = int(len(ordre) * max(0.0, min(1.0, (t - r0) / (r1 - r0))))
            while etat_rafale[0] < k:
                monde.sort(ordre[etat_rafale[0]])
                etat_rafale[0] += 1
            cx, cy, vw = camera(t)
            vue = monde.vue(cx, cy, vw)
            pan = Image.fromarray(vue).convert("RGBA")
            m = Image.new("L", (PW, PH), 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, PW - 1, PH - 1), radius=40, fill=255)
            pan.putalpha(m)
            cadre = Image.new("RGBA", (PW + 28, PH + 28), (0, 0, 0, 0))
            ImageDraw.Draw(cadre).rounded_rectangle((0, 0, PW + 27, PH + 27), radius=52, fill=BLACK)
            cadre.alpha_composite(pan, (14, 14))
            ImageDraw.Draw(cadre).rounded_rectangle((14, 14, PW + 13, PH + 13), radius=40, outline=WHITE, width=5)
            colle_sc(im, cadre, PX, PY + 20)
            # tampon OUT! sur le dernier pays nomme
            for code, k in zip(NOMS, ("n0", "n1", "n2")):
                if ev[k] <= t < ev[k] + 0.9:
                    gx, gy = monde.centre(code)
                    px = PX - PW / 2 + (gx - (cx - vw / 2)) / vw * PW
                    py = PY + 20 - PH / 2 + (gy - (cy - vw * PH / PW / 2)) / (vw * PH / PW) * PH
                    colle_sc(im, st_out, px, py, pop((t - ev[k]) * 4))
            compteur_pil(im, t)
            if s == 1:
                kk = 0 if t < ev["n0"] + 0.25 else (1 if t < ev["n1"] + 0.25 else 2)
                cap = CFG["noms"][kk][1]
                a = t0[1] if kk == 0 else ev[f"n{kk - 1}"] + 0.25
                colle_sc(im, txt_sprite(cap, 104 if len(cap) < 15 else 88, WHITE), W / 2, 315, pop((t - a) * 5))
            else:
                a = t0[2]
                colle_sc(im, txt_sprite(CFG["vague"][0], 100, YEL), W / 2, 300, pop((t - a) * 5))
                if t > a + durs[2] * 0.5:
                    colle_sc(im, txt_sprite(CFG["vague"][1], 80, WHITE), W / 2, 395, pop((t - a - durs[2] * 0.5) * 5))
            dern = max([ev[k] for k in ("n0", "n1", "n2") if ev[k] <= t] + [-9])
            persos(im, t, fi, "grumpy", "shocked", saut=1.0 if t - dern < 0.4 or s == 2 else 0.0)
        # ---------------------------------------------------------- 3-4 : les pieges
        elif s in (3, 4):
            code = P0 if s == 3 else P1
            a = t0[s] - 0.2
            entree = ease((t - a) / 0.3)
            colle_sc(im, cards[code], W / 2 + (1 - entree) * 1100, 820)
            if s == 3:
                pg = CFG["pieges"][0]
                zc, tz, tb, to = pg.get("zc"), ev["in_zoom"], ev["in_bleu"], ev["in_out"]
                caps = [(a, pg["caps"][0], 112, WHITE), (tz, pg["caps"][1], 104, YEL)]
            else:
                pg = CFG["pieges"][1]
                zc, tz, tb, to = pg.get("zc"), ev["pt_zoom"], ev["pt_bleu"], ev["pt_out"]
                caps = [(a, pg["caps"][0], 112 if len(pg["caps"][0]) < 12 else 96, WHITE), (tz, pg["caps"][1], pg.get("taille2", 84), YEL)]
            if zc:
                loupe(im, code, t, tz, zc)
            if t >= tb:
                colle_sc(im, st_blue, 860, 740, pop((t - tb) * 4))
            if t >= to:
                d = ImageDraw.Draw(im)
                colle_sc(im, st_out, W / 2, 1180, pop((t - to) * 4))
            texte_haut(im, t, caps, 300, 115)
            compteur_pil(im, t)
            persos(im, t, fi, "smug", "shocked", saut=1.0 if t >= to else 0.0)
        # ---------------------------------------------------------- 5 : le survivant
        elif s == 5:
            a = t0[5] - 0.2
            entree = ease((t - a) / 0.3)
            ok = t >= ev["ca_ok"]
            if ok:
                u = t - ev["ca_ok"]
                lueur = Image.new("RGBA", (1100, 900), (0, 0, 0, 0))
                ImageDraw.Draw(lueur).ellipse((60, 60, 1040, 840), fill=(255, 240, 120, int(150 + 60 * math.sin(u * 10))))
                lueur = lueur.filter(ImageFilter.GaussianBlur(60))
                colle_sc(im, lueur, W / 2, 820)
                eclats(im, W / 2, 820, 520, 18)
            colle_sc(im, cards[SV], W / 2 + (1 - entree) * 1100, 820, 1 + (0.04 * math.sin((t - ev["ca_ok"]) * 9) if ok else 0))
            texte_haut(im, t, [(a, CFG["survit"][1], 120 if len(CFG["survit"][1]) < 10 else 100, WHITE),
                               (t0[5] + durs[5] * frac(5, CFG["survit"][3]), CFG["survit"][2], 100 if len(CFG["survit"][2]) < 15 else 84, YEL)], 300, 125)
            if ok:
                colle_sc(im, st_safe, W / 2, 1230, pop((t - ev["ca_ok"]) * 4))
                d = ImageDraw.Draw(im)
                for x, y0, v, ph, col in confettis:
                    y = y0 + v * (t - ev["ca_ok"])
                    if 0 < y < H:
                        xx_ = x + 30 * math.sin(ph + t * 4)
                        d.rectangle((xx_ - 9, y - 5, xx_ + 9, y + 5), fill=col)
            compteur_pil(im, t)
            persos(im, t, fi, "smug", "cheer" if ok else "shocked", saut=1.4 if ok else 0.0)
        # ---------------------------------------------------------- 6 : l'abonnement
        elif s == 6:
            a = t0[6] - 0.2
            for c in (P0, P1):                    # les 2 pieges sont tombes : ils s'eteignent aussi sur la carte
                if c not in monde.sortis:
                    monde.sort(c)
            colle_sc(im, txt_sprite("STILL ON", 120, WHITE), W / 2, 230, pop((t - a) * 5))
            colle_sc(im, txt_sprite("THE MAP?", 120, YEL), W / 2, 370, pop((t - a - 0.15) * 5))
            cx, cy, vw = cam_lon(15, 12, 215)
            vue = monde.vue(cx, cy, vw)[260:740]
            pan = Image.fromarray(vue).convert("RGBA")
            m = Image.new("L", pan.size, 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, pan.width - 1, pan.height - 1), radius=36, fill=255)
            pan.putalpha(m)
            cadre = Image.new("RGBA", (pan.width + 24, pan.height + 24), (0, 0, 0, 0))
            ImageDraw.Draw(cadre).rounded_rectangle((0, 0, pan.width + 23, pan.height + 23), radius=46, fill=BLACK)
            cadre.alpha_composite(pan, (12, 12))
            colle_sc(im, ombre_portee(cadre, 12, 16, 10, 130), W / 2, 760, min(1.0, ease((t - a) / 0.35) * 0.3 + 0.7))
            if t >= ev["abonne"]:
                u = t - ev["abonne"]
                sc = pop(u * 4) * (1 - 0.06 * (0.5 + 0.5 * math.sin(u * 14)))
                colle_sc(im, pilule_sp(cta, 130), W / 2, 1220, sc)
                cloche = txt_sprite("DING!", 70, YEL)
                colle_sc(im, cloche, W / 2 + 330, 1080, pop((u - 0.25) * 5), rot=int(12 * math.sin(u * 20)))
            persos(im, t, fi, "smug", "happy", saut=0.6)
            tl = t0[6] + durs[6] * frac(6, "then") if CFG.get("longue") else 1e9      # Grip envoie vers la longue reliee sous le Short
            if t >= tl:
                colle_sc(im, pilule_sp("FULL GAME BELOW", 74, WHITE, (30, 110, 220)), W / 2 + 40, 1395 + 8 * math.sin(t * 9), pop((t - tl) * 5))
            if ev["abonne"] + 0.2 <= t < (tl if CFG.get("longue") else 1e9):
                main = txt_sprite("TAP!", 64, WHITE, 10)
                colle_sc(im, main, W / 2 + 250, 1330 + 14 * math.sin(t * 16))
        # ---------------------------------------------------------- 7-8 : le quiz ferme
        else:
            a = t0[7] - 0.2
            tq1, tq2 = Q.get("titre", ("WORLD CUP", "CHAMPIONS"))
            colle_sc(im, txt_sprite(tq1, 120, YEL), W / 2, 170, pop((t - a) * 5))
            colle_sc(im, txt_sprite(tq2, 120, WHITE), W / 2, 300, pop((t - a - 0.15) * 5))
            tb = t0[7] + durs[7] * frac(7, Q["pil_mot"]) - 0.5
            if t >= tb:
                colle_sc(im, pilule_sp(Q["pil"][0], 70, WHITE, Q["pil"][1]), W / 2, 440, pop((t - tb) * 5))
            d = ImageDraw.Draw(im)
            for i, c in enumerate(elim_q):
                ta = a + 0.3 + i * 0.22
                if t < ta:
                    continue
                x = 135 + i * 202
                fl = qflags[c]
                barre = Q["barre"] and t >= ta + 0.15
                if barre:
                    fl = Image.blend(fl, Image.new("RGBA", fl.size, (30, 30, 40, 255)), 0.55)
                cd = Image.new("RGBA", (fl.width + 16, fl.height + 16), BLACK)
                cd.paste(fl, (8, 8))
                colle_sc(im, cd, x, 590, pop((t - ta) * 6))
                if barre:
                    d.line((x - 70, 545, x + 70, 635), fill=BLACK, width=22)
                    d.line((x - 70, 545, x + 70, 635), fill=RED, width=12)
            for k, (code, x, y, mot, stp) in enumerate(Q["cartes"]):
                if t >= ev[f"q{k}"]:
                    colle_sc(im, qcards[code], x, y, pop((t - ev[f"q{k}"]) * 5))
                    colle_sc(im, qst[stp], x + 120, y - 120, pop((t - ev[f"q{k}"] - 0.15) * 5))
            tq = t0[8] + durs[8] * frac(8, Q["bulle_mot"]) - 0.4
            if t >= tq:
                box = Image.new("RGBA", (420, 330), (0, 0, 0, 0))
                bd = ImageDraw.Draw(box)
                bd.rounded_rectangle((0, 0, 419, 329), radius=40, fill=WHITE)
                bd.rounded_rectangle((10, 10, 409, 319), radius=34, fill=BLACK)
                bd.rounded_rectangle((22, 22, 397, 307), radius=26, fill=(250, 200, 0))
                bd.text((210, 172), "?", font=font(230), fill=WHITE, anchor="mm", stroke_width=12, stroke_fill=BLACK)
                eclats(im, 540, 1200, 230 + 10 * math.sin(t * 8), 14)
                colle_sc(im, ombre_portee(box, 12, 18, 12, 140), 540, 1200, pop((t - tq) * 5) * (1 + 0.03 * math.sin(t * 10)))
                bx0, by0, bx1, by1 = 330, 1450, 1050, 1690
                d = ImageDraw.Draw(im)
                d.rounded_rectangle((bx0 + 8, by0 + 12, bx1 + 8, by1 + 12), radius=50, fill=(0, 0, 0, 120))
                d.rounded_rectangle((bx0, by0, bx1, by1), radius=50, fill=WHITE, outline=BLACK, width=10)
                d.polygon(((bx0 + 40, by1 - 70), (bx0 - 70, by1 + 40), (bx0 + 110, by1 - 20)), fill=WHITE)
                d.line(((bx0 + 40, by1 - 70), (bx0 - 70, by1 + 40), (bx0 + 110, by1 - 20)), fill=BLACK, width=10)
                d.text(((bx0 + bx1) / 2, by0 + 80), Q["bulle"][0], font=font(70), fill=BLACK, anchor="mm")
                if t >= t0[8] + durs[8] * frac(8, Q["com_mot"]) - 0.3:
                    d.text(((bx0 + bx1) / 2, by0 + 170), Q["bulle"][1], font=font(64), fill=RED, anchor="mm")
            fv = ev["fin_voix"]
            if fv <= t < fv + DECOMPTE:
                n = 3 - int((t - fv) / (DECOMPTE / 3))
                colle_sc(im, pilule_sp(str(n), 120, WHITE, RED), 910, 1230, pop(((t - fv) % (DECOMPTE / 3)) * 6))
            colle_sc(im, grips[("smug", bouche(fi))], 190, 1650 + 6 * math.sin(t * 5))
        # retention : une barre qui avance (Kik roule dessus) et l'etiquette « QUIZ AT THE END » jusqu'au quiz
        d = ImageDraw.Draw(im)
        u = min(1.0, t / ev["fin_voix"])
        d.rounded_rectangle((40, 1868, W - 40, 1896), radius=14, fill=(0, 0, 0, 160))
        d.rounded_rectangle((46, 1873, 46 + (W - 92) * u, 1891), radius=9, fill=YEL)
        colle_sc(im, kik_mini, 46 + (W - 92) * u, 1882)
        if 2.9 <= t < t0[7] - 0.2 and s not in (6,):
            colle_sc(im, etiquette, W / 2, 1560 + 6 * math.sin(t * 6), 1 + 0.04 * math.sin(t * 9))
        return im.convert("RGB")

    n = int(total * FPS)
    if stills_t is not None:
        for tt in stills_t:
            monde.reset()
            etat_rafale[0] = 0
            for fi in range(0, int(tt * FPS) + 1, 3):
                if scene_de(fi / FPS, t0) in (1, 2):
                    image(fi)
            image(int(tt * FPS)).save(f"{OUT}/st_{tt:05.2f}.jpg", quality=88)
        print("t0", [round(x, 2) for x in t0], "total", round(total, 2), {k: (round(v, 2) if isinstance(v, float) else v) for k, v in ev.items()})
        return

    # ---------------------------------------------------------- son : voix, bruitages, musique
    buf = voix[:int(total * SR)].copy() * 0.95

    def add(t, sig):
        a = int(t * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(sig)] += sig[:len(buf) - a]

    def ton(f, dd, amp, dec):
        tt = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)

    def whoosh(dd=0.35, amp=0.22):
        nn = int(dd * SR)
        bruit = np.random.default_rng(1).standard_normal(nn).astype(np.float32)
        env = np.sin(np.linspace(0, np.pi, nn)) ** 2
        k = 40
        lisse = np.convolve(bruit, np.ones(k) / k, mode="same")
        return (amp * 3 * lisse * env).astype(np.float32)

    def buzzer():
        tt = np.arange(int(0.32 * SR)) / SR
        sq = np.sign(np.sin(2 * np.pi * 110 * tt)) * 0.18 + np.sign(np.sin(2 * np.pi * 116 * tt)) * 0.12
        return (sq * np.exp(-3 * tt)).astype(np.float32)

    for tw in (0.0, t0[1] - 0.25, ev["n0"] + 0.35, ev["n1"] + 0.3, ev["n2"] + 0.25, t0[3] - 0.2, t0[4] - 0.2, t0[5] - 0.2,
               t0[6] - 0.2, t0[7] - 0.2):
        add(tw, whoosh())
    for k in ("n0", "n1", "n2", "in_out", "pt_out"):
        add(ev[k], buzzer())
    for k in ("in_bleu", "pt_bleu"):
        add(ev[k], ton(880, 0.25, 0.3, 10) + ton(1320, 0.25, 0.15, 10))
    r0, r1 = ev["rafale"]
    for j in range(36):
        add(r0 + (r1 - r0) * j / 36, ton(500 + 14 * j, 0.06, 0.22, 40))
    for j, f in enumerate((659, 784, 1047, 1319)):
        add(ev["ca_ok"] + j * 0.09, ton(f, 0.45, 0.3, 6))
    add(ev["abonne"], ton(1568, 0.5, 0.25, 7) + ton(2093, 0.5, 0.12, 7))
    for k in [f"q{j}" for j in range(len(Q["cartes"]))]:
        add(ev[k], ton(784, 0.2, 0.3, 14))
    for j in range(3):
        add(ev["fin_voix"] + j * DECOMPTE / 3, ton(1175 if j == 2 else 880, 0.22, 0.35, 12))
    sys.path.insert(0, os.path.join(ROOT, "archives-code/ff"))
    import flags_in_flag as F
    mus = (0.09 * F.parkour_music(total + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    buf = np.clip(buf, -0.97, 0.97)
    wavf = out + ".wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(n):
        pr.stdin.write(np.asarray(image(fi)).tobytes())
    pr.stdin.close()
    pr.wait()
    os.remove(wavf)
    print("ok", out, round(total, 2))


def couverture(out="/tmp/w/v2/Cover_Flag_V2_BLUE.jpg"):
    im = fond()
    gr = FD.flag_img("GR", 900).convert("RGBA")
    a = np.asarray(gr).astype(np.int16)
    bleu = (a[..., 2] > 120) & (a[..., 2] - a[..., 0] > 60)
    hh, ww = bleu.shape
    yy, xx = np.mgrid[0:hh, 0:ww]
    niveau = hh * 0.5 + 26 * np.sin(xx / 70.0) + 14 * np.sin(xx / 23.0 + 1.3)
    arr = np.asarray(gr).copy()
    arr[bleu & (yy < niveau)] = (228, 232, 240, 255)
    fl = Image.fromarray(arr)
    m = Image.new("L", fl.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, ww - 1, hh - 1), radius=34, fill=255)
    fl.putalpha(m)
    card = Image.new("RGBA", (ww + 48, hh + 48), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, ww + 47, hh + 47), radius=50, fill=WHITE)
    cd.rounded_rectangle((8, 8, ww + 39, hh + 39), radius=44, fill=BLACK)
    card.alpha_composite(fl, (24, 24))
    colle(im, ombre_portee(card, 14, 20, 14, 150), W / 2, 1040)
    d = ImageDraw.Draw(im)
    for x, y in ((250, 1410), (430, 1490), (640, 1430), (820, 1510)):
        d.ellipse((x - 24, y, x + 24, y + 62), fill=(13, 94, 175), outline=BLACK, width=6)
    texte(im, (W / 2, 290), "BLUE", 260, (70, 150, 255), ep=20)
    texte(im, (W / 2, 510), "= GONE?", 190, WHITE, ep=18)
    colle(im, kik("shocked", 300), 830, 1680)
    colle(im, grip("panicked", 2, 470), 240, 1650)
    im.convert("RGB").save(out, quality=93)


def stills():
    os.makedirs(OUT, exist_ok=True)
    image0().convert("RGB").save(f"{OUT}/1_image0.jpg", quality=92)
    im, n = image_elimination()
    im.convert("RGB").save(f"{OUT}/2_elimination.jpg", quality=92)
    image_piege().convert("RGB").save(f"{OUT}/3_piege.jpg", quality=92)
    image_quiz().convert("RGB").save(f"{OUT}/4_quiz.jpg", quality=92)
    print("ok", n, "pays bleus au total :", len(BLEUS))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cmd = sys.argv[2] if len(sys.argv) > 2 else ""
    if cmd == "test":
        rend(stills_t=[float(x) for x in sys.argv[3:]])
    elif cmd == "go":
        rend(out=f"{OUT}/flag_v3_{VAR}.mp4", cta="SUBSCRIBE")   # meme fichier pour YouTube, TikTok et Facebook (la voix dit subscribe)
    else:
        print(__doc__)
