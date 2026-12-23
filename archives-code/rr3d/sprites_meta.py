import cv2, numpy as np, json

src = {
    "rima_front": "rima_a/03.png", "rima_34": "rima_a/07.png", "rima_walk": "rima_a/09.png", "rima_sit": "rima_a/10.png",
    "rami_front": "rami_s/front.png", "rami_34": "rami_s/walk.png", "rami_jump": "rami_s/jump.png",
    "ramzo_front": "ramzo_a/00.png", "ramzo_34": "ramzo_a/01.png", "ramzo_spin": "ramzo_a/09.png", "ramzo_low": "ramzo_a/08.png",
}
meta = {}
for name, f in src.items():
    s = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    if name == "ramzo_front":   # garder la vue de face (moitie gauche)
        a = s[..., 3] > 128
        cols = a.sum(0)
        w = s.shape[1]
        mid = int(w * 0.35) + int(np.argmin(cols[int(w * 0.35):int(w * 0.6)]))
        s = s[:, :mid].copy()
    if name.startswith("ramzo"):   # couper le fil entre l'etincelle et le cube
        a = s[..., 3] > 100
        widths = a.sum(1)
        rows = np.where(widths > 0.4 * widths.max())[0]
        top = rows[0]
        for y in range(top - 1, -1, -1):
            if widths[y] > 12:
                break
            s[y, :, 3] = 0
    if name == "rami_jump":
        s = cv2.flip(s, 1)
    a = s[..., 3]
    ys, xs = np.where(a > 128)
    s = s[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    a = s[..., 3]
    H, W = a.shape
    bgr = s[..., :3]
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, sa, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    if name.startswith("ramzo"):
        skin = (h >= 18) & (h <= 34) & (sa > 90) & (v > 170) & (a > 200)
    else:
        skin = (h >= 4) & (h <= 22) & (sa > 35) & (sa < 150) & (v > 175) & (a > 200)
        skin[int(H * 0.5):] = False
    sk = skin.astype(np.uint8) * 255
    n, l, st, _ = cv2.connectedComponentsWithStats(sk, 8)
    k = 1 + int(np.argmax(st[1:, 4]))
    face = (l == k).astype(np.uint8) * 255
    hull = cv2.convexHull(cv2.findNonZero(face))
    hm = np.zeros_like(face)
    cv2.fillConvexPoly(hm, hull, 255)
    hm = cv2.erode(hm, np.ones((5, 5), np.uint8))
    dark = ((v < 120) & (hm > 0)).astype(np.uint8) * 255
    n, l, st, cen = cv2.connectedComponentsWithStats(dark, 8)
    comps = [(int(st[i][4]), [float(cen[i][0]), float(cen[i][1])], [int(x) for x in st[i]]) for i in range(1, n) if st[i][4] > 12]
    comps.sort(key=lambda c: -c[0])
    eyes = sorted(comps[:2], key=lambda c: c[1][0])
    ybot = max(e[1][1] for e in eyes) if eyes else 0
    rest = [c for c in comps[2:] if c[1][1] > ybot + 3]
    mouth = max(rest, key=lambda c: c[0]) if rest else None
    skin_col = [float(x) for x in np.median(bgr[(face > 0) & (hm > 0)], 0)]
    m = [mouth[1][0], mouth[1][1], mouth[2][2], mouth[2][3]] if mouth else None
    meta[name] = {"w": W, "h": H, "mouth": m, "eyes": [[e[1][0], e[1][1], e[2][2], e[2][3]] for e in eyes], "skin": skin_col}
    cv2.imwrite(f"/home/claude/proto/rami3d/spr/{name}.png", s)
    dbg = bgr.copy()
    for e in meta[name]["eyes"]:
        cv2.circle(dbg, (int(e[0]), int(e[1])), 6, (0, 255, 0), 2)
    if m:
        cv2.rectangle(dbg, (int(m[0] - m[2] / 2), int(m[1] - m[3] / 2)), (int(m[0] + m[2] / 2), int(m[1] + m[3] / 2)), (0, 0, 255), 2)
    cv2.imwrite(f"dbg_{name}.jpg", dbg)
    print(name, W, H, "bouche", [round(x) for x in m] if m else None, "yeux", [[round(x) for x in e[:2]] for e in meta[name]["eyes"]])
json.dump(meta, open("/home/claude/proto/rami3d/spr/meta.json", "w"), indent=1)

tiles = []
for name in src:
    d = cv2.imread(f"dbg_{name}.jpg")
    hh = 300
    d = cv2.resize(d, (int(d.shape[1] * hh / d.shape[0]), hh))
    tiles.append(np.hstack([d, np.full((hh, 6, 3), 255, np.uint8)]))
cv2.imwrite("dbg_all.jpg", np.hstack(tiles))
