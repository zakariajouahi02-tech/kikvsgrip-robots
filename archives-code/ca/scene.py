"""Moteur commun des videos Kik et Grip parlees : voix, phrases, emotions, bouche, bulles, rendu, son.

Une video = une liste de repliques (qui, texte avec [tags]) + le minutage vidIQ + une fonction draw(img, t, shake)
qui dessine le decor du moment. Le moteur ajoute le sol, les personnages, les bulles, l'accroche et la boucle.
"""
import math
import os
import re
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/kikvsgrip")
sys.path.insert(0, "/home/claude/proto/ff")
sys.path.insert(0, "/home/claude/proto/en")
import kikgrip as kg  # noqa: E402
import flags_in_flag as F  # noqa: E402
import faces as FC  # noqa: E402

W, H, FPS = 1080, 1920, 30
SR = kg.SR
LOOP_F = 14
TAG = re.compile(r"\[([^\]]+)\]\s*")
CACHE = {}


def cached(key, fn):
    if key not in CACHE:
        CACHE[key] = fn()
    return CACHE[key]


def txt(s, size, col=kg.WHITE, stroke=10):
    return cached(("t", s, size, col, stroke), lambda: kg.text_sprite(s, size, col, stroke=stroke))


def parse(raw):
    tags, clean, pos = [], "", 0
    for m in TAG.finditer(raw):
        clean += raw[pos:m.start()]
        tags.append((len(clean), m.group(1).strip().lower()))
        pos = m.end()
    clean += raw[pos:]
    return " ".join(clean.split()), tags


def split_phrases(clean):
    return [p for p in re.split(r"(?<=[.!?:])\s+", clean) if p]


def envelope(v, hop=0.01):
    n = int(hop * SR)
    m = len(v) // n
    return np.sqrt((v[: m * n].reshape(m, n) ** 2).mean(axis=1))


def voiced_runs(env, t0, t1, thr, hop=0.01):
    a, b = int(t0 / hop), int(t1 / hop)
    seg = env[a:b] > thr
    runs, i = [], 0
    while i < len(seg):
        if seg[i]:
            j = i
            while j < len(seg) and seg[j]:
                j += 1
            runs.append([(a + i) * hop, (a + j) * hop])
            i = j
        else:
            i += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < 0.10:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    out = [r for r in merged if r[1] - r[0] >= 0.06]
    while len(out) > 1 and out[-1][0] > b * hop - 0.3 and out[-1][1] - out[-1][0] < 0.25:
        out.pop()
    return out


class Talk:
    def __init__(self, mp3, lines, timing, react=None):
        self.voice = F.load_voice(mp3)
        self.env = envelope(self.voice)
        thr = 0.08 * np.percentile(self.env[self.env > 0.01], 95)
        self.p95 = np.percentile(self.env[self.env > thr], 95)
        self.react = react or {}
        self.turns = []
        for i, ((ts, du), (who, raw)) in enumerate(zip(timing, lines)):
            clean, tags = parse(raw)
            ph = split_phrases(clean)
            runs = voiced_runs(self.env, ts, ts + du, thr)
            while len(runs) > len(ph):
                gaps = [runs[k + 1][0] - runs[k][1] for k in range(len(runs) - 1)]
                k = int(np.argmin(gaps))
                runs[k][1] = runs[k + 1][1]
                del runs[k + 1]
            if len(runs) == len(ph):
                starts = [r[0] for r in runs]
            else:
                v0 = runs[0][0] if runs else ts
                v1 = runs[-1][1] if runs else ts + du
                tot = sum(len(p) for p in ph)
                starts, acc = [], 0
                for p in ph:
                    starts.append(v0 + (v1 - v0) * acc / tot)
                    acc += len(p)
            emo = []
            for pos, tg in tags:
                acc, k = 0, 0
                for k, p in enumerate(ph):
                    if pos <= acc + len(p):
                        break
                    acc += len(p) + 1
                emo.append((ts if pos == 0 else starts[k], tg))
            self.turns.append(dict(i=i, who=who, ts=ts, du=du, text=clean, phrases=ph, starts=starts, emo=emo))
        self.total = len(self.voice) / SR + 0.55

    def T(self, i, sub=None):
        tr = self.turns[i]
        if sub is None:
            return tr["ts"]
        for p, s in zip(tr["phrases"], tr["starts"]):
            if sub.lower() in p.lower():
                return s
        raise KeyError(sub)

    def level(self, t):
        i = int(t / 0.01)
        if i >= len(self.env):
            return 0
        r = self.env[max(0, i - 1): i + 3].mean() / self.p95
        return 0 if r < 0.12 else (1 if r < 0.35 else (2 if r < 0.65 else 3))

    def states(self, t):
        cur = [tr for tr in self.turns if tr["ts"] <= t < tr["ts"] + tr["du"] + 0.2]
        last = [tr for tr in self.turns if tr["ts"] <= t]
        st = {"Kik": "happy", "Grip": "grumpy"}
        speaker = None
        ref = cur[-1] if cur else (last[-1] if last else None)
        if ref:
            who = ref["who"]
            other = "Grip" if who == "Kik" else "Kik"
            tag = None
            for te, tg in ref["emo"]:
                if t >= te:
                    tag = tg
            if who == "Kik":
                st[who] = FC.KIK_TAGS.get(tag, "excited") if tag else "happy"
            else:
                st[who] = FC.GRIP_TAGS.get(tag, "smug") if tag else "smug"
            st[other] = self.react.get(ref["i"], st[other])
            if cur:
                speaker = who
        return st, speaker


