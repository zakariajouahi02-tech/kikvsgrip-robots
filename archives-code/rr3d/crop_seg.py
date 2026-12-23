import cv2, numpy as np, sys, os, json
def seg(im, bg):
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    bgl = cv2.cvtColor(bg.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)[0, 0]
    d = np.sqrt(((lab - bgl) ** 2).sum(2))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    sat, val = hsv[..., 1].astype(np.float32), hsv[..., 2].astype(np.float32)
    fg = (((d > 30) & ((sat > 45) | (val < 150))) | (d > 70)).astype(np.uint8) * 255
    yel = cv2.inRange(hsv, (21, 110, 150), (38, 255, 255))
    fg[cv2.dilate(yel, np.ones((5, 5), np.uint8)) > 0] = 0
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    H, W = fg.shape
    ff = fg.copy(); m = np.zeros((H + 2, W + 2), np.uint8)
    for p in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)]:
        if ff[p[1], p[0]] == 0:
            cv2.floodFill(ff, m, p, 255)
    fg = fg | cv2.bitwise_not(ff)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(fg, 8)
    k = 1 + int(np.argmax(st[1:, 4]))
    mask = (lbl == k).astype(np.uint8) * 255
    soft = cv2.GaussianBlur(cv2.erode(mask, np.ones((3, 3), np.uint8)), (3, 3), 0)
    rgba = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); rgba[..., 3] = soft
    x, y, w, h = cv2.boundingRect(mask)
    return rgba[max(0, y - 3):y + h + 3, max(0, x - 3):x + w + 3]
src, out = sys.argv[1], sys.argv[2]
boxes = json.loads(sys.argv[3])
im = cv2.imread(src)
bg = np.median(im[:15, :15].reshape(-1, 3), 0)
os.makedirs(out, exist_ok=True)
for name, (x0, y0, x1, y1) in boxes.items():
    c = im[y0:y1, x0:x1].copy()
    cv2.imwrite(f"{out}/{name}.png", seg(c, bg))
print("ok")
