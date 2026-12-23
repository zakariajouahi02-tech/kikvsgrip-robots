#!/usr/bin/env python3
"""Kik vs Grip : tournoi de battles (16 pays, elimination directe), video longue 16:9.

  python3 tournament.py plan             -> tableau, graines, gagnants (tourn/plan.json)
  python3 tournament.py matches I N      -> rend les matchs verticaux I, I+N, I+2N ... (battle.py)
  python3 tournament.py compose          -> panneaux 16:9 + cartes + assemblage final
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/claude/kikvsgrip")
import battle as bt  # noqa: E402
import cairocffi as cairo  # noqa: E402
import kikgrip as kg  # noqa: E402

OUT = os.path.join(HERE, "tourn")
W, H, FPS, SR = 1920, 1080, 30, 44100
YEL = (255, 210, 63)
WHITE = (255, 255, 255)
R16 = [("br", "jp"), ("fr", "mx"), ("es", "hr"), ("gb-eng", "be"),
       ("ar", "ca"), ("pt", "ma"), ("de", "uy"), ("nl", "it")]
# graines choisies dans seeds_good.json (matchs serres), sans celles des 3 battles deja publiees
SEEDS = [1327, 1485, 249, 1294, 1297, 802, 722, 602,  # huitiemes
         501, 1210, 1362, 140,  # quarts
         410, 1012,  # demies
         919]  # finale
ROUNDS = ["ROUND OF 16", "QUARTER-FINALS", "SEMI-FINALS", "FINAL"]
NEXT_STAGE = ["THE QUARTER-FINALS", "THE SEMI-FINALS", "THE FINAL", None]
CROP_Y, CROP_H = 40, 1760
VW = int(round(1080 * H / CROP_H)) // 2 * 2  # largeur de la video verticale dans le 16:9
VX = (W - VW) // 2


def name(c):
    return bt.NAMES.get(c, c.upper())


def plan():
    good = {r["seed"]: r for r in json.load(open(os.path.join(HERE, "seeds_good.json")))}
    matches, pairs, k = [], list(R16), 0
    for rnd in range(4):
        winners = []
        for j, (a, b) in enumerate(pairs):
            sd = SEEDS[k]
            w = (a, b)[good[sd]["win"]]
            matches.append(dict(k=k, rnd=rnd, j=j, n=len(pairs), a=a, b=b, seed=sd, win=w, ko=good[sd]["ko"]))
            winners.append(w)
            k += 1
        pairs = [(winners[i], winners[i + 1]) for i in range(0, len(winners) - 1, 2)]
    for i, m in enumerate(matches):
        nxt = matches[i + 1] if i + 1 < len(matches) else None
        m["end1"] = (f"{name(m['win'])} GOES TO {NEXT_STAGE[m['rnd']]}!" if NEXT_STAGE[m["rnd"]]
                     else f"{name(m['win'])} IS THE CHAMPION!")
        m["end2"] = f"NEXT: {name(nxt['a'])} VS {name(nxt['b'])}" if nxt else "WHO SHOULD FIGHT NEXT?"
        m["label"] = (f"{ROUNDS[m['rnd']]}  -  MATCH {m['j'] + 1}/{m['n']}" if m["n"] > 1 else "THE FINAL")
        m["file"] = os.path.join(OUT, f"battle_{m['a']}_{m['b']}_t{m['k']:02d}.mp4")
    os.makedirs(OUT, exist_ok=True)
    json.dump(matches, open(os.path.join(OUT, "plan.json"), "w"), indent=1)
    for m in matches:
        print(m["k"], m["label"], name(m["a"]), "vs", name(m["b"]), "->", name(m["win"]), m["ko"], "s")
    print("champion :", name(matches[-1]["win"]))


def load_plan():
    return json.load(open(os.path.join(OUT, "plan.json")))


def render_matches(i0, step):
    ms = load_plan()
    for m in ms[i0::step]:
        if os.path.exists(m["file"]):
            continue
        subprocess.run(["python3", os.path.join(HERE, "battle.py"), "render", m["a"], m["b"], str(m["seed"]),
                        m["label"], m["end1"], m["end2"], f"_t{m['k']:02d}",
                        f"{name(m['a'])} VS {name(m['b'])}", "FIRST TO 10 STRINGS WINS"], cwd=OUT, check=True)
        print("OK", m["k"], flush=True)


# ---------------------------------------------------------------- dessin
_balls = {}


def ball(code, r, expr="determined", look=(0.0, 0.0)):
    key = (code, r, expr, look)
    if key not in _balls:
        bt.RB = float(r)
        bt._ball_cache.clear()
        _balls[key] = bt.ball_sprite(code, expr, look)
    return _balls[key]


def surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


rng = np.random.default_rng(11)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 2.2), rng.uniform(0, 6)) for _ in range(160)]


def stars(ctx, t=0.0):
    ctx.set_source_rgb(0, 0, 0)
    ctx.paint()
    for (x, y, r, ph) in STARS:
        ctx.set_source_rgba(1, 1, 1, 0.22 + 0.18 * math.sin(t * 2 + ph))
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()


def txt(ctx, s, size, col, x, y, maxw=None, sc=1.0, alpha=1.0, stroke=None):
    t = bt.text_surf(s, size, col, stroke if stroke is not None else max(6, size // 9))
    f = min(1.0, maxw / t.get_width()) if maxw else 1.0
    bt.put(ctx, t, x, y, sc * f, alpha)


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def pil(path_or_img, w):
    im = path_or_img
    return bt.pil2surf(im.resize((w, int(w * im.size[1] / im.size[0])), Image.Resampling.LANCZOS))


KIK = pil(kg.kik_sprite("happy", (0.4, -0.3)), 250)
GRIP = pil(kg.grip_sprite("grumpy", (-0.5, 0.0)), 190)


def save_png(surf, path):
    surf.flush()
    arr = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
    Image.fromarray(arr[:, :, [2, 1, 0]].copy()).save(path)


def panel(m, ms):
    """Fond 16:9 d'un match : tableau du tour a gauche, etapes et mascottes a droite."""
    s, ctx = surface()
    stars(ctx)
    # cadre de la video
    ctx.set_source_rgba(1, 1, 1, 0.12)
    rrect(ctx, VX - 10, -20, VW + 20, H + 40, 18)
    ctx.fill()
    # gauche : le tour en cours
    rnd = [x for x in ms if x["rnd"] == m["rnd"]]
    txt(ctx, ROUNDS[m["rnd"]], 60, YEL, VX / 2, 70, maxw=VX - 60)
    n = len(rnd)
    gap = 112
    y0 = 170 + (8 - n) * gap / 2 if n > 1 else 520
    for i, x in enumerate(rnd):
        y = y0 + i * gap
        cur, done = x["k"] == m["k"], x["k"] < m["k"]
        if cur:
            ctx.set_source_rgba(1, 0.82, 0.25, 0.22)
            rrect(ctx, 22, y - 46, VX - 44, 92, 22)
            ctx.fill()
            ctx.set_source_rgb(1, 0.82, 0.25)
            ctx.set_line_width(4)
            rrect(ctx, 22, y - 46, VX - 44, 92, 22)
            ctx.stroke()
        for side, code, bx, nx in ((0, x["a"], 62, 185), (1, x["b"], VX - 62, VX - 185)):
            lost = done and x["win"] != code
            al = 0.3 if lost else 1.0
            bt.put(ctx, ball(code, 30), bx, y, 1.0, al)
            col = YEL if (done and not lost) else WHITE
            txt(ctx, name(code), 34, col, nx, y, maxw=180, alpha=al)
        txt(ctx, "VS", 30, YEL, VX / 2, y, alpha=0.9)
    # droite : etapes
    cx = VX + VW + (W - VX - VW) / 2
    txt(ctx, f"MATCH {m['k'] + 1} / {len(ms)}", 56, YEL, cx, 70)
    for i, r in enumerate(ROUNDS):
        y = 175 + i * 92
        w = 400
        if i < m["rnd"]:
            fill, tc = (0.16, 0.55, 0.3, 1), WHITE
        elif i == m["rnd"]:
            fill, tc = (1, 0.82, 0.25, 1), (20, 20, 20)
        else:
            fill, tc = (1, 1, 1, 0.12), (150, 150, 150)
        ctx.set_source_rgba(*fill)
        rrect(ctx, cx - w / 2, y - 34, w, 68, 34)
        ctx.fill()
        t = bt.text_surf(r, 38, tc, 0)
        bt.put(ctx, t, cx, y, min(1.0, (w - 40) / t.get_width()))
    txt(ctx, "WHO WINS?", 86, WHITE, cx, 600, maxw=560)
    txt(ctx, "PICK YOUR WINNER!", 42, YEL, cx, 690, maxw=560)
    bt.put(ctx, KIK, cx - 110, 880)
    bt.put(ctx, GRIP, cx + 140, 870)
    txt(ctx, "KIK VS GRIP", 36, (180, 180, 180), cx, 1040, stroke=0)
    path = os.path.join(OUT, f"panel_{m['k']:02d}.png")
    save_png(s, path)
    return path


