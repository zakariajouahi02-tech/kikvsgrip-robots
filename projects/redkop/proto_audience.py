"""Guess the Flag, version audience (Master Prompt V2) + annonceur Adam robotise."""
import os, rk, formats
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
g = {"hook": "fixe_02", "rounds": [
    {"code": "ZA", "options": ["ZW", "ZA", "NA", "BW"], "level": "EASY"},
    {"code": "GH", "options": ["CM", "SN", "GH", "GN"], "level": "EASY"},
    {"code": "MA", "options": ["MA", "TN", "DZ", "LY"], "level": "MEDIUM"},
    {"code": "CI", "options": ["IE", "CI", "NE", "IT"], "level": "MEDIUM"},
    {"code": "RW", "options": ["BI", "UG", "TZ", "RW"], "level": "HARD"},
    {"code": "BW", "options": ["BW", "NA", "SZ", "ZM"], "level": "HARD"},
    {"code": "LS", "options": ["SZ", "LS", "MW", "BW"], "level": "IMPOSSIBLE"},
    {"code": "KM", "options": ["MU", "SC", "MG", "KM"], "level": "IMPOSSIBLE"}]}
d, T, s = formats.guess_flag(g)
print("duree", round(T, 1))
print(rk.rendu(d, T, s, os.path.join(OUT, "audience_gf.mp4")))
for x in s.journal:
    if x[1] == "voix":
        print(x)
