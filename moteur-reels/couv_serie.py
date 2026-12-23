"""Couvertures mystère du 20 déc. (épisodes 4 à 6 de حكايات شفرة العقل + رزق الطير), même méthode que couv_jour.py."""
import glob, os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, "/home/claude/kikvsgrip/moteur-reels/couvertures")
import couv_mystere as CM

OUT = "sortie"
os.makedirs(OUT, exist_ok=True)
JOBS = [("portesar", 4.6, ("بابان أمام صديقين...", "أيّهما سيندم عشر سنوات؟")),
        ("batteriear", 3.8, ("الجميع يحبّه في العمل...", "فماذا رسم ابنه؟")),
        ("salaryar", 5.8, ("نفس الراتب، نفس العمر...", "فمن أفلس بعد 10 سنوات؟")),
        ("amisar", 2.5, ("عنده 500 صديق...", "فلماذا لم يجد أحدًا؟")),
        ("tayr", 4.6, ("لم ينم طوال الليل...", "فلماذا نام العصفور مطمئنًّا؟"))]
only = sys.argv[1:]
for m, t, ar in JOBS:
    if only and m not in only:
        continue
    for f in glob.glob(f"still_{m}_p1_*.jpg"):
        os.remove(f)
    env = dict(os.environ, THEME="p1", NOCAP="1", STILLS=str(t), LANGUE="ar")
    env.pop("EPISODE", None)
    subprocess.run(["python3", "anim.py", m], env=env, check=True)
    fr = cv2.imread(glob.glob(f"still_{m}_p1_*.jpg")[0])
    CUT, HEAD = 440, 500
    top = fr[40, 40].astype(np.float32)
    bot = np.median(fr[CUT], axis=0).astype(np.float32)
    new = np.empty_like(fr)
    k = np.linspace(0, 1, HEAD, dtype=np.float32)[:, None, None]
    new[:HEAD] = ((1 - k) * top[None, None, :] + k * bot[None, None, :]).astype(np.uint8)
    new[HEAD:] = fr[CUT:CUT + fr.shape[0] - HEAD]
    new = CM.vignette(new, 540, 1250, 950, 0.22)
    im = CM.titre(CM.to_im(new), ar[0], ar[1], 230, s1=92, s2=108)
    im.convert("RGB").save(f"{OUT}/{m}_couverture.jpg", quality=93)
    os.remove(glob.glob(f"still_{m}_p1_*.jpg")[0])
print("ok")
