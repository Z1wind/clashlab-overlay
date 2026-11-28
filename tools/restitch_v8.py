# -*- coding: utf-8 -*-
"""用已采集帧修正方向后重拼。"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
OUT = os.path.join(BASE, "out", "stitch_v8")
import cv2, numpy as np
order = ["p00"] + ["p%02d" % i for i in range(1, 9)]
imgs = []
for n in order:
    p = os.path.join(OUT, n + ".png")
    if os.path.exists(p):
        imgs.append((n, cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)))
print("loaded", len(imgs))
_orb = cv2.ORB_create(4000); _bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def orb_shift(a, b):
    k1, d1 = _orb.detectAndCompute(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = _orb.detectAndCompute(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
    if d1 is None or d2 is None: return None
    m = sorted(_bf.match(d1, d2), key=lambda x: x.distance)[:300]
    if len(m) < 15: return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    d = np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1)
    med = np.median(d, 0)
    inl = float((np.abs(d-med).max(1) < 6).mean())
    return med, inl
# 累积帧偏移：frame_i 位置 = sum(-d)
offs = [(0.0, 0.0)]; acc = np.array([0.0, 0.0])
for i in range(1, len(imgs)):
    res = orb_shift(imgs[i-1][1], imgs[i][1])
    if res is None: print("orb fail", i); offs.append(tuple(acc)); continue
    med, inl = res
    acc = acc - med   # 反向
    offs.append(tuple(acc))
    print("pair %s->%s shift=(%.0f,%.0f) inl=%.2f acc=(%.0f,%.0f)" % (imgs[i-1][0], imgs[i][0], med[0], med[1], inl, acc[0], acc[1]))
w, h = imgs[0][1].shape[1], imgs[0][1].shape[0]
xs = [o[0] for o in offs]; ys = [o[1] for o in offs]
minx, miny = min(xs), min(ys)
W = int(round(max(xs) - minx + w)); H = int(round(max(ys) - miny + h))
acc_img = np.zeros((H, W, 3), np.float32); cnt = np.zeros((H, W), np.float32)
for (tag, img), (dx, dy) in zip(imgs, offs):
    x = int(round(dx - minx)); y = int(round(dy - miny))
    acc_img[y:y+h, x:x+w] += img.astype(np.float32); cnt[y:y+h, x:x+w] += 1.0
out = (acc_img / np.maximum(cnt, 1e-9)[..., None]).clip(0,255).astype(np.uint8)
p = os.path.join(OUT, "stitched_fixed.png")
cv2.imencode(".png", out)[1].tofile(p)
print("STITCHED %dx%d -> %s" % (W, H, p))
