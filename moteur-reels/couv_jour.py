"""Couvertures du 19 dec. : anglais = image du hook avec son titre ; arabe = style mystere."""
import glob, os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, "/home/claude/kikvsgrip/moteur-reels/couvertures")
import couv_mystere as CM

OUT = "sortie"
JOBS = [("bridge", 1.2, None), ("maps", 2.6, None), ("inch", 3.6, None),
        ("bridgear", 1.2, ("انتظر الجسر سنوات...", "فماذا كان ينقصه؟")),
        ("mapsar", 2.6, ("سأل الجميع عن الطريق...", "فلماذا ما زال تائهًا؟")),
        ("inchar", 1.2, ("استيقظ على أرض غرفته...", "فكيف بدأ الأمر؟"))]
for m, t, ar in JOBS:
    for f in glob.glob(f"still_{m}_p1_*.jpg"):
        os.remove(f)
    env = dict(os.environ, THEME="p1", NOCAP="1", STILLS=str(t))
    if ar:
        env["LANGUE"] = "ar"
    subprocess.run(["python3", "anim.py", m], env=env, check=True)
    fr = cv2.imread(glob.glob(f"still_{m}_p1_*.jpg")[0])
    if not ar:
        cv2.imwrite(f"{OUT}/{m}_couverture.jpg", fr, [cv2.IMWRITE_JPEG_QUALITY, 93])
        continue
    top, bot = fr[40, 40].astype(np.float32), fr[521].astype(np.float32)
    new = np.empty_like(fr)
    k = np.linspace(0, 1, 560, dtype=np.float32)[:, None, None]
    new[:560] = ((1 - k) * top[None, None, :] + k * bot[None, :, :]).astype(np.uint8)
    new[560:] = fr[520:520 + fr.shape[0] - 560]      # cache le titre du haut, descend la scene
    new = CM.vignette(new, 540, 1250, 950, 0.22)
    im = CM.titre(CM.to_im(new), ar[0], ar[1], 230, s1=96, s2=112)
    im.convert("RGB").save(f"{OUT}/{m}_couverture.jpg", quality=93)
print("ok")
