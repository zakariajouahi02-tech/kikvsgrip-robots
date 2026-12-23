"""Couvertures du 20 dec. : anglais = image du hook avec son titre ; arabe = style mystere."""
import glob, os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, "/home/claude/kikvsgrip/moteur-reels/couvertures")
import couv_mystere as CM

OUT = "sortie"
JOBS_ALL = [("rope", 1.6, None), ("friends", 3.2, None), ("sat", 3.0, None),
        ("ropear", 1.6, ("أمسكت الحبل عشر سنوات...", "فهل كان سيصل بدونها؟")),
        ("friendsar", 3.2, ("500 صديق على الإنترنت...", "ولا أحد يردّ في الثانية فجرًا؟")),
        ("satar", 1.2, ("يعيش من أجل العطلة...", "فلماذا يضيع عمره؟"))]
JOBS = [j for j in JOBS_ALL if j[2]]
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
    top, bot = fr[40, 40].astype(np.float32), np.median(fr[505:515], axis=(0, 1)).astype(np.float32) * np.ones_like(fr[521], np.float32)
    new = np.empty_like(fr)
    k = np.linspace(0, 1, 560, dtype=np.float32)[:, None, None]
    new[:560] = ((1 - k) * top[None, None, :] + k * bot[None, :, :]).astype(np.uint8)
    new[560:] = fr[520:520 + fr.shape[0] - 560]
    new = CM.vignette(new, 540, 1250, 950, 0.22)
    im = CM.titre(CM.to_im(new), ar[0], ar[1], 230, s1=96, s2=112)
    im.convert("RGB").save(f"{OUT}/{m}_couverture.jpg", quality=93)
print("ok")
