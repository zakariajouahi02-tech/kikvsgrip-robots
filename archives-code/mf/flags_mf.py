#!/usr/bin/env python3
"""Kik et Grip : Find the flags hidden in the flag of Mexico / France (environ 17 et 23 s).
Usage : python3 flags_mf.py mexico|france [sortie.mp4]  (STILLS=t1,t2 pour des images de controle)."""
import os
import sys

from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/proto/ca")
sys.path.insert(0, HERE)
import scene as S  # noqa: E402
import mf_art as A  # noqa: E402
import mf_script as MS  # noqa: E402

kg, F = S.kg, S.F
BW, BH = 840, 420
CY = 180 + BH / 2 + 10


def ramp(t, t0, dur):
    return kg.ease_in_out(min(1.0, max(0.0, (t - t0) / dur)))


def pop(t, t0, dur=0.4):
    return kg.ease_out_back(min(1.0, max(0.0, (t - t0) / dur))) if t > t0 else 0.0


def chip(img, label, shake):
    c = S.cached(("chip", label), lambda: kg.tag_chip(label))
    kg.place(img, c, (c.width / 2, c.height / 2), (540 + shake, 92), 1.45)


def big(img, key, fn, shake):
    fl = S.cached(("big",) + key, lambda: F.card(fn()))
    kg.place(img, fl, (fl.width / 2, fl.height / 2), (540 + shake, CY))


def found_row(img, t, found, minis):
    mw, mh, gap = 190, 127, 20
    shown = [f for f in found if t >= f[0]]
    n = len(shown)
    for i, (t0, key, label) in enumerate(shown):
        x = 540 - (n * mw + (n - 1) * gap) / 2 + i * (mw + gap) + mw / 2
        y = CY + BH / 2 + 110
        s = kg.ease_out_back(min(1.0, (t - t0) / 0.3))
        mf = S.cached(("mini", key), lambda: F.card(minis[key](mw, mh), pad=6, r=12))
        kg.place(img, mf, (mf.width / 2, mf.height / 2), (x, y), max(0.01, s))
        lb = S.txt(label, 38, kg.WHITE, 8)
        fit = min(1.0, (mw + gap - 10) / lb.width)
        kg.place(img, lb, (lb.width / 2, lb.height / 2), (x, y + 95), max(0.01, s * fit))


def brush(img, t, t0, dur, band_x):
    """Petit pinceau qui descend le long de la bande pendant qu'elle se repeint."""
    if not (t0 <= t < t0 + dur + 0.15):
        return
    k = min(1.0, (t - t0) / dur)
    d = ImageDraw.Draw(img)
    x = 540 - BW / 2 + band_x * BW
    y = CY - BH / 2 + k * BH
    d.rounded_rectangle((x - 12, y - 120, x + 12, y - 30), 8, fill=(150, 95, 45), outline=(70, 40, 15), width=4)
    d.rectangle((x - 22, y - 34, x + 22, y - 8), fill=(190, 190, 200), outline=(70, 70, 80), width=4)
    d.polygon([(x - 22, y - 10), (x + 22, y - 10), (x + 14, y + 18), (x - 14, y + 18)], fill=(40, 30, 20))


def turn_arrow(img, t, t0, back=False):
    if t0 <= t < t0 + 0.9:
        d = ImageDraw.Draw(img)
        a0 = (90 if back else -90) * ramp(t, t0, 0.6)
        if back:
            d.arc((540 - 270, CY - 270, 540 + 270, CY + 270), a0 + 140, a0 + 200, fill=kg.YELLOW, width=14)
        else:
            d.arc((540 - 270, CY - 270, 540 + 270, CY + 270), a0 - 40, a0 + 20, fill=kg.YELLOW, width=14)


