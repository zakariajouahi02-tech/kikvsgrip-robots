#!/usr/bin/env python3
"""Images fixes du monde 3D VEXO Ballia (three.js dans Chrome sans ecran, rendu logiciel).

  python3 rendu.py                 -> les 3 images de style dans out/
  python3 rendu.py course:1.2 vrai -> scenes choisies (nom:temps en secondes)
"""
import functools
import http.server
import os
import sys
import threading

from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)  # projects/ (pour les polices de redkop)
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")


def main():
    demandes = sys.argv[1:] or ["course:0.35", "vrai:0.4", "dernier:0.5"]
    os.makedirs(os.path.join(ICI, "out"), exist_ok=True)
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=RACINE)
    h.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        nav = p.chromium.launch(executable_path=CHROME, args=[
            "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        page = nav.new_page(viewport={"width": 1080, "height": 1920})
        page.on("console", lambda m: print("[page]", m.text) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: print("[erreur]", e))
        page.goto(f"http://127.0.0.1:{srv.server_address[1]}/ballia/index.html")
        page.wait_for_function("window.pret === true", timeout=60000)
        for i, d in enumerate(demandes, 1):
            nom, _, t = d.partition(":")
            page.evaluate("([n, t]) => window.renderScene(n, t)", [nom, float(t or 0)])
            sortie = os.path.join(ICI, "out", f"style_{i}_{nom}.jpg")
            page.locator("#cadre").screenshot(path=sortie, type="jpeg", quality=93)
            print(sortie)
        nav.close()
    srv.shutdown()


if __name__ == "__main__":
    main()
