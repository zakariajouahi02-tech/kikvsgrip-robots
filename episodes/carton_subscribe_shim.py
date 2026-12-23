"""Charge les images du bouton SUBSCRIBE anime (dessine par longues/carton_subscribe.py) pour les coller en Python."""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "longues"))
import carton_subscribe as CS


def frames(outdir):
    pat = os.path.join(outdir, "bouton_%03d.png")
    n = round(CS.DUREE * CS.FPS)
    if not os.path.exists(pat % (n - 1)):
        CS.bouton_frames(outdir)
    return [Image.open(pat % i).convert("RGBA").crop((0, 0, 1080, 330)) for i in range(n)]