# ---------------------------------------------------------------- Mexique
def mexico_video():
    timing = [(0, 3.424), (3.424, 3.136), (6.56, 2.0), (8.56, 3.04), (11.6, 1.92), (13.52, 1.2), (14.72, 1.76)]
    talk = S.Talk(os.path.join(HERE, "voice_mexico.mp3"), MS.MEXICO, timing,
                  react={1: "annoyed", 3: "annoyed", 5: "surprised", 6: "laugh"})
    T = talk.T
    t_eagle = T(1, "Remove the eagle") + 0.3
    t_italy = T(1, "Italy")
    t_paint = T(3, "Paint the red orange") + 0.15
    t_ireland = T(3, "Ireland")
    t_both = T(4) + 0.5
    t_nigeria = T(5)
    rage = T(6) + 0.1
    t_back = rage + 0.75
    found = [(t_italy, "italy", "ITALY"), (t_ireland, "ireland", "IRELAND"), (t_nigeria, "nigeria", "NIGERIA")]
    minis = {"italy": A.italy, "ireland": A.ireland, "nigeria": A.nigeria}
    paint_dur = max(0.5, t_ireland - t_paint - 0.05)
    both_dur = max(0.4, t_nigeria - t_both - 0.05)

    def draw(img, t, shake):
        chip(img, "FIND THE FLAGS IN MEXICO", shake)
        eg = 1 - ramp(t, t_eagle, 0.35)
        k_it = ramp(t, t_eagle, 0.5)
        green = A.lerp(A.MX_GREEN, A.IT_GREEN, k_it)
        red = A.lerp(A.MX_RED, A.IT_RED, k_it)
        cols = [green, A.WHITE, red]
        wipe = None
        if t >= t_paint:
            kp = min(1.0, (t - t_paint) / paint_dur)
            cols = [A.lerp(green, A.IE_GREEN, kp), A.WHITE, red]
            wipe = (2, A.IE_ORANGE, kp)
        if t >= t_paint + paint_dur:
            cols, wipe = [A.IE_GREEN, A.WHITE, A.IE_ORANGE], None
        if t >= t_both:
            kb = min(1.0, (t - t_both) / both_dur)
            cols = [A.lerp(A.IE_GREEN, A.NG_GREEN, kb), A.WHITE, A.IE_ORANGE]
            wipe = (2, A.NG_GREEN, kb)
            if kb >= 1:
                cols, wipe = [A.NG_GREEN, A.WHITE, A.NG_GREEN], None
        if t >= t_back:
            kr = ramp(t, t_back, 0.35)
            cols = [A.lerp(A.NG_GREEN, A.MX_GREEN, kr), A.WHITE, A.lerp(A.NG_GREEN, A.MX_RED, kr)]
            wipe = None
            eg = pop(t, t_back + 0.1, 0.4)
        wk = None if wipe is None else (wipe[0], wipe[1], round(wipe[2], 2))
        key = ("mx", cols[0], cols[2], wk, round(eg, 2))
        big(img, key, lambda: A.tricolor(BW, BH, cols, 0, wk, eg), shake)
        found_row(img, t, found, minis)
        brush(img, t, t_paint, paint_dur, 5 / 6)
        brush(img, t, t_both, both_dur, 5 / 6)

    def sounds():
        s = [(t_eagle, "whoosh", 0.45), (t_paint, F.blip(), 0.4), (t_both, F.blip(), 0.4), (rage, F.buzzer(), 0.6),
             (rage, "scratch", 0.4), (t_back + 0.1, "pop", 0.5), (t_back + 0.1, "whoosh", 0.35)]
        for t0, _, _ in found:
            s += [(t0, F.coin(), 0.55), (t0 + 0.02, "pop", 0.25)]
        return s

    return talk, draw, sounds, rage, T(1)


