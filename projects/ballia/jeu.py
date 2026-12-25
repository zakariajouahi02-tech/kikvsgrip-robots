#!/usr/bin/env python3
"""Reels VEXO Ballia (monde 3D). Un episode = episodes/<ep>.json.

  python3 jeu.py race01 stills 0 6.5 8.4 25   -> planche out/race01/planche.jpg
  python3 jeu.py race01                       -> video complete (un navigateur par coeur) + couverture
  python3 jeu.py race01 part 1 2              -> seulement le morceau 1 sur 2 des images
  python3 jeu.py race01 assemble              -> video + son a partir des images deja rendues
"""
import base64, functools, http.server, io, json, os, subprocess, sys, threading, time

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
    page.goto(f"http://127.0.0.1:{srv.server_address[1]}/ballia/index.html?ep={ep}")
    page.wait_for_function("window.pret === true", timeout=60000)
    return nav, page


def image(page, t, opts=None):
    return base64.b64decode(page.evaluate("([t, o]) => window.imageJeu(t, o)", [t, opts or {}]).split(",", 1)[1])


def son(info, ep, sortie):
    from core.audio import sons
    m = sons.Mixeur(info["duree"], "ballia")
    m.musique(gain=info.get("musique"))
    for e in info["evenements"]:
        m.evenement(e["t"], e["nom"], e.get("gain", 1.0))
    for p in info["paroles"]:
        f = os.path.join(ICI, "voix", ep, f"{p['ligne']:02d}.mp3")
        if os.path.exists(f):
            m.parole(p["t"], f, tempo=info.get("tempo"))
    print("\n".join(f"{t:6.2f} {n} {c}" for t, n, c in m.journal if n == "voix"))
    return m.ecrire(sortie)


def rendre(ep, k, n_parts, dos):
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
        open(os.path.join(out, info["nom"] + ".jpg"), "wb").write(image(page, 0, {"couverture": True, "q": 0.93}))
        nav.close()
    n = round(info["duree"] * FPS)
    manque = [i for i in range(n) if not os.path.exists(os.path.join(dos, f"{i:05d}.jpg"))]
    if manque:
        sys.exit(f"il manque {len(manque)} images (ex. {manque[:5]})")
    muet = os.path.join(out, info["nom"] + ".muet.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(dos, "%05d.jpg"), "-frames:v", str(n),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", muet], check=True)
    wav = son(info, ep, os.path.join(out, info["nom"] + ".wav"))
    final = os.path.join(out, info["nom"] + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", muet, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(muet); os.remove(wav)
    print(final)


def main():
    ep = sys.argv[1]
    cmd = sys.argv[2:]
    out = os.path.join(ICI, "out", ep)
    dos = os.path.join(out, "images")
    os.makedirs(dos, exist_ok=True)
    if cmd[:1] == ["stills"]:
        from PIL import Image
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            nav, page = page_3d(p, ep)
            t0 = time.time()
            ims = [Image.open(io.BytesIO(image(page, float(t), {"couverture": True} if t == "c" else None) if t != "c" else image(page, 0, {"couverture": True}))) for t in cmd[1:]]
            print(f"{(time.time() - t0) / len(ims):.2f} s par image")
            nav.close()
        ims = [im.resize((405, 720)) for im in ims]
        col = min(4, len(ims))
        pl = Image.new("RGB", (405 * col, 720 * -(-len(ims) // col)))
        for i, im in enumerate(ims):
            pl.paste(im, (405 * (i % col), 720 * (i // col)))
        pl.save(os.path.join(out, "planche.jpg"), quality=85)
        print(os.path.join(out, "planche.jpg"))
    elif cmd[:1] == ["part"]:
        rendre(ep, int(cmd[1]) - 1, int(cmd[2]), dos)
    elif cmd[:1] == ["assemble"]:
        assembler(ep, dos, out)
    else:
        n = max(2, os.cpu_count() or 2)
        ps = [subprocess.Popen([sys.executable, __file__, ep, "part", str(k + 1), str(n)]) for k in range(n)]
        if any(p.wait() for p in ps):
            sys.exit("un morceau du rendu a plante (relancer : les images faites sont gardees)")
        assembler(ep, dos, out)


if __name__ == "__main__":
    main()