def blink_times(seed, total):
    rng = np.random.default_rng(seed)
    out, t = [], rng.uniform(0.8, 2.0)
    while t < total:
        out.append(t)
        t += rng.uniform(2.2, 4.6)
    return out


def render(out_mp4, talk, draw, hook=None, hook_end=0.0, rage=None, kik_look_up=lambda t: False,
           grip_look_up=lambda t: False):
    """hook = (ligne1, ligne2) affichee des la premiere image jusqu'a hook_end ; rage = (debut, fin)."""
    sk = F.sky()
    strip = F.ground_strip()
    tmp = out_mp4 + ".video.mp4"
    stills = [float(x) for x in os.environ.get("STILLS", "").split(",") if x]
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                               f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    nf = int(round(talk.total * FPS))
    frames = [int(round(x * FPS)) for x in stills] if stills else range(nf)
    if stills and 0 not in frames:
        frames = [0] + list(frames)
    first = [None]
    blinks = {"Kik": blink_times(11, talk.total), "Grip": blink_times(23, talk.total)}
    ground_y = H - 320
    for f in frames:
        t = f / FPS
        img = sk.copy()
        shake = 0
        raging = rage and rage[0] <= t < rage[1]
        if rage and rage[0] <= t < rage[0] + 1.6:
            shake = 14 * math.sin(t * 70) * math.exp(-(t - rage[0]) * 1.5)
        off = int(t * 260) % (strip.width - W)
        sl = strip.crop((off, 0, off + W, 520))
        img.paste(sl, (0, H - 520), sl)
        draw(img, t, shake)
        st, speaker = talk.states(t)
        d = ImageDraw.Draw(img)
        for cx in (230, 840):
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 70), fill=(126, 84, 48), outline=(70, 46, 26),
                        width=4)
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 22), fill=(86, 186, 60), outline=(40, 110, 30),
                        width=4)
        lv = talk.level(t)
        g_talk = speaker == "Grip"
        glook = (0.6, -0.8) if (not g_talk and grip_look_up(t)) else (1.0, 0.0)
        gs = FC.grip_face(st["Grip"], lv if g_talk else 0, any(0 <= t - b < 0.13 for b in blinks["Grip"]), glook)
        gb = (14 * abs(math.sin(t * 11)) if g_talk else 6 * abs(math.sin(t * 4))) + \
             (40 * abs(math.sin(t * 18)) if raging else 0)
        kg.place(img, gs, FC.grip_pivot(),
                 (230 + shake, ground_y - (kg.GRIP_FEET - kg.GRIP_C[1]) * FC.GRIP_SCALE - gb), 1.0, 1.0,
                 (8 * math.sin(t * 20) if raging else 3 * math.sin(t * 3)))
        k_talk = speaker == "Kik"
        klook = (-0.6, -0.8) if (k_talk and kik_look_up(t)) else (-1.0, 0.0)
        ks = FC.kik_face(st["Kik"], lv if k_talk else 0, any(0 <= t - b < 0.13 for b in blinks["Kik"]), klook)
        kb = 20 * abs(math.sin(t * 10)) if k_talk else 8 * abs(math.sin(t * 5))
        if st["Kik"] == "laugh" and not k_talk:
            kb += 10 * abs(math.sin(t * 16))
        kg.place(img, ks, FC.kik_pivot(), (840 + shake, ground_y - kg.KIK_R * FC.KIK_SCALE - kb), 1.0, 1.0,
                 4 * math.sin(t * 6))
        if hook and t < hook_end:
            hk = cached(("hook", hook), lambda: kg.hook_sprite(*hook))
            if f < 6:
                hs = 1 + 0.14 * (1 - kg.ease_out(f / 6))
            elif t > hook_end - 0.2:
                hs = max(0.01, (hook_end - t) / 0.2)
            else:
                hs = 1 + 0.03 * math.sin((f - 6) * 0.6)
            sc = min(0.8, 900 / hk.width)
            kg.place(img, hk, (hk.width / 2, hk.height / 2), (540, 905), sc * hs, sc * hs)
        cur = [tr for tr in talk.turns if tr["ts"] <= t < tr["ts"] + tr["du"] + 0.25]
        if cur:
            tr = cur[-1]
            ch, c0 = F.chunk_at(tr["text"], tr["ts"], tr["du"], t)
            F.draw_bubble(img, tr["who"], ch, t - c0, bool(raging) and tr["who"] == "Grip", shake)
        if f == 0:
            first[0] = img.convert("RGB")
        if first[0] is not None and f >= nf - LOOP_F:
            k = kg.ease_in_out((f - (nf - LOOP_F) + 1) / (LOOP_F + 1))
            bx = -330 + (W + 660) * k
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).polygon([(-10, -10), (bx + 260, -10), (bx - 260, H + 10), (-10, H + 10)], fill=255)
            o = img.convert("RGB")
            o.paste(first[0], (0, 0), mask)
            ImageDraw.Draw(o).polygon([(bx + 250, -10), (bx + 300, -10), (bx - 220, H + 10), (bx - 270, H + 10)],
                                      fill=(255, 255, 255))
            img = o
        if stills:
            img.convert("RGB").save(f"still_{t:06.2f}.jpg", quality=85)
            continue
        ff.stdin.write(img.convert("RGB").tobytes())
    if ff:
        ff.stdin.close()
        ff.wait()
    return tmp, nf


def mix(out_mp4, vid, talk, nf, sounds):
    """sounds = liste (temps, son, volume) ; son = nom kg ('pop', 'whoosh'...) ou tableau numpy."""
    syn = kg.Synth()
    S = syn.sfx()
    n = int(nf / FPS * SR) + SR
    m = np.zeros(n)
    for sec, sig, gain in sounds:
        if isinstance(sig, str):
            sig = S[sig]
        i = int(sec * SR)
        j = min(n, i + len(sig))
        if j > i:
            m[i:j] += gain * sig[: j - i]
    mu = F.parkour_music(nf / FPS)
    fade = np.minimum(1, np.arange(len(mu)) / (0.3 * SR)) * np.minimum(1, (len(mu) - np.arange(len(mu))) / (0.6 * SR))
    m[: len(mu)] += 0.15 * mu * fade
    v = talk.voice[:n]
    m[: len(v)] += 0.95 * v
    m = syn.norm(np.tanh(m * 1.05), 0.92)[: int(nf / FPS * SR)]
    pcm = (m * 32767).astype(np.int16)
    wav = out_mp4 + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(pcm[:, None], 2, axis=1).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a",
                    "160k", "-shortest", out_mp4], check=True)
    os.remove(wav)
