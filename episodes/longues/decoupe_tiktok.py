"""Decoupe une video longue verticale de Kik vs Grip en parties TikTok de 40 a 60 s, aux debuts de manches
ou d'Etats, avec un badge PART n/N et « FOLLOW FOR PART n+1 » a la fin. Aucun credit : on reutilise la video."""
import json, os, subprocess, sys
sys.path.insert(0, "/home/claude/proto/long")
import odd_script as O, states_script as S

FONT = "/home/claude/kikvsgrip/recettes/fonts/Anton-Regular.ttf"
MAXD = 60.0


def starts(intro, items, outro, timing, lead):
    """Debut (s) de chaque bloc : intro, chaque manche/Etat, et la fin de la video."""
    i = len(intro)
    out = []
    for it in items:
        out.append(max(0.0, timing[i][0] - lead))
        i += len(it[-1])
    return out


def group(total, intro_end, blocks):
    """Regroupe les blocs (debut, fin) en parties de MAXD secondes au plus ; la 1re partie garde l'intro."""
    parts, cur_s, cur_e = [], 0.0, intro_end
    for b0, b1 in blocks:
        if cur_e - cur_s > 0 and b1 - cur_s > MAXD:
            parts.append((cur_s, cur_e))
            cur_s = b0
        cur_e = b1
    parts.append((cur_s, total))
    return parts


def esc(t):
    return t.replace(":", "\\:").replace("'", "’")


def render(src, parts, prefix, outdir):
    n = len(parts)
    files = []
    for k, (a, b) in enumerate(parts, 1):
        d = b - a
        nxt = f"FOLLOW FOR PART {k + 1}" if k < n else "FOLLOW FOR MORE FLAGS"
        vf = (f"drawtext=fontfile={FONT}:text='{esc(f'PART {k}/{n}')}':fontsize=64:fontcolor=white:borderw=6:bordercolor=black"
              f":x=(w-text_w)/2:y=965:box=1:boxcolor=0xE21E2D@0.95:boxborderw=18:enable='lt(t,{d - 2.4:.2f})',"
              f"drawtext=fontfile={FONT}:text='{esc(nxt)}':fontsize=92:fontcolor=0xFFDE17:borderw=8:bordercolor=black"
              f":x=(w-text_w)/2:y=950:enable='gte(t,{d - 2.4:.2f})'")
        out = os.path.join(outdir, f"{prefix}-{k:02d}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", src, "-t", f"{d:.3f}", "-vf", vf,
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
        os.replace(out + ".tmp.mp4", out)
        files.append((out, round(d, 1)))
    return files


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


if __name__ == "__main__":
    which = sys.argv[1]
    base = "/home/claude/proto/long"
    if which == "odd":
        t = json.load(open(f"{base}/timing_odd.json"))
        src = f"{base}/odd_long.mp4"
        st = starts(O.INTRO, O.ROUNDS, O.OUTRO, t, 0.6)
    else:
        t = json.load(open(f"{base}/timing_states.json"))
        src = f"{base}/states_long.mp4"
        st = starts(S.INTRO, S.STATES, S.OUTRO, t, 1.3)
    total = dur(src)
    blocks = [(st[i], st[i + 1] if i + 1 < len(st) else total) for i in range(len(st))]
    parts = group(total, st[0], blocks)
    print(which, "parties :", [(round(a, 1), round(b - a, 1)) for a, b in parts])
    if len(sys.argv) > 2 and sys.argv[2] == "go":
        print(render(src, parts, "odd-one-out-tiktok" if which == "odd" else "25-states-tiktok", f"{base}/tt"))
