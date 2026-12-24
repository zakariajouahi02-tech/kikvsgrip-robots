#!/usr/bin/env python3
"""Short « IF YOUR FLAG HAS... YOU FALL » (VEXO Flag Quiz, monde 3D).

  python3 jeu.py stills 0 4.5 9.3 10.1 43 45.5   -> planche out/planche_jeu.jpg
  python3 jeu.py                                 -> out/vexo-ep01-fall.mp4 (+ couverture .jpg)
"""
import base64, functools, http.server, io, json, os, subprocess, sys, threading, time

from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, os.path.dirname(RACINE))
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
NOM = "vexo-ep01-fall"
FPS = 30


def page_3d(p):
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=RACINE)
    h.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    nav = p.chromium.launch(executable_path=CHROME, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    page = nav.new_page(viewport={"width": 1080, "height": 1920})
    page.on("pageerror", lambda e: print("[erreur]", e))
    page.goto(f"http://127.0.0.1:{srv.server_address[1]}/vexo3d/index.html")
    page.wait_for_function("window.pret === true", timeout=60000)
    return nav, page


def image(page, t, opts=None):
    return base64.b64decode(page.evaluate("([t, o]) => window.imageJeu(t, o)", [t, opts or {}]).split(",", 1)[1])


def son(info, sortie):
    from core.audio import sons
    m = sons.Mixeur(info["duree"], "redkop")
    m.musique()
    for e in info["evenements"]:
        m.evenement(e["t"], e["nom"])
    for p in info["paroles"]:
        m.parole(p["t"], os.path.join(ICI, "voix", "ep01", f"{p['ligne']:02d}.mp3"))
    return m.ecrire(sortie)


def main():
    os.makedirs(os.path.join(ICI, "out"), exist_ok=True)
    with sync_playwright() as p:
        nav, page = page_3d(p)
        info = page.evaluate("window.jeuInfo")
        if sys.argv[1:2] == ["stills"]:
            from PIL import Image
            ts = [float(x) for x in sys.argv[2:]]
            ims = [Image.open(io.BytesIO(image(page, t))).resize((432, 768)) for t in ts]
            pl = Image.new("RGB", (432 * len(ims), 768))
            for i, im in enumerate(ims):
                pl.paste(im, (432 * i, 0))
            pl.save(os.path.join(ICI, "out", "planche_jeu.jpg"), quality=85)
            print("planche", ts, "duree", info["duree"])
        else:
            open(os.path.join(ICI, "out", NOM + ".jpg"), "wb").write(image(page, 1.2, {"couverture": True, "q": 0.93}))
            n = round(info["duree"] * FPS)
            muet = os.path.join(ICI, "out", NOM + ".muet.mp4")
            dos = os.path.join(ICI, "out", "images"); os.makedirs(dos, exist_ok=True)
            t0 = time.time()
            for i in range(n):  # reprise possible : une image deja ecrite n'est pas refaite
                f = os.path.join(dos, f"{i:05d}.jpg")
                if not os.path.exists(f):
                    open(f + ".tmp", "wb").write(image(page, i / FPS)); os.replace(f + ".tmp", f)
                if i % 100 == 0:
                    print(f"{i}/{n} {time.time() - t0:.0f}s", flush=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(dos, "%05d.jpg"),
                            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", muet], check=True)
            wav = son(info, os.path.join(ICI, "out", NOM + ".wav"))
            final = os.path.join(ICI, "out", NOM + ".mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", muet, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", final], check=True)
            print(final)
        nav.close()


if __name__ == "__main__":
    main()