def ease(x):
    return bt.ease_back(max(0.0, min(1.0, x)))


def card_frames(kind, ms, dur):
    """Cartes plein ecran animees : intro, annonce d'un tour, champion."""
    n = int(dur * FPS)
    champ = ms[-1]["win"]
    conf = [(rng.uniform(0, W), rng.uniform(-H, 0), rng.uniform(80, 260), rng.uniform(0, 6), rng.integers(0, 4))
            for _ in range(140)]
    palette = [(1, 0.82, 0.25), (0.95, 0.3, 0.35), (0.3, 0.75, 1), (0.4, 0.9, 0.5)]
    for fi in range(n):
        t = fi / FPS
        s, ctx = surface()
        stars(ctx, t)
        if kind == "intro":
            txt(ctx, "16 COUNTRIES.", 120, WHITE, W / 2, 120, sc=0.7 + 0.3 * ease(t / 0.4))
            if t > 0.35:
                txt(ctx, "1 CHAMPION.", 120, YEL, W / 2, 255, sc=0.7 + 0.3 * ease((t - 0.35) / 0.4))
            teams = [c for p in R16 for c in p]
            for i, c in enumerate(teams):
                row, col = divmod(i, 8)
                x = 210 + col * 214
                y = 470 + row * 250
                k = ease((t - 0.7 - i * 0.12) / 0.35)
                if k > 0.02:
                    bt.put(ctx, ball(c, 62), x, y, k)
                    txt(ctx, name(c), 30, WHITE, x, y + 100, maxw=200, alpha=min(1.0, k))
            if t > 3.0:
                a = min(1.0, (t - 3.0) / 0.4)
                txt(ctx, "FIRST TO 10 STRINGS WINS", 58, YEL, W / 2, 880, alpha=a)
                txt(ctx, "TOUCH THE WALL = +1 STRING   ·   CROSS A STRING = CUT IT", 40, WHITE, W / 2, 960,
                    alpha=a, maxw=1700)
            if t > 4.2:
                txt(ctx, "WHO WILL WIN IT ALL?", 64, WHITE, W / 2, 1035, sc=0.8 + 0.2 * ease((t - 4.2) / 0.4))
        elif kind.startswith("round"):
            rnd = int(kind[5:])
            rm = [x for x in ms if x["rnd"] == rnd]
            txt(ctx, ROUNDS[rnd], 130, YEL, W / 2, 150, sc=0.6 + 0.4 * ease(t / 0.4))
            gap = 105 if len(rm) == 8 else (150 if len(rm) > 1 else 0)
            y0 = 300 if len(rm) == 8 else 560 - (len(rm) - 1) * gap / 2
            for i, x in enumerate(rm):
                y = y0 + i * gap
                k = ease((t - 0.5 - i * 0.25) / 0.35)
                if k <= 0.02:
                    continue
                rr = 80 if len(rm) <= 2 else (52 if len(rm) == 4 else 40)
                bt.put(ctx, ball(x["a"], rr), W / 2 - 560, y, k)
                bt.put(ctx, ball(x["b"], rr), W / 2 + 560, y, k)
                txt(ctx, f"{name(x['a'])}   VS   {name(x['b'])}", 72 if len(rm) <= 2 else (60 if len(rm) == 4 else 52), WHITE, W / 2, y,
                    sc=k, maxw=900)
            if len(rm) == 1 and t > 1.4:
                txt(ctx, "ONE STRING AWAY FROM GLORY", 54, YEL, W / 2, 820, alpha=min(1.0, (t - 1.4) / 0.4))
        elif kind == "champion":
            for (cx0, cy0, sp, ph, ci) in conf:
                y = cy0 + sp * t
                if y > H + 20:
                    continue
                x = cx0 + 30 * math.sin(t * 2 + ph)
                ctx.save()
                ctx.translate(x, y)
                ctx.rotate(t * 3 + ph)
                ctx.set_source_rgb(*palette[ci])
                ctx.rectangle(-9, -5, 18, 10)
                ctx.fill()
                ctx.restore()
            txt(ctx, "CHAMPION!", 140, YEL, W / 2, 130, sc=0.6 + 0.4 * ease(t / 0.4))
            k = ease((t - 0.3) / 0.5)
            if k > 0.02:
                bt.put(ctx, ball(champ, 190, "cheer"), W / 2, 500 + 10 * math.sin(t * 4), k)
                txt(ctx, name(champ), 100, WHITE, W / 2, 790, sc=k)
            if t > 1.8:
                a = min(1.0, (t - 1.8) / 0.4)
                txt(ctx, "WHO SHOULD FIGHT NEXT? TELL US IN THE COMMENTS", 50, WHITE, W / 2, 925, alpha=a, maxw=1750)
            if t > 2.6:
                pulse = 1 + 0.05 * math.sin((t - 2.6) * 8)
                txt(ctx, "SUBSCRIBE FOR MORE BATTLES", 62, YEL, W / 2, 1015, sc=pulse, alpha=min(1.0, (t - 2.6) / 0.4))
        s.flush()
        yield bytes(s.get_data())


