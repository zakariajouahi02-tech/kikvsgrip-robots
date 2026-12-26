"""Couvertures des quiz TikTok reprogrammes le 26 dec. 2026 (Odd One Out saison 2, Last One Standing)."""
import os
import couvertures_anciens as C
V, B, W = C.V, C.B, C.W
for n, lab in (("04", "PART 4/11"), ("05", "PART 5/11"), ("07", "PART 7/11"), ("10", "PART 10/11")):
    nom = f"tiktok/odd2-tiktok-{n}"
    C.ODD[nom] = lab
    C.couverture(nom, os.path.join(C.PUB, nom + ".jpg"))
for n in ("07", "08"):
    nom = f"tiktok/last-one-standing-tiktok-{n}"
    f = C.image_video(nom, 0.6)
    ex = f.crop((0, int(0.185 * f.height), f.width, int(0.735 * f.height)))
    im = V.fond()
    V.texte(im, (W / 2, 150), "8 COUNTRIES", 130, B.WHITE, 18)
    V.texte(im, (W / 2, 300), "1 SURVIVES", 140, B.YEL, 20)
    h = int(ex.height * 844 / ex.width) + 36
    C.carte(im, ex, 400 + h / 2, 880)
    V.pilule(im, W / 2, 400 + h + 70, f"BATTLE {int(n)}. PICK YOURS!", 66, B.WHITE, B.RED)
    V.colle(im, V.grip("smug", 2, 320), 230, 1745)
    V.colle(im, V.kik("shocked", 210), 850, 1770)
    im.convert("RGB").save(os.path.join(C.PUB, nom + ".jpg"), quality=92)
