# -*- coding: utf-8 -*-
"""最近源帧选择式拼接：每个像素只取离帧中心最近的一帧，避免动画重影。"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
OUT = os.path.join(BASE, "out", "stitch_v8")
import cv2, numpy as np
order = ["p00"] + ["p%02d" % i for i in range(1, 9)]
imgs = []
for n in order:
    p = os.path.join(OUT, n + ".png")
    if os.path.exists(p): imgs.append((n, cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)))
_orb = cv2.ORB_create(4000); _bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def orb_shift(a, b):
    k1, d1 = _orb.detectAndCompute(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = _orb.detectAndCompute(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
    m = sorted(_bf.match(d1, d2), key=lambda x: x.distance)[:300]
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    d = np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1)
    return np.median(d, 0)
offs = [(0.0, 0.0)]; acc = np.array([0.0, 0.0])
for i in range(1, len(imgs)):
    acc = acc - orb_shift(imgs[i-1][1], imgs[i][1]); offs.append(tuple(acc))
w, h = imgs[0][1].shape[1], imgs[0][1].shape[0]
xs = [o[0] for o in offs]; ys = [o[1] for o in offs]
minx, miny = min(xs), min(ys)
W = int(round(max(xs)-minx+w)); H = int(round(max(ys)-miny+h))
# 最近中心选择：为每个画布像素记录 最近距离 与 颜色
bestd = np.full((H, W), 1e18, np.float32)
out = np.zeros((H, W, 3), np.uint8)
for (tag, img), (dx, dy) in zip(imgs, offs):
    x = int(round(dx - minx)); y = int(round(dy - miny))
    if x < 0 or y < 0 or x + w > W or y + h > H: continue
    cx = x + w/2.0; cy = y + h/2.0
    yy, xx = np.mgrid[0:h, 0:w]
    dist = ((xx + x - cx)**2 + (yy + y - cy)**2).astype(np.float32)
    sub_best = bestd[y:y+h, x:x+w]
    sub_out = out[y:y+h, x:x+w]
    mask = dist < sub_best
    sub_best[mask] = dist[mask]
    sub_out[mask] = img[mask]
    bestd[y:y+h, x:x+w] = sub_best
    out[y:y+h, x:x+w] = sub_out
p = os.path.join(OUT, "stitched_noghost.png")
cv2.imencode(".png", out)[1].tofile(p)
print("STITCHED_NOGHOST %dx%d -> %s" % (W, H, p))
