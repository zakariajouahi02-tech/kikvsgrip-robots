"""Find the Odd Flag, sosies (on dit le pays) + annonceur Adam robotise, Afrique d'abord."""
import os, rk, formats
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
o = {"rounds": [
    {"code": "CM", "odd": "SN", "n": 4, "fake": 2, "level": "EASY"},
    {"code": "ML", "odd": "GN", "n": 6, "fake": 4, "level": "MEDIUM"},
    {"code": "GA", "odd": "SL", "n": 6, "fake": 1, "level": "HARD"},
    {"code": "EG", "odd": "YE", "n": 9, "fake": 6, "level": "HARD"},
    {"code": "TD", "odd": "RO", "n": 9, "fake": 2, "level": "IMPOSSIBLE"}]}
d, T, s = formats.odd_flag(o)
print("duree", round(T, 1))
print(rk.rendu(d, T, s, os.path.join(OUT, "audience_of.mp4")))
