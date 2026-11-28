# -*- coding: utf-8 -*-
"""UI 拼接 v3：指定帧目录 + 静态UI掩码 + 最近有效源 + inpaint 补洞。"""
import os, sys, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
FR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "out", "stitch_ui", "frames2")
files = sorted(glob.glob(os.path.join(FR, "seq_*.png")))
print("frames:", len(files))
import cv2, numpy as np
imgs = [cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR) for f in files]
h, w = imgs[0].shape[:2]
f0 = imgs[0].astype(np.int16)
min_diff = np.full((h, w), 255, np.int16)
for im in imgs[1:]:
    d = np.abs(im.astype(np.int16) - f0).max(2)
    min_diff = np.minimum(min_diff, d)
ui_mask = min_diff < 12
print("static-ui ratio=%.2f" % ui_mask.mean())
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def sh(a, b):
    mx, my = int(w*0.12), int(h*0.14)
    ga = cv2.cvtColor(a[my:h-my, mx:w-mx], cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(b[my:h-my, mx:w-mx], cv2.COLOR_BGR2GRAY)
    k1, d1 = orb.detectAndCompute(ga, None); k2, d2 = orb.detectAndCompute(gb, None)
    m = sorted(bf.match(d1, d2), key=lambda x: x.distance)[:300]
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    d = np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1)
    return np.median(d, 0)
offs = [(0.0, 0.0)]; acc = np.array([0.0, 0.0])
for i in range(1, len(imgs)):
    acc = acc - sh(imgs[i-1], imgs[i]); offs.append(tuple(acc))
    print("pair %d acc=%s" % (i, np.round(acc, 1)))
xs = [o[0] for o in offs]; ys = [o[1] for o in offs]
minx, miny = min(xs), min(ys)
W = int(round(max(xs)-minx+w)); H = int(round(max(ys)-miny+h))
bestd = np.full((H, W), 1e18, np.float32); out = np.zeros((H, W, 3), np.uint8)
valid = np.zeros((H, W), bool)
for img, (dx, dy) in zip(imgs, offs):
    x = int(round(dx-minx)); y = int(round(dy-miny))
    ok = ~ui_mask
    yy, xx = np.mgrid[0:h, 0:w]
    cx = x + w/2.0; cy = y + h/2.0
    dist = ((xx + x - cx)**2 + (yy + y - cy)**2).astype(np.float32)
    sb = bestd[y:y+h, x:x+w]; so = out[y:y+h, x:x+w]
    m = (dist < sb) & ok
    sb[m] = dist[m]; so[m] = img[m]
    bestd[y:y+h, x:x+w] = sb; out[y:y+h, x:x+w] = so
    valid[y:y+h, x:x+w] |= ok
holes = (~valid).astype(np.uint8) * 255
print("hole ratio=%.3f" % float(1 - valid.mean()))
if holes.any():
    out = cv2.inpaint(out, holes, 5, cv2.INPAINT_TELEA)
p = os.path.join(BASE, "out", "stitch_ui", "stitched_ui_v3.png")
cv2.imencode(".png", out)[1].tofile(p)
print("STITCHED_UI_V3 %dx%d -> %s" % (W, H, p))
