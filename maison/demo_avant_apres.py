#!/usr/bin/env python3
"""
Cozy Home & Garden : exemple de format « Avant / Apres ».

Fait 2 photos de la MEME piece (une version plate, une version cozy), puis :
  - un Reel de 10 secondes (1080x1920) : avant, balayage, apres, les 5 changements, fin
  - une photo cote a cote (1080x1350) pour une publication photo
et envoie les deux sur Telegram. Rien n'est publie sur la page.

Usage : python maison/demo_avant_apres.py --out build/demo
Variables : POLLINATIONS_TOKEN, ZERNIO_API_KEY (pour heberger la photo « avant »), TELEGRAM_BOT_TOKEN,
            TELEGRAM_CHAT_ID, DEMO_IMAGES (dossier avec avant.jpg et apres.jpg deja faits : saute l'IA)
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time
from urllib.parse import quote

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "recettes"))
import anna_ai as A  # noqa: E402  polices, textes, musique
import clips as C  # noqa: E402  Telegram

W, H, FPS, DUR = 1080, 1920, 30, 10.0
GEN_W, GEN_H = 864, 1536
SAGE, GREY, INK, CREAM = (96, 124, 88), (92, 92, 92), (33, 27, 23), (251, 246, 238)
SAFE_R, BOTTOM = 930, 1480
API = "https://zernio.com/api/v1"

ROOM = ("a small rental apartment living room, a grey fabric sofa against a white wall, a wooden floor, "
        "a large window on the left, a low wooden coffee table, vertical photo taken from the doorway")
BEFORE = (f"{ROOM}. The room is bare and plain: empty white walls, no rug, no cushions, no plants, "
          "no decorations, flat cold daylight. Realistic real estate photo, ultra detailed, "
          "no text, no letters, no watermark, no people")
CHANGES = ["Wreath on the wall", "Warm string lights", "Chunky knit throw", "Pine garland and candles",
           "Cozy rug and cushions"]
EDIT = ("Keep exactly the same room, same sofa, same window, same camera angle. Make it cozy for Christmas: "
        "hang a green wreath on the wall above the sofa, add warm white string lights, drape a cream chunky "
        "knit throw on the sofa, put a pine garland with lit candles on the coffee table, add a soft beige "
        "rug and sage green and plaid cushions. Warm evening lamp light. Realistic interior photo, no text")
AFTER = (f"{ROOM}. Cozy Christmas styling: a green wreath on the wall above the sofa, warm white string lights, "
         "a cream chunky knit throw on the sofa, a pine garland with lit candles on the coffee table, a soft "
         "beige rug, sage green and plaid cushions, warm evening lamp light. Interior design magazine photo, "
         "realistic, ultra detailed, no text, no letters, no watermark, no people")


def log(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------- les photos

def get(url, path, token, tries=4):
    headers = {"User-Agent": "cozy-home-robot/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(tries):
        try:
            r = requests.get(url, headers=headers, timeout=300)
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image") and len(r.content) > 15000:
                with open(path, "wb") as fh:
                    fh.write(r.content)
                Image.open(path).verify()
                return True
            log(f"  essai {attempt + 1} : reponse {r.status_code} {r.text[:160] if r.status_code != 200 else ''}")
            if r.status_code in (400, 401, 402, 403, 404):
                return False
        except Exception as e:
            log(f"  essai {attempt + 1} : {e}")
        time.sleep(20 * (attempt + 1))
    return False


def image_url(prompt, model, seed, token, extra=""):
    q = f"width={GEN_W}&height={GEN_H}&seed={seed}&model={model}&nologo=true&private=true&enhance=false{extra}"
    if token:
        return f"https://gen.pollinations.ai/image/{quote(prompt, safe='')}?{q}"
    return f"https://image.pollinations.ai/prompt/{quote(prompt, safe='')}?{q}"


def edit_models(token):
    """Les modeles d'images gratuits qui acceptent une photo de depart."""
    want = []
    try:
        r = requests.get("https://gen.pollinations.ai/image/models", timeout=60,
                         headers={"Authorization": f"Bearer {token}"} if token else {})
        models = r.json() if r.ok else []
        for m in models if isinstance(models, list) else []:
            name = m.get("name") if isinstance(m, dict) else str(m)
            if not isinstance(m, dict):
                continue
            inputs = m.get("input_modalities") or m.get("inputModalities") or []
            paid = m.get("paid_only") or m.get("paidOnly") or m.get("tier") in ("paid", "seed")
            log(f"  modele {name} : entrees {inputs}{' (payant)' if paid else ''}")
            if "image" in inputs and not paid:
                want.append(name)
    except Exception as e:
        log(f"  liste des modeles indisponible : {e}")
    for name in ("klein", "klein-large", "gptimage", "kontext"):
        if name not in want:
            want.append(name)
    return want


def host(path):
    """Met la photo « avant » en ligne (media Zernio) pour que l'IA puisse partir d'elle."""
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        return None
    h = {"Authorization": f"Bearer {key}"}
    p = requests.post(f"{API}/media/presign", headers=h, timeout=60,
                      json={"filename": f"cozyhome-demo-avant-{int(time.time())}.jpg", "contentType": "image/jpeg",
                            "size": os.path.getsize(path)})
    p.raise_for_status()
    p = p.json()
    with open(path, "rb") as fh:
        requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300).raise_for_status()
    return p["publicUrl"]


