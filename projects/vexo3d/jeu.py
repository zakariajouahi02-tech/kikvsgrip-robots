#!/usr/bin/env python3
"""Shorts « IF YOUR FLAG HAS... YOU FALL » (VEXO Flag Quiz, monde 3D). Un episode = episodes/<ep>.json.

  python3 jeu.py ep02 stills 0 6.5 9.4 25 44.5   -> planche out/ep02/planche.jpg
  python3 jeu.py ep02                            -> video complete (2 navigateurs en parallele) + couverture
  python3 jeu.py ep02 part 3 6                   -> seulement le morceau 3 sur 6 des images (GitHub Actions)
  python3 jeu.py ep02 assemble                   -> video + son a partir des images deja rendues
"""
import base64, functools, http.server, io, os, subprocess, sys, threading, time

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, os.path.dirname(RACINE))
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
FPS = 30


def page_3d(p, ep):
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=RACINE)
    h.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    nav = p.chromium.launch(executable_path=CHROME, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    page = nav.new_page(viewport={"width": 1080, "height": 1920})
    page.on("pageerror", lambda e: print("[erreur]", e))
    import json
    fmt = json.load(open(os.path.join(ICI, "episodes", ep + ".json"))).get("format")
    page.goto(f"http://127.0.0.1:{srv.server_address[1]}/vexo3d/index.html?ep={ep}" + (f"&f={fmt}" if fmt else ""))
    page.wait_for_function("window.pret === true", timeout=60000)
    return nav, page


def image(page, t, opts=None):
    return base64.b64decode(page.evaluate("([t, o]) => window.imageJeu(t, o)", [t, opts or {}]).split(",", 1)[1])


def son(info, ep, sortie):
    import numpy as np
    from core.audio import sons
    m = sons.Mixeur(info["duree"], "redkop")
    m.musique(gain=info.get("musique"))
    for e in info["evenements"]:
        m.evenement(e["t"], e["nom"], e.get("gain", 1.0))
    for p in info["paroles"]:
        f = os.path.join(ICI, p["fichier"]) if p.get("fichier") else os.path.join(ICI, "voix", ep, f"{p['ligne']:02d}.mp3")
        m.parole(p["t"], f, tempo=info.get("tempo"))
    for ton in info.get("tons", []):  # la note suit la hauteur du point qui dessine le drapeau (haut = aigu)
        ys = ton["ys"]
        y = np.array([0.5 if v is None else v for v in ys], np.float32)
        coupe = np.array([0.0 if v is None else 1.0 for v in ys], np.float32)
        n = int(len(ys) * ton["dt"] * sons.SR)
        x = np.linspace(0, len(ys) - 1, n)
        f = 196.0 * 2 ** (2.2 * (1 - np.interp(x, np.arange(len(ys)), y)))
        ph = np.cumsum(2 * np.pi * f / sons.SR)
        env = np.interp(x, np.arange(len(ys)), coupe)
        k = int(0.02 * sons.SR)
        env = np.convolve(env, np.ones(k, np.float32) / k, "same")
        env[:k] *= np.linspace(0, 1, k); env[-k:] *= np.linspace(1, 0, k)
        w = (0.62 * np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)) * env
        m._place(m.fx, ton["t"], w.astype(np.float32), 0.5)
    return m.ecrire(sortie)


def rendre(ep, k, n_parts, dos):
    """Rend le morceau k (0..n_parts-1) des images. Une image deja ecrite n'est pas refaite."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav, page = page_3d(p, ep)
        n = round(page.evaluate("window.jeuInfo.duree") * FPS)
        a, b = n * k // n_parts, n * (k + 1) // n_parts
        t0 = time.time()
        for i in range(a, b):
            f = os.path.join(dos, f"{i:05d}.jpg")
            if not os.path.exists(f):
                open(f + ".tmp", "wb").write(image(page, i / FPS))
                os.replace(f + ".tmp", f)
            if (i - a) % 100 == 0:
                print(f"[{k + 1}/{n_parts}] {i - a}/{b - a} {time.time() - t0:.0f}s", flush=True)
        nav.close()


def assembler(ep, dos, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav, page = page_3d(p, ep)
        info = page.evaluate("window.jeuInfo")
        open(os.path.join(out, info["nom"] + ".jpg"), "wb").write(image(page, 1.2, {"couverture": True, "q": 0.93}))
        nav.close()
    n = round(info["duree"] * FPS)
    manque = [i for i in range(n) if not os.path.exists(os.path.join(dos, f"{i:05d}.jpg"))]
    if manque:
        sys.exit(f"il manque {len(manque)} images (ex. {manque[:5]})")
    muet = os.path.join(out, info["nom"] + ".muet.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(dos, "%05d.jpg"), "-frames:v", str(n),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", muet], check=True)
    wav = son(info, ep, os.path.join(out, info["nom"] + ".wav"))
    final = os.path.join(out, info["nom"] + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", muet, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(muet); os.remove(wav)
    print(final)


def main():
    ep = sys.argv[1] if len(sys.argv) > 1 else "ep01"
    cmd = sys.argv[2:]
    out = os.path.join(ICI, "out", ep)
    dos = os.path.join(out, "images")
    os.makedirs(dos, exist_ok=True)
    if cmd[:1] == ["stills"]:
        from PIL import Image
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            nav, page = page_3d(p, ep)
            ims = [Image.open(io.BytesIO(image(page, float(t)))) for t in cmd[1:]]
            ims = [im.resize((640, 360) if im.width > im.height else (432, 768)) for im in ims]
            nav.close()
        w, h = ims[0].size
        col = 3 if w > h else len(ims)
        pl = Image.new("RGB", (w * col, h * -(-len(ims) // col)))
        for i, im in enumerate(ims):
            pl.paste(im, (w * (i % col), h * (i // col)))
        pl.save(os.path.join(out, "planche.jpg"), quality=85)
        print(os.path.join(out, "planche.jpg"))
    elif cmd[:1] == ["part"]:
        rendre(ep, int(cmd[1]) - 1, int(cmd[2]), dos)
    elif cmd[:1] == ["assemble"]:
        assembler(ep, dos, out)
    else:  # tout, en local : un navigateur par coeur
        n = max(2, os.cpu_count() or 2)
        ps = [subprocess.Popen([sys.executable, __file__, ep, "part", str(k + 1), str(n)]) for k in range(n)]
        if any(p.wait() for p in ps):
            sys.exit("un morceau du rendu a plante (relancer : les images faites sont gardees)")
        assembler(ep, dos, out)


if __name__ == "__main__":
    main()