# ---------------------------------------------------------------- Mexique v2 (selon la regle)
def mexico2_video():
    timing = [(0, 4.64), (4.64, 3.12), (7.76, 2.08), (9.84, 2.64), (12.48, 2.16), (14.64, 4.0), (18.64, 1.84)]
    talk = S.Talk(os.path.join(HERE, "voice_mexico2.mp3"), MS.MEXICO2, timing,
                  react={1: "annoyed", 3: "surprised", 5: "annoyed", 6: "laugh"})
    T = talk.T
    t_eagle = T(1, "Remove the eagle") + 0.3
    t_italy = T(1, "Italy")
    t_turn = T(3, "Now turn it") + 0.15
    t_hun = T(3, "Hungary")
    t_back = timing[5][0] + 0.1
    t_ire = timing[5][0] + timing[5][1] - 0.85
    t_paint = t_back + 0.65
    rage = T(6) + 0.05
    found = [(t_italy, "italy", "ITALY"), (t_hun, "hungary", "HUNGARY"), (t_ire, "ireland", "IRELAND")]
    minis = {"italy": A.italy, "hungary": A.hungary, "ireland": A.ireland}
    paint_dur = max(0.5, t_ire - t_paint - 0.05)

    def draw(img, t, shake):
        chip(img, "FIND THE FLAGS IN MEXICO", shake)
        eg = 1 - ramp(t, t_eagle, 0.35)
        k_it = ramp(t, t_eagle, 0.5)
        cols = [A.lerp(A.MX_GREEN, A.IT_GREEN, k_it), A.WHITE, A.lerp(A.MX_RED, A.IT_RED, k_it)]
        ang = 90 * ramp(t, t_turn, 0.6)
        if t >= t_back:
            ang = 90 - 90 * ramp(t, t_back, 0.5)
        wipe = None
        if t >= t_paint:
            kp = min(1.0, (t - t_paint) / paint_dur)
            wipe = (2, A.IE_ORANGE, kp) if kp < 1 else None
            if kp >= 1:
                cols = [cols[0], A.WHITE, A.IE_ORANGE]
        wk = None if wipe is None else (wipe[0], wipe[1], round(wipe[2], 2))
        key = ("mx2", cols[0], cols[2], round(ang, 1), wk, round(eg, 2))
        big(img, key, lambda: A.tricolor(BW, BH, cols, ang, wk, eg), shake)
        found_row(img, t, found, minis)
        turn_arrow(img, t, t_turn)
        turn_arrow(img, t, t_back, back=True)
        brush(img, t, t_paint, paint_dur, 5 / 6)
        if t >= rage + 0.25:
            mw, gap = 190, 20
            x = 540 - (3 * mw + 2 * gap) / 2 + 2 * (mw + gap) + mw / 2
            y = CY + BH / 2 + 110
            kx = kg.ease_out_back(min(1.0, (t - rage - 0.25) / 0.3))
            d = ImageDraw.Draw(img)
            r = 80 * kx
            d.line((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(225, 30, 40), width=16)
            d.line((x - r, y + r * 0.7, x + r, y - r * 0.7), fill=(225, 30, 40), width=16)
            if kx > 0.5:
                ch = S.txt("CHEAT!", 46, (255, 70, 70), 9)
                kg.place(img, ch, (ch.width / 2, ch.height / 2), (x, y - 95), 1.0)

    def sounds():
        s = [(t_eagle, "whoosh", 0.45), (t_turn, "whoosh", 0.5), (t_back, "whoosh", 0.45), (t_paint, F.blip(), 0.4),
             (rage, F.buzzer(), 0.6), (rage, "scratch", 0.4), (rage + 0.25, "pop", 0.5)]
        for t0, _, _ in found:
            s += [(t0, F.coin(), 0.55), (t0 + 0.02, "pop", 0.25)]
        return s

    return talk, draw, sounds, rage, T(1)


# ---------------------------------------------------------------- France
def france_video():
    timing = [(0, 3.76), (3.76, 2.52), (6.28, 1.08), (7.36, 2.8), (10.16, 1.44), (11.6, 6.48), (18.08, 1.84),
              (19.92, 1.2), (21.12, 1.92)]
    talk = S.Talk(os.path.join(HERE, "voice_france.mp3"), MS.FRANCE, timing,
                  react={1: "annoyed", 3: "surprised", 5: "annoyed", 6: "curious", 7: "sigh", 8: "laugh"})
    T = talk.T
    t_turn = T(1, "Turn it") + 0.15
    t_nl = T(1, "Netherlands")
    t_light = T(3, "Lighter blue") + 0.15
    t_lu = T(3, "Luxembourg")
    t_back = T(5, "Turn it back") + 0.15
    t_paint = T(5, "paint the white yellow") + 0.15
    t_ro = T(5, "Romania")
    t_chad = T(6) + 0.45
    rage = T(8) + 0.1
    found = [(t_nl, "nl", "NETHERLANDS"), (t_lu, "lu", "LUXEMBOURG"), (t_ro, "ro", "ROMANIA"), (t_chad, "td", "CHAD")]
    minis = {"nl": A.netherlands, "lu": A.luxembourg, "ro": A.romania, "td": A.chad}
    light_dur = max(0.5, t_lu - t_light - 0.05)
    paint_dur = max(0.5, t_ro - t_paint - 0.05)

    def draw(img, t, shake):
        chip(img, "FIND THE FLAGS IN FRANCE", shake)
        ang = 90 * ramp(t, t_turn, 0.6)
        k_nl = ramp(t, t_turn, 0.6)
        b0 = A.lerp(A.FR_BLUE, A.NL_BLUE, k_nl)
        b2 = A.lerp(A.FR_RED, A.NL_RED, k_nl)
        if t >= t_light:
            kl = min(1.0, (t - t_light) / light_dur)
            b0 = A.lerp(A.NL_BLUE, A.LU_BLUE, kl)
            b2 = A.lerp(A.NL_RED, A.LU_RED, kl)
        mid, wipe = A.WHITE, None
        if t >= t_back:
            ang = 90 - 90 * ramp(t, t_back, 0.6)
            kb = ramp(t, t_back, 0.6)
            b0 = A.lerp(A.LU_BLUE, A.RO_BLUE, kb)
            b2 = A.lerp(A.LU_RED, A.RO_RED, kb)
        if t >= t_paint:
            kp = min(1.0, (t - t_paint) / paint_dur)
            wipe = (1, A.RO_YELLOW, kp) if kp < 1 else None
            if kp >= 1:
                mid = A.RO_YELLOW
        if t >= t_chad:
            kc = ramp(t, t_chad, 0.4)
            b0 = A.lerp(A.RO_BLUE, A.TD_BLUE, kc)
            mid = A.lerp(A.RO_YELLOW, A.TD_YELLOW, kc)
            b2 = A.lerp(A.RO_RED, A.TD_RED, kc)
        cols = [b0, mid, b2]
        wk = None if wipe is None else (wipe[0], wipe[1], round(wipe[2], 2))
        key = ("fr", tuple(cols), round(ang, 1), wk)
        big(img, key, lambda: A.tricolor(BW, BH, cols, ang, wk), shake)
        found_row(img, t, found, minis)
        turn_arrow(img, t, t_turn)
        turn_arrow(img, t, t_back, back=True)
        brush(img, t, t_paint, paint_dur, 0.5)

    def sounds():
        s = [(t_turn, "whoosh", 0.5), (t_light, F.blip(), 0.4), (t_back, "whoosh", 0.5), (t_paint, F.blip(), 0.4),
             (rage, F.buzzer(), 0.6), (rage, "scratch", 0.4)]
        for t0, _, _ in found:
            s += [(t0, F.coin(), 0.55), (t0 + 0.02, "pop", 0.25)]
        return s

    return talk, draw, sounds, rage, T(1)


if __name__ == "__main__":
    which = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else f"flags_{which}.mp4"
    talk, draw, sounds, rage, hook_end = {"mexico": mexico_video, "mexico2": mexico2_video, "france": france_video}[which]()
    vid, nf = S.render(out, talk, draw, hook=("HOW MANY FLAGS", "CAN YOU FIND?"), hook_end=hook_end,
                       rage=(rage, talk.total), kik_look_up=lambda t: True, grip_look_up=lambda t: True)
    if os.environ.get("STILLS"):
        sys.exit(0)
    S.mix(out, vid, talk, nf, sounds())
    print("OK", out, round(talk.total, 2))