def make_photos(work, token):
    before, after = os.path.join(work, "avant.jpg"), os.path.join(work, "apres.jpg")
    seed = random.randint(1, 10 ** 6)
    log("Photo AVANT")
    if not get(image_url(BEFORE, "flux", seed, token), before, token):
        sys.exit("Pas de photo avant.")
    method = "meme graine"
    url = None
    try:
        url = host(before)
    except Exception as e:
        log(f"  hebergement de la photo avant rate : {e}")
    if url:
        for model in edit_models(token):
            log(f"Photo APRES, retouche de la photo avant avec {model}")
            time.sleep(16)
            if get(image_url(EDIT, model, seed, token, "&image=" + quote(url, safe="")), after, token, tries=2):
                method = f"retouche {model}"
                break
    if method == "meme graine":
        log("Photo APRES, meme graine (la piece peut un peu changer)")
        time.sleep(16)
        if not get(image_url(AFTER, "flux", seed, token), after, token):
            sys.exit("Pas de photo apres.")
    log(f"Methode : {method}")
    return before, after, method


# ---------------------------------------------------------------- le montage

def fill(path, w, h, zoom=1.0):
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def prep(path):
    im = fill(path, round(W * 1.1), round(H * 1.1))
    im = im.filter(ImageFilter.UnsharpMask(radius=2.0, percent=55, threshold=2))
    return ImageEnhance.Color(im).enhance(1.04)


def view(big, z):
    """Zoom lent : z de 1.0 (plan large) a 1.1 (plan serre)."""
    cw, ch = round(W * 1.1 / z), round(H * 1.1 / z)
    x, y = (big.width - cw) // 2, (big.height - ch) // 2
    return big.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def label(layer, text, color, x=70, y=470):
    f = A.font(A.SEMI, 40)
    tw = A.tracked_len(text, f, 6)
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x, y - 64 + 8, x + tw + 64, y + 8), 36, fill=(0, 0, 0, 110))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(layer).rounded_rectangle((x, y - 64, x + tw + 64, y), 36, fill=color + (255,))
    A.tracked(ImageDraw.Draw(layer), x + 32, y - 19, text, f, A.WHITE, 6)


def top_layer(lines):
    L = A.scrim(0, 560, 0.62, top=True)
    f = A.font(A.MED, 26)
    text = "COZY HOME & GARDEN"
    A.tracked(ImageDraw.Draw(L), (W - A.tracked_len(text, f, 7)) / 2, 150, text, f, (255, 255, 255, 230), 7)
    fs = A.font(A.SERIF, 78)
    items = [((W - fs.getlength(t)) / 2, 255 + i * 86, t) for i, t in enumerate(lines)]
    A.shadow_text(L, items, fs, A.WHITE)
    return L


def list_layer(n):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if n <= 0:
        return L
    f, fn = A.font(A.SEMI, 32), A.font(A.SEMI, 26)
    x0, row = 70, 66
    y0 = BOTTOM - 20 - row * 5
    A.card(L, (x0 - 10, y0 - 66, SAFE_R - 60, BOTTOM), radius=30, alpha=228)
    d = ImageDraw.Draw(L)
    d.text((x0 + 22, y0 - 24), "5 SMALL CHANGES", font=A.font(A.MED, 22), fill=SAGE + (255,), anchor="ls")
    for i in range(min(n, 5)):
        y = y0 + 36 + i * row
        d.ellipse((x0 + 18, y - 34, x0 + 62, y + 10), fill=SAGE + (255,))
        d.text((x0 + 40, y - 12), str(i + 1), font=fn, fill=A.WHITE, anchor="mm")
        d.text((x0 + 82, y), CHANGES[i], font=f, fill=A.INK + (255,), anchor="ls")
    return L


def end_layer():
    L = Image.new("RGBA", (W, H), (20, 16, 12, 120))
    A.card(L, (110, 700, W - 110, 1220), radius=40, alpha=246)
    fs, fm = A.font(A.SERIF, 96), A.font(A.MED, 36)
    d = ImageDraw.Draw(L)
    for i, t in enumerate(["Save this", "for later"]):
        d.text(((W - fs.getlength(t)) / 2, 860 + i * 108), t, font=fs, fill=A.INK + (255,), anchor="ls")
    t = "Follow Cozy Home & Garden"
    d.text(((W - fm.getlength(t)) / 2, 1120), t, font=fm, fill=SAGE + (255,), anchor="ls")
    return L


