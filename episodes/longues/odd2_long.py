#!/usr/bin/env python3
"""Kik et Grip : Find the Odd One Out! (30 manches de drapeaux, environ 8 min 15).

  python3 odd_long.py audio            -> voix + silences (decompte apres chaque question)
  STILLS=10,40 python3 odd_long.py still
  python3 odd_long.py chunk 0 2        -> moitie 0 sur 2
  python3 odd_long.py final 2          -> colle, sons, musique
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/proto/ca")
sys.path.insert(0, "/home/claude/proto/en")
sys.path.insert(0, HERE)
import scene as S  # noqa: E402
import faces as FC  # noqa: E402
import odd2_script as OS  # noqa: E402

kg, F = S.kg, S.F
import land as LD  # noqa: E402
W, H, FPS, SR = LD.W, LD.H, 30, S.SR
CX = LD.CX
L = LD.LAND
PFX = "land_" if L else ""
COUNT, GAP, POST = 6.5, 0.6, 0.7
ICONS = os.path.join(HERE, "ext/package/flags/4x3")
LINES = OS.all_lines()
LEVEL = ["EASY"] * 8 + ["MEDIUM"] * 8 + ["HARD"] * 13 + ["FINAL"]


def round_firsts():
    out, idx = [], len(OS.INTRO)
    for r in OS.ROUNDS:
        out.append(idx)
        idx += len(r[3])
    return out


FIRSTS = round_firsts()


def build_audio():
    meta = json.load(open(os.path.join(HERE, "voice_odd2.json")))
    v = F.load_voice(os.path.join(HERE, meta["file"]))
    turns = meta["turns"]
    answers = {f + 1 for f in FIRSTS} | {FIRSTS[16] + 2}  # la reponse de Kik (et le « Wrong! » de la manche 17)
    out, timing, pos = [], [], 0.0
    for k, tr in enumerate(turns):
        a = int(tr["startSeconds"] * SR)
        b = int((turns[k + 1]["startSeconds"] if k + 1 < len(turns) else len(v) / SR) * SR)
        if k in FIRSTS:
            out.append(np.zeros(int(GAP * SR)))
            pos += GAP
        timing.append((round(pos, 3), round(tr["durationSeconds"], 3)))
        out.append(v[a:b])
        pos += (b - a) / SR
        if k in FIRSTS:
            out.append(np.zeros(int(COUNT * SR)))
            pos += COUNT
        elif k in answers:
            out.append(np.zeros(int(POST * SR)))
            pos += POST
    out.append(np.zeros(int(0.6 * SR)))
    full = np.concatenate(out)
    with wave.open(os.path.join(HERE, "voice_odd2.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(full, -1, 1) * 32767).astype(np.int16).tobytes())
    json.dump(timing, open(os.path.join(HERE, "timing_odd2.json"), "w"))
    print("audio", round(len(full) / SR, 1), "s")


CACHE = {}


def cached(key, fn):
    if key not in CACHE:
        CACHE[key] = fn()
    return CACHE[key]


def flag(code, w, h):
    def mk():
        if code == "texas":
            im = Image.open(os.path.join(HERE, "hi/Texas.png")).convert("RGB")
            return im.resize((w, h), Image.LANCZOS)
        import cairosvg
        p = os.path.join(HERE, f"ic_{code}_{w}.png")
        if not os.path.exists(p):
            cairosvg.svg2png(url=os.path.join(ICONS, f"{code}.svg"), write_to=p, output_width=w, output_height=h)
        im = Image.open(p).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255) if code != "np" else (40, 46, 90, 255))
        bg.alpha_composite(im)
        return bg.convert("RGB")
    return cached(("flag", code, w, h), mk)


TIMING = [tuple(x) for x in json.load(open(os.path.join(HERE, "timing_odd2.json")))] \
    if os.path.exists(os.path.join(HERE, "timing_odd2.json")) else None
TALK = S.Talk(os.path.join(HERE, "voice_odd2.wav"), LINES, TIMING) if TIMING else None
T = TALK.T if TALK else None

ROUNDS = []
if TALK:
    for n, (q, codes, odd, lines) in enumerate(OS.ROUNDS):
        f = FIRSTS[n]
        t0 = TALK.turns[f]["ts"] - GAP * 0.5
        t1 = TALK.turns[f + len(lines)]["ts"] - GAP * 0.5 if f + len(lines) < len(LINES) else None
        cd = TALK.turns[f]["ts"] + TALK.turns[f]["du"]
        if n == 16:  # manche 17 : Kik se trompe (Ghana), Grip donne Jamaica
            wrong = (T(f + 1, OS.WRONG[1]), codes.index(OS.WRONG[0]))
            reveal = T(f + 2, OS.WRONG[2])
        elif n == 29:
            wrong, reveal = None, T(f + 3, OS.FINAL_WORD)
        else:
            wrong = None
            name = OS.NAMES[odd].lower()
            try:
                reveal = T(f + 1, name.split()[0].capitalize() if name != "uk" else "UK")
            except KeyError:
                reveal = TALK.turns[f + 1]["ts"] + 0.3
        ROUNDS.append(dict(n=n, q=q, codes=codes, odd=codes.index(odd), t0=t0, t1=t1, cd=cd, wrong=wrong,
                           reveal=reveal, level=LEVEL[n]))
    OUTRO_T = TALK.turns[len(LINES) - len(OS.OUTRO)]["ts"] - 0.2
    SCORE_T = sorted(r["reveal"] for r in ROUNDS if r["wrong"] is None)


def round_at(t):
    cur = None
    for r in ROUNDS:
        if t >= r["t0"]:
            cur = r
    return cur


FW, FH = (345, 230) if L else (400, 267)
POS = [(760, 275), (1160, 275), (760, 565), (1160, 565)] if L else [(290, 400), (790, 400), (290, 730), (790, 730)]
GREEN, RED = (60, 220, 90), (235, 40, 40)


def check_badge():
    im = Image.new("RGBA", (110, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 106, 106), fill=GREEN + (255,), outline=(10, 12, 26, 255), width=7)
    d.line((30, 58, 48, 78, 82, 34), fill=(255, 255, 255, 255), width=14, joint="curve")
    return im


def countdown(img, t, t0):
    k = t - t0
    if not 0 <= k < COUNT:
        return
    step = (COUNT - 0.5) / 5
    num = 5 - int(k / step) if k < COUNT - 0.5 else 0
    a = min(1.0, k / 0.2, (COUNT - k) / 0.2)
    ban = cached(("ban",), lambda: kg.big_chip("PAUSE & GUESS!", 48, kg.YELLOW))
    kg.place(img, ban, (ban.width / 2, ban.height / 2), (CX, 850 if L else 975), 1.1, None, 0, a)
    if num > 0:
        ph = (k % step) / step
        disc = cached(("disc",), lambda: _disc(105))
        sp = S.txt(str(num), 150, kg.YELLOW, 14)
        kg.place(img, disc, (disc.width / 2, disc.height / 2), (CX, 420 if L else 565), 1.0, None, 0, 0.92 * a)
        kg.place(img, sp, (sp.width / 2, sp.height / 2), (CX, 426 if L else 571), 1.25 - 0.25 * kg.ease_out(min(1.0, ph / 0.25)),
                 None, 0, a)


def _disc(r):
    im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=(12, 14, 30, 225), outline=(255, 214, 40, 255), width=9)
    return im


def draw_round(img, t, r, shake):
    lab = f"ROUND {r['n'] + 1}/30  ·  {r['level']}"
    chip = cached(("chip", lab), lambda: kg.tag_chip(lab))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (CX + shake, 48 if L else 84), 1.15 if L else 1.3)
    q = cached(("q", r["q"]), lambda: kg.text_sprite(r["q"], (60 if L else 70) if len(r["q"]) < 20 else (50 if L else 56), kg.YELLOW, stroke=11))
    a = kg.ease_out_back(min(1.0, (t - r["t0"]) / 0.3))
    kg.place(img, q, (q.width / 2, q.height / 2), (CX + shake, 116 if L else 178), max(0.01, a))
    rev = t >= r["reveal"]
    d = ImageDraw.Draw(img)
    for i, code in enumerate(r["codes"]):
        x, y = POS[i]
        s = kg.ease_out_back(min(1.0, max(0.0, (t - r["t0"] - 0.15 * i) / 0.3)))
        card = cached(("card", code), lambda: F.card(flag(code, FW, FH), pad=8, r=16))
        kg.place(img, card, (card.width / 2, card.height / 2), (x + shake, y), max(0.01, s))
        name = str(i + 1) if r["n"] == 29 else OS.NAMES[code]
        lb = S.txt(name, 40 if len(name) < 11 else 32, kg.WHITE, 8)
        kg.place(img, lb, (lb.width / 2, lb.height / 2), (x + shake, y + FH / 2 + 34), max(0.01, s))
        bx0, by0, bx1, by1 = x - FW / 2 - 8, y - FH / 2 - 8, x + FW / 2 + 8, y + FH / 2 + 8
        if rev and i != r["odd"]:
            k = min(1.0, (t - r["reveal"]) / 0.25)
            ov = Image.new("RGBA", (int(bx1 - bx0), int(by1 - by0)), (8, 10, 24, int(150 * k)))
            img.paste(ov, (int(bx0 + shake), int(by0)), ov)
        if rev and i == r["odd"]:
            k = min(1.0, (t - r["reveal"]) / 0.2)
            pad = 14 * (1 - k)
            d.rounded_rectangle((bx0 - 6 - pad + shake, by0 - 6 - pad, bx1 + 6 + pad + shake, by1 + 6 + pad), 22,
                                outline=GREEN, width=12)
            cb = cached(("check",), check_badge)
            kg.place(img, cb, (55, 55), (bx1 - 20 + shake, by0 + 20), kg.ease_out_back(min(1.0, (t - r["reveal"]) / 0.3)))
        if r["wrong"] and i == r["wrong"][1] and t >= r["wrong"][0]:
            k = min(1.0, (t - r["wrong"][0]) / 0.2)
            LL = 90 * k
            d.line((x - LL, y - LL * 0.65, x + LL, y + LL * 0.65), fill=RED, width=18)
            d.line((x - LL, y + LL * 0.65, x + LL, y - LL * 0.65), fill=RED, width=18)
    countdown(img, t, r["cd"])


def intro(img, t):
    title = cached(("title",), lambda: kg.hook_sprite("FIND THE", "ODD ONE OUT!"))
    sc = min(0.9, 960 / title.width) * (1 + 0.03 * math.sin(t * 5))
    kg.place(img, title, (title.width / 2, title.height / 2), (CX, 150 if L else 230), sc, sc)
    codes = ["ch", "mx", "au", "de", "at", "ca"]
    for i, c in enumerate(codes):
        card = cached(("ic", c), lambda: F.card(flag(c, 240, 160), pad=6, r=12))
        x = CX - 340 + (i % 3) * 340
        y = (360 if L else 520) + (i // 3) * 230 + 10 * math.sin(t * 3 + i)
        s = kg.ease_out_back(min(1.0, max(0.0, (t - 0.2 - i * 0.12) / 0.3)))
        kg.place(img, card, (card.width / 2, card.height / 2), (x, y), max(0.01, s), None, 5 * math.sin(i * 2))
    ch = cached(("30r",), lambda: kg.big_chip("PART 2  ·  30 NEW ROUNDS", 46, kg.YELLOW))
    kg.place(img, ch, (ch.width / 2, ch.height / 2), (CX, 840 if L else 1000), 1.0)


def outro(img, t):
    a = kg.ease_out_back(min(1.0, (t - OUTRO_T) / 0.4))
    big = cached(("29",), lambda: kg.text_sprite("29/30", 230, kg.YELLOW, stroke=18))
    kg.place(img, big, (big.width / 2, big.height / 2), (CX, 360 if L else 380), max(0.01, a))
    l2 = cached(("kik",), lambda: kg.text_sprite("KIK'S SCORE", 80, kg.WHITE, stroke=12))
    kg.place(img, l2, (l2.width / 2, l2.height / 2), (CX, 170 if L else 200), max(0.01, a))
    ch = cached(("cy",), lambda: kg.big_chip("COMMENT YOUR SCORE!", 60, kg.YELLOW))
    kg.place(img, ch, (ch.width / 2, ch.height / 2), (CX, 580 if L else 640), 1.1 * max(0.01, a) * (1 + 0.04 * math.sin(t * 6)))


def draw(img, t, shake):
    if t >= OUTRO_T:
        outro(img, t)
    else:
        r = round_at(t)
        if r is None:
            intro(img, t)
        else:
            draw_round(img, t, r, shake)
    n = sum(1 for x in SCORE_T if x <= t)
    if ROUNDS and t >= ROUNDS[0]["t0"] and t < OUTRO_T:
        sc = cached(("sc", n), lambda: kg.big_chip(f"KIK: {n}", 34, kg.YELLOW))
        kg.place(img, sc, (sc.width / 2, sc.height / 2), (W - 230, 48) if L else (955, 84), 1.0)


def render_range(out_mp4, f0, f1):
    import scene
    LD.setup(F)
    sk, strip = (LD.sky_land() if L else F.sky()), F.ground_strip()
    talk = TALK
    ff = None
    if not os.environ.get("STILLS"):
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                               "-pix_fmt", "yuv420p", out_mp4 + ".tmp.mp4"], stdin=subprocess.PIPE)
    blinks = {"Kik": scene.blink_times(11, talk.total), "Grip": scene.blink_times(23, talk.total)}
    ground_y = H - 320
    for f in range(f0, f1):
        t = f / FPS
        img = sk.copy()
        LD.ground(img, strip, t)
        draw(img, t, 0)
        st, speaker = talk.states(t)
        d = ImageDraw.Draw(img)
        for cx in (LD.GRIP_X, LD.KIK_X):
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 70), fill=(126, 84, 48), outline=(70, 46, 26), width=4)
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 22), fill=(86, 186, 60), outline=(40, 110, 30), width=4)
        lv = talk.level(t)
        g_talk = speaker == "Grip"
        up = round_at(t) is not None and t < OUTRO_T
        gs = FC.grip_face(st["Grip"], lv if g_talk else 0, any(0 <= t - b < 0.13 for b in blinks["Grip"]),
                          (0.6, -0.8) if (up and not g_talk) else (1.0, 0.0))
        gb = 14 * abs(math.sin(t * 11)) if g_talk else 6 * abs(math.sin(t * 4))
        kg.place(img, gs, FC.grip_pivot(), (LD.GRIP_X, ground_y - (kg.GRIP_FEET - kg.GRIP_C[1]) * FC.GRIP_SCALE - gb), 1.0, 1.0,
                 3 * math.sin(t * 3))
        k_talk = speaker == "Kik"
        ks = FC.kik_face(st["Kik"], lv if k_talk else 0, any(0 <= t - b < 0.13 for b in blinks["Kik"]),
                         (-0.6, -0.8) if up else (-1.0, 0.0))
        kb = 20 * abs(math.sin(t * 10)) if k_talk else 8 * abs(math.sin(t * 5))
        kg.place(img, ks, FC.kik_pivot(), (LD.KIK_X, ground_y - kg.KIK_R * FC.KIK_SCALE - kb), 1.0, 1.0, 4 * math.sin(t * 6))
        cur = [tr for tr in talk.turns if tr["ts"] <= t < tr["ts"] + tr["du"] + 0.25]
        if cur:
            tr = cur[-1]
            ch, c0 = F.chunk_at(tr["text"], tr["ts"], tr["du"], t)
            F.draw_bubble(img, tr["who"], ch, t - c0, False, 0)
        if os.environ.get("STILLS"):
            img.convert("RGB").save(f"still_{t:06.2f}.jpg", quality=85)
            continue
        ff.stdin.write(img.convert("RGB").tobytes())
    if ff:
        ff.stdin.close()
        ff.wait()
        os.replace(out_mp4 + ".tmp.mp4", out_mp4)


def sounds():
    s = []
    for r in ROUNDS:
        s.append((r["t0"] + GAP * 0.5, "whoosh", 0.45))
        step = (COUNT - 0.5) / 5
        for k in range(5):
            s.append((r["cd"] + k * step, F.blip(), 0.42))
        s.append((r["cd"] + 5 * step, F.powerup(), 0.3))
        if r["wrong"]:
            s.append((r["wrong"][0], F.buzzer(), 0.5))
        s += [(r["reveal"], F.coin(), 0.55), (r["reveal"] + 0.02, "pop", 0.3)]
    s.append((OUTRO_T, F.powerup(), 0.5))
    return s


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "audio":
        build_audio()
    elif cmd == "still":
        for x in [float(v) for v in os.environ["STILLS"].split(",")]:
            f = int(round(x * FPS))
            render_range("still.mp4", f, f + 1)
    elif cmd == "chunk":
        i, n = int(sys.argv[2]), int(sys.argv[3])
        nf = int(round(TALK.total * FPS))
        a, b = nf * i // n, nf * (i + 1) // n
        render_range(os.path.join(HERE, f"{PFX}o2chunk_{i}.mp4"), a, b)
        print("OK chunk", i, a, b)
    elif cmd == "final":
        n = int(sys.argv[2])
        lst = os.path.join(HERE, PFX + "o2chunks.txt")
        open(lst, "w").write("".join(f"file '{PFX}o2chunk_{i}.mp4'\n" for i in range(n)))
        vid = os.path.join(HERE, PFX + "odd2_video.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
        nf = int(round(TALK.total * FPS))
        out = os.path.join(HERE, PFX + "odd2_long.mp4")
        S.mix(out, vid, TALK, nf, sounds())
        print("OK", out, round(TALK.total, 1))