def card_audio(kind, dur):
    n = int(dur * SR)
    out = np.zeros(n)
    t = np.arange(n) / SR

    def add(sig, at, g):
        a = int(at * SR)
        b = min(n, a + len(sig))
        if a < n:
            out[a:b] += sig[:b - a] * g

    def kick():
        L = int(0.25 * SR)
        s = np.arange(L) / SR
        f = 40 + 90 * np.exp(-s * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s * 12)

    def tone(m, L=0.35):
        L = int(L * SR)
        s = np.arange(L) / SR
        f = 440 * 2 ** ((m - 69) / 12)
        return (np.sin(2 * np.pi * f * s) + 0.3 * np.sin(4 * np.pi * f * s)) * np.exp(-s * 5)

    beat = 60 / 104
    for i in range(int(dur / beat) + 1):
        add(kick(), i * beat, 0.5)
        add(np.random.default_rng(i).normal(0, 1, int(0.04 * SR)) * np.exp(-np.arange(int(0.04 * SR)) / SR * 90),
            i * beat + beat / 2, 0.08)
    notes = {"intro": [60, 64, 67, 72], "champion": [72, 76, 79, 84, 88]}.get(kind, [62, 66, 69, 74])
    for j, m in enumerate(notes):
        add(tone(m), 0.3 + j * 0.15, 0.22)
    if kind == "champion":
        for j, m in enumerate([72, 76, 79, 84]):
            add(tone(m, 1.2), 2.0 + j * 0.02, 0.12)
    out *= np.minimum(1.0, (n - np.arange(n)) / (0.4 * SR))
    out /= max(1.0, np.abs(out).max() / 0.85)
    return out


ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-ac", "2"]


