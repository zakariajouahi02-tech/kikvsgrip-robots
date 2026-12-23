import cv2, numpy as np, sys, os, json
src, tag = sys.argv[1], sys.argv[2]
im = cv2.imread(src)
H, W = im.shape[:2]
corners = np.concatenate([im[:20, :20].reshape(-1, 3), im[:20, -20:].reshape(-1, 3), im[-20:, :20].reshape(-1, 3), im[-20:, -20:].reshape(-1, 3)])
bg = np.median(corners, 0)
hsv0 = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
orange = cv2.inRange(hsv0, (8, 100, 170), (24, 255, 255))
line = cv2.morphologyEx(orange, cv2.MORPH_OPEN, np.ones((1, 45), np.uint8)) | cv2.morphologyEx(orange, cv2.MORPH_OPEN, np.ones((45, 1), np.uint8))
ring = cv2.dilate(orange, np.ones((3, 3), np.uint8))
thick = cv2.morphologyEx(orange, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (8, 8)))
rem = cv2.dilate(cv2.bitwise_and(line, cv2.bitwise_not(thick)), np.ones((7, 7), np.uint8))
# arcs des coins arrondis : petits bouts orange fins pres des lignes
arcs = cv2.bitwise_and(orange, cv2.bitwise_not(cv2.dilate(thick, np.ones((5, 5), np.uint8))))
n, l, st, _ = cv2.connectedComponentsWithStats(arcs, 8)
for i in range(1, n):
    if st[i][4] > 60 and max(st[i][2], st[i][3]) > 25:
        rem[l == i] = 255
im[cv2.dilate(rem, np.ones((5, 5), np.uint8)) > 0] = bg.astype(np.uint8)
lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
bgl = cv2.cvtColor(bg.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)[0, 0]
d = np.sqrt(((lab - bgl) ** 2).sum(2))
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
sat, val = hsv[..., 1].astype(np.float32), hsv[..., 2].astype(np.float32)
# ombres : gris clair peu sature ; personnages : couleurs saturees ou sombres
fg = ((d > 30) & ((sat > 45) | (val < 150))) | (d > 70)
fg = fg.astype(np.uint8) * 255
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
# boucher les trous (yeux blancs, point du chandail)
ff = fg.copy(); m = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, m, (0, 0), 255)
fg = fg | cv2.bitwise_not(ff)
n, lbl, st, _ = cv2.connectedComponentsWithStats(fg, 8)
os.makedirs(tag, exist_ok=True)
boxes = []
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a < 2500:
        continue
    mask = (lbl == i).astype(np.uint8) * 255
    soft = cv2.GaussianBlur(cv2.erode(mask, np.ones((3, 3), np.uint8)), (3, 3), 0)
    rgba = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); rgba[..., 3] = soft
    crop = rgba[max(0, y - 4):y + h + 4, max(0, x - 4):x + w + 4]
    k = len(boxes)
    cv2.imwrite(f"{tag}/{k:02d}.png", crop)
    boxes.append([int(x), int(y), int(w), int(h), int(a)])
json.dump(boxes, open(f"{tag}/boxes.json", "w"))
# planche de controle
vis = im.copy()
for k, (x, y, w, h, a) in enumerate(boxes):
    cv2.rectangle(vis, (x, y), (x + w, y + h), (0, 0, 255), 2)
    cv2.putText(vis, str(k), (x + 4, y + 30), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 255), 3)
cv2.imwrite(f"{tag}_controle.jpg", cv2.resize(vis, (W // 2, H // 2)))
print(tag, len(boxes), "morceaux")
