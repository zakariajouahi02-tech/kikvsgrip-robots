"""Mode rapide (retention 70 %) : Guess the Flag 6 drapeaux x 2 s et Odd Flag 4 manches x 3 s, en boucle.
python3 proto_rapide.py stills | video"""
import os, sys, rk, formats
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

GF = {"rapide": True, "think": 5.0, "reveal": 1.4, "intro": 0.35, "hook": "fixe_00",
      "hook_text": "5 SECONDS EACH. LAST ONE IS IMPOSSIBLE!", "rounds": [
    {"code": "KE", "options": ["SS", "KE", "MW", "UG"], "level": "EASY"},
    {"code": "NG", "options": ["NG", "NE", "CM", "GH"], "level": "EASY"},
    {"code": "EG", "options": ["YE", "SD", "EG", "LY"], "level": "MEDIUM"},
    {"code": "SN", "options": ["ML", "GN", "CM", "SN"], "level": "MEDIUM"},
    {"code": "TZ", "options": ["ZM", "TZ", "MZ", "UG"], "level": "HARD"},
    {"code": "SZ", "options": ["LS", "BW", "SZ", "NA"], "level": "IMPOSSIBLE"}]}

OF = {"rapide": True, "think": 5.0, "reveal": 1.5, "intro": 0.4,
      "hook_text": "LAST ONE IS IMPOSSIBLE!", "rounds": [
    {"code": "IT", "odd": "IE", "n": 4, "fake": 1, "level": "EASY"},
    {"code": "NO", "odd": "IS", "n": 6, "fake": 3, "level": "EASY"},
    {"code": "SI", "odd": "SK", "n": 6, "fake": 0, "level": "MEDIUM"},
    {"code": "QA", "odd": "BH", "n": 6, "fake": 5, "level": "HARD"},
    {"code": "AU", "odd": "NZ", "n": 9, "fake": 4, "level": "HARD"},
    {"code": "NL", "odd": "LU", "n": 9, "fake": 7, "level": "IMPOSSIBLE"}]}

mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
for nom_, fn, spec in (("rapide_gf", formats.guess_flag, GF), ("rapide_of", formats.odd_flag, OF)):
    if len(sys.argv) > 2 and sys.argv[2] not in nom_:
        continue
    d, T, s = fn(spec)
    print(nom_, "duree", round(T, 2))
    out = os.path.join(OUT, nom_ + ".mp4")
    if mode == "stills":
        print(rk.rendu(d, T, s, out, stills=[0.0, 1.2, 2.4, T - 3.2, T - 1.2, T - 0.12]))
    else:
        print(rk.rendu(d, T, s, out))
        for x in s.journal:
            if x[1] == "voix":
                print(" ", x)