def frame(t, B, Af, tops, labs, lists, end):
    T1, T2 = 2.6, 3.5
    if t < T1:
        im = view(B, 1.0 + 0.03 * t / T1)
    elif t < T2:
        p = ease((t - T1) / (T2 - T1))
        b, a = view(B, 1.03), view(Af, 1.03)
        cut = round(W * p)
        im = b.copy()
        im.paste(a.crop((0, 0, cut, H)), (0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((cut - 4, 0, cut + 4, H), fill=(255, 255, 255))
    else:
        im = view(Af, 1.03 + 0.05 * (t - T2) / (DUR - T2))
    im = im.convert("RGBA")
    im.alpha_composite(tops[0] if t < T2 else tops[1])
    if t < T1 + 0.2:
        im.alpha_composite(labs[0])
    elif t >= T2 - 0.1:
        im.alpha_composite(labs[1])
    if 4.6 <= t < 8.7:
        im.alpha_composite(lists[min(5, int((t - 4.6) / 0.5) + 1)])
    if t >= 8.7:
        e = end.copy()
        e.putalpha(e.getchannel("A").point(lambda v: int(v * ease((t - 8.7) / 0.35))))
        im.alpha_composite(e)
    return im.convert("RGB")


def reel(before, after, out, work):
    B, Af = prep(before), prep(after)
    tops = [top_layer(["Same apartment.", "Watch this..."]), top_layer(["5 small changes", "for Christmas"])]
    labs = []
    for text, col in (("BEFORE", GREY), ("AFTER", SAGE)):
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        label(L, text, col)
        labs.append(L)
    lists = [list_layer(n) for n in range(6)]
    end = end_layer()
    wav = os.path.join(work, "musique.wav")
    A.music(wav, DUR, random.randint(1, 999))
    silent = out + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    sheet = []
    for i in range(int(DUR * FPS)):
        t = i / FPS
        im = frame(t, B, Af, tops, labs, lists, end)
        p.stdin.write(im.tobytes())
        if i in (30, 93, 165, 255, 290):
            sheet.append(im.resize((W // 3, H // 3)))
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg a echoue.")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                   check=True)
    os.remove(silent)
    cs = Image.new("RGB", (len(sheet) * (W // 3 + 12) + 12, H // 3 + 24), CREAM)
    for k, s in enumerate(sheet):
        cs.paste(s, (12 + k * (W // 3 + 12), 12))
    cs.save(out[:-4] + "_planche.jpg", quality=88)


def side_by_side(before, after, out):
    PW, PH = 1080, 1350
    half = PW // 2
    im = Image.new("RGB", (PW, PH), (255, 255, 255))
    im.paste(fill(before, half - 3, PH), (0, 0))
    im.paste(fill(after, half - 3, PH), (half + 3, 0))
    L = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    g = np.zeros((PH, PW, 4), np.uint8)
    t = np.clip((np.arange(PH) - PH * 0.66) / (PH * 0.34), 0, 1)
    g[..., 3] = (t ** 1.4 * 200)[:, None].astype(np.uint8)
    L.alpha_composite(Image.fromarray(g, "RGBA"))
    label(L, "BEFORE", GREY, x=36, y=110)
    label(L, "AFTER", SAGE, x=half + 36, y=110)
    f = A.font(A.SERIF, 70)
    A.shadow_text(L, [(60, PH - 150, "Same apartment,"), (60, PH - 72, "5 small changes")], f, A.WHITE)
    fb = A.font(A.MED, 22)
    text = "COZY HOME & GARDEN"
    tw = A.tracked_len(text, fb, 5)
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((PW - tw - 70, PH - 118, PW - 34, PH - 72), 23, fill=(0, 0, 0, 120))
    A.tracked(d, PW - tw - 52, PH - 87, text, fb, (255, 255, 255, 240), 5)
    im = im.convert("RGBA")
    im.alpha_composite(L)
    im.convert("RGB").save(out, quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/demo")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    token = os.environ.get("POLLINATIONS_TOKEN", "").strip()
    given = os.environ.get("DEMO_IMAGES")
    if given:
        before, after, method = os.path.join(given, "avant.jpg"), os.path.join(given, "apres.jpg"), "fournies"
    else:
        before, after, method = make_photos(a.out, token)
    vid = os.path.join(a.out, "avant_apres_reel.mp4")
    pic = os.path.join(a.out, "avant_apres_photo.jpg")
    reel(before, after, vid, a.out)
    side_by_side(before, after, pic)
    with open(os.path.join(a.out, "infos.json"), "w", encoding="utf-8") as fh:
        json.dump({"methode": method}, fh)
    log(f"Reel : {vid} ({os.path.getsize(vid) // 1024} Ko), photo : {pic}")
    cid = C.chat_id()
    if cid and os.environ.get("TELEGRAM_BOT_TOKEN"):
        with open(vid, "rb") as fh:
            C.tg("sendVideo", data={"chat_id": cid, "supports_streaming": "true", "width": W, "height": H,
                                    "caption": "🎬 Exemple Reel Avant / Apres (10 s), pas publie."},
                 files={"video": ("avant_apres.mp4", fh, "video/mp4")})
        with open(pic, "rb") as fh:
            C.tg("sendPhoto", data={"chat_id": cid, "caption": "🖼️ Meme idee en photo cote a cote, pas publiee."},
                 files={"photo": ("avant_apres.jpg", fh, "image/jpeg")})
        log("Envoye sur Telegram.")


if __name__ == "__main__":
    main()
