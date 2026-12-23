"""Voix Kokoro « dynamique » : chaque bout de phrase a son rythme, avec des pauses avant les revelations.
+ = plus vite (accroche), - = plus lent et plus fort (phrase-choc), / = petite pause, // = pause dramatique."""
import json, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = "/home/claude/proto/voixproto/"
k = Kokoro(D + "kokoro-v1.0.onnx", D + "voices-v1.0.bin")
SR = 24000
VOICE = sys.argv[2] if len(sys.argv) > 2 else "am_michael"
PSY = [
    ["+Why are you always broke?"],
    ["It's not your paycheck.", "//", "-It's your brain."],
    ["When you pay with cash, your brain feels it.", "/", "Scientists call it", "/", "-the pain of paying."],
    ["+In 2001, two professors at MIT auctioned basketball tickets to their students."],
    ["Half of the bidders had to pay cash.", "/", "The other half,", "/", "-a credit card."],
    ["The card group offered", "//", "-more than twice as much!", "/", "+Same seats.", "+Same game."],
    ["The card doesn't make you richer.", "/", "-It just turns off the pain."],
    ["+Then there's the Diderot effect.", "/", "In 1769, the French philosopher Denis Diderot got a beautiful new scarlet robe."],
    ["Next to it, his old chair looked cheap.", "/", "+So he bought a new one.", "+Then a new desk.", "+Then new art."],
    ["One robe,", "//", "-and he ended up in debt."],
    ["Every new thing you buy", "/", "-quietly asks for another one."],
    ["+So next time,", "/", "wait twenty four hours before you buy something you didn't plan.", "/", "You'll be surprised how often the urge is gone."],
    ["+Which one gets you the most?", "/", "The card,", "/", "or the upgrade?", "/", "+Tell us in the comments!"],
    ["+Follow for more psychology that explains your life."],
]
HIST = [
    ["-This small key", "/", "may have sunk the Titanic."],
    ["In April 1912, officer David Blair was ready to sail on the Titanic's first voyage."],
    ["+But at the last minute,", "/", "he was taken off the crew."],
    ["He left the ship on April 9th,", "//", "-with a key still in his pocket."],
    ["Many believe it opened the locker", "/", "that held the lookouts' binoculars."],
    ["Five days later, on April 14th,", "/", "lookouts Frederick Fleet and Reginald Lee stood in the crow's nest,", "/", "-staring into the dark with only their eyes."],
    ["+Just before 11:40 p.m.,", "/", "Fleet spotted the iceberg.", "//", "-It was too late."],
    ["-More than fifteen hundred people died that night."],
    ["Later, Fleet was asked if binoculars would have helped.", "/", "His answer:", "//", "-yes.", "/", "In time for the ship to get out of the way."],
    ["Blair's family kept the key for decades.", "/", "+In 2007, it sold at auction", "/", "for ninety thousand pounds!"],
    ["Historians still argue about what that locker really held.", "//", "+Do you think binoculars would have saved the Titanic?", "/", "Tell us in the comments!"],
    ["+Follow for more history stories."],
]
SPEED = {"+": 1.12, "-": 0.86, "": 1.0}
GAIN = {"+": 1.0, "-": 1.18, "": 1.0}
mode = sys.argv[1]
lines = PSY if mode == "psy" else HIST
parts, times, caps, t = [np.zeros(int(SR * 0.12), np.float32)], [], [], 0.12
for li, segs in enumerate(lines):
    t_line = t
    for sg in segs:
        if sg in ("/", "//"):
            p = 0.2 if sg == "/" else 0.55
            parts.append(np.zeros(int(SR * p), np.float32))
            t += p
            continue
        m = sg[0] if sg[0] in "+-" else ""
        txt = sg[1:] if m else sg
        a, sr = k.create(txt, voice=VOICE, speed=SPEED[m], lang="en-us")
        a = a.astype(np.float32)
        # couper le silence en bout de segment
        nz = np.where(np.abs(a) > 0.01)[0]
        if len(nz):
            a = a[max(0, nz[0] - 600): nz[-1] + 1800]
        a = a * GAIN[m]
        caps.append([round(t, 3), round(t + len(a) / SR, 3), txt])
        parts.append(a)
        t += len(a) / SR
    times.append([round(t_line, 3), round(t, 3)])
    parts.append(np.zeros(int(SR * 0.3), np.float32))
    t += 0.3
audio = np.concatenate(parts)
audio /= max(1.0, np.abs(audio).max() / 0.97)
sf.write(f"voix_{mode}.wav", audio, SR)
json.dump(times, open(f"temps_{mode}.json", "w"))
json.dump(caps, open(f"caps_{mode}.json", "w"))
print(mode, round(len(audio) / SR, 1), "s")