def make_card(kind, ms, dur, path):
    import soundfile as sf
    wav = path.replace(".mp4", ".wav")
    sf.write(wav, card_audio(kind, dur), SR)
    tmp = path.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a"] + ENC +
                         ["-shortest", tmp], stdin=subprocess.PIPE)
    for fr in card_frames(kind, ms, dur):
        p.stdin.write(fr)
    p.stdin.close()
    assert p.wait() == 0
    os.replace(tmp, path)


def compose_match(m, ms):
    bg = panel(m, ms)
    out = os.path.join(OUT, f"seg_m{m['k']:02d}.mp4")
    tmp = out.replace(".mp4", ".tmp.mp4")
    fc = (f"[1:v]crop=1080:{CROP_H}:0:{CROP_Y},scale={VW}:{H}:flags=lanczos[v];"
          f"[0:v][v]overlay={VX}:0:shortest=1,format=yuv420p[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", bg, "-i", m["file"],
                    "-filter_complex", fc, "-map", "[o]", "-map", "1:a"] + ENC + ["-shortest", tmp], check=True)
    os.replace(tmp, out)
    return out


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def compose(only=None):
    ms = load_plan()
    segs, chapters, pos = [], [], 0.0

    def add(path, title=None):
        nonlocal pos
        if title:
            chapters.append((pos, title))
        segs.append(path)
        pos += dur(path)

    jobs = [("intro", 7.0)] + [(f"round{r}", 4.0) for r in range(4)] + [("champion", 8.0)]
    cards = {}
    for kind, d in jobs:
        path = os.path.join(OUT, f"card_{kind}.mp4")
        if only in (None, "cards") and not os.path.exists(path):
            make_card(kind, ms, d, path)
        cards[kind] = path
    if only == "cards":
        return
    add(cards["intro"], "Intro: 16 countries, 1 champion")
    for r in range(4):
        rm = [x for x in ms if x["rnd"] == r]
        add(cards[f"round{r}"], ROUNDS[r].title().replace("Of", "of"))
        for m in rm:
            seg = os.path.join(OUT, f"seg_m{m['k']:02d}.mp4")
            if not os.path.exists(seg):
                compose_match(m, ms)
            add(seg)
    add(cards["champion"], "The champion")
    lst = os.path.join(OUT, "segs.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in segs))
    final = os.path.join(HERE, "Kik vs Grip - Country Battle Tournament (16x9).mp4")
    tmp = final.replace(".mp4", ".tmp.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, final)
    json.dump([(round(p, 1), t) for p, t in chapters], open(os.path.join(OUT, "chapters.json"), "w"))
    for p, t in chapters:
        print(f"{int(p // 60)}:{int(p % 60):02d} {t}")
    print("OK", final, round(pos, 1), "s")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        plan()
    elif cmd == "matches":
        render_matches(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "panel":
        ms = load_plan()
        panel(ms[int(sys.argv[2])], ms)
    elif cmd == "cards":
        compose("cards")
    elif cmd == "segs":
        ms = load_plan()
        for m in ms[int(sys.argv[2])::int(sys.argv[3])]:
            compose_match(m, ms)
            print("seg", m["k"], flush=True)
    elif cmd == "compose":
        compose()
