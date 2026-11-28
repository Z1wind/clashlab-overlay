# -*- coding: utf-8 -*-
"""有 UI 场景拼接：UI 掩码 + 最近有效源融合。
输入：out/stitch_ui/frames/*.png（按顺序），每帧 UI 由「对齐后与中值画布差异大」自动检测。
"""
import os, sys, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
FR = os.path.join(BASE, "out", "stitch_ui", "frames")
OUT = os.path.join(BASE, "out", "stitch_ui")
import cv2, numpy as np
files = sorted(glob.glob(os.path.join(FR, "*.png")))
print("frames:", len(files))
imgs = [cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR) for f in files]
if len(imgs) < 2: print("need >=2 frames"); sys.exit(1)
h, w = imgs[0].shape[:2]
# 中心区域（避开屏幕固定 UI）
MX0, MX1 = int(w*0.12), int(w*0.88)
MY0, MY1 = int(h*0.14), int(h*0.86)
def feat(img):
    g = cv2.cvtColor(img[MY0:MY1, MX0:MX1], cv2.COLOR_BGR2GRAY)
    return cv2.ORB_create(4000).detectAndCompute(g, None)
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
kp = [orb.detectAndCompute(cv2.cvtColor(im[MY0:MY1, MX0:MX1], cv2.COLOR_BGR2GRAY), None) for im in imgs]
def shift(a, b):
    (k1, d1), (k2, d2) = kp[a], kp[b]
    if d1 is None or d2 is None: return None
    m = sorted(bf.match(d1, d2), key=lambda x: x.distance)[:300]
    if len(m) < 15: return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    d = np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1)
    med = np.median(d, 0); inl = float((np.abs(d-med).max(1) < 6).mean())
    return med, inl
offs = [(0.0, 0.0)]; acc = np.array([0.0, 0.0])
for i in range(1, len(imgs)):
    r = shift(i-1, i)
    if r is None: print("orb fail", i); offs.append(tuple(acc)); continue
    med, inl = r
    acc = acc - med
    offs.append(tuple(acc))
    print("pair %d shift=(%.0f,%.0f) inl=%.2f" % (i, med[0], med[1], inl))
xs = [o[0] for o in offs]; ys = [o[1] for o in offs]
minx, miny = min(xs), min(ys)
W = int(round(max(xs)-minx+w)); H = int(round(max(ys)-miny+h))
print("canvas", W, "x", H)
# 1) 中值画布（粗略，用于检测 UI/动画）
stack = np.zeros((len(imgs), H, W, 3), np.float32); cover = np.zeros((H, W), np.float32)
for (img, (dx, dy)) in zip(imgs, offs):
    x = int(round(dx-minx)); y = int(round(dy-miny))
    if x < 0 or y < 0 or x+w > W or y+h > H: continue
    stack[:, y:y+h, x:x+w, :] = 1  # placeholder
# 为省内存，改用逐像素最近源 + 差异掩码的简化版
valid = np.zeros((len(imgs), H, W), np.uint8)
for i, (img, (dx, dy)) in enumerate(zip(imgs, offs)):
    x = int(round(dx-minx)); y = int(round(dy-miny))
    if x < 0 or y < 0 or x+w > W or y+h > H: continue
    valid[i, y:y+h, x:x+w] = 1
# 差异检测：每帧与「其他帧对齐后的中值」比较
vals = [[] for _ in range(0)]
tmp = np.zeros((H, W, 3), np.float32); n = np.zeros((H, W), np.float32)
for img, (dx, dy) in zip(imgs, offs):
    x = int(round(dx-minx)); y = int(round(dy-miny))
    tmp[y:y+h, x:x+w] += img.astype(np.float32); n[y:y+h, x:x+w] += 1
med_img = (tmp / np.maximum(n,1e-9)[...,None]).astype(np.float32)
# 2) 逐帧掩码 + 最近源
bestd = np.full((H, W), 1e18, np.float32); out = np.zeros((H, W, 3), np.uint8)
for img, (dx, dy) in zip(imgs, offs):
    x = int(round(dx-minx)); y = int(round(dy-miny))
    if x < 0 or y < 0 or x+w > W or y+h > H: continue
    diff = np.abs(img.astype(np.float32) - med_img[y:y+h, x:x+w]).max(2)
    ok = diff < 40
    cx = x + w/2.0; cy = y + h/2.0
    yy, xx = np.mgrid[0:h, 0:w]
    dist = ((xx + x - cx)**2 + (yy + y - cy)**2).astype(np.float32)
    sub_best = bestd[y:y+h, x:x+w]; sub_out = out[y:y+h, x:x+w]
    m = (dist < sub_best) & ok
    sub_best[m] = dist[m]; sub_out[m] = img[m]
    bestd[y:y+h, x:x+w] = sub_best; out[y:y+h, x:x+w] = sub_out
p = os.path.join(OUT, "stitched_ui.png")
cv2.imencode(".png", out)[1].tofile(p)
print("STITCHED_UI %dx%d -> %s" % (W, H, p))
