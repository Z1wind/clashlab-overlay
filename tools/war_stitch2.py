# -*- coding: utf-8 -*-
"""部落战拼接 v2：裁剪相关 + 边界安全粘贴。"""
import os, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
OUT = os.path.join(BASE, "out", "war_stitch")
os.makedirs(OUT, exist_ok=True)
def shot(name):
    p = os.path.join(OUT, name)
    with open(p, "wb") as f:
        subprocess.run([ADB, "exec-out", "screencap", "-p"], stdout=f, check=True, timeout=60)
    return p
def swipe(x1, y1, x2, y2, ms=300):
    subprocess.run([ADB, "shell", "input", "swipe", str(x1), str(y1), str(x2), str(y2), str(ms)], check=True, timeout=30)
    time.sleep(0.6)
import cv2, numpy as np
load = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
CROP = (0.10, 0.22, 0.90, 0.86)  # x0,y0,x1,y1 比例：有效地图区
frames = {}
frames["C"] = shot("C.png")
swipe(900, 380, 600, 380); frames["L"] = shot("L.png")
swipe(600, 380, 900, 380); swipe(380, 380, 680, 380); frames["R"] = shot("R.png")
swipe(680, 380, 380, 380); swipe(640, 560, 640, 260); frames["U"] = shot("U.png")
swipe(640, 260, 640, 560); swipe(640, 260, 640, 560); frames["D"] = shot("D.png")
swipe(640, 560, 640, 260)
print("captured", list(frames))
C = load(frames["C"]); h, w = C.shape[:2]
x0, y0, x1, y1 = int(w*CROP[0]), int(h*CROP[1]), int(w*CROP[2]), int(h*CROP[3])
def corr_img(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return g[y0:y1, x0:x1]
gC = corr_img(C)
win = cv2.createHanningWindow((gC.shape[1], gC.shape[0]), cv2.CV_32F)
offsets = {"C": (0.0, 0.0)}
for k in ("L", "R", "U", "D"):
    g = corr_img(load(frames[k]))
    (dx, dy), resp = cv2.phaseCorrelate(gC, g, win)
    offsets[k] = (dx, dy)
    print("%s shift dx=%.1f dy=%.1f resp=%.3f" % (k, dx, dy, resp))
xs = [o[0] for o in offsets.values()]; ys = [o[1] for o in offsets.values()]
minx, maxx = min(xs) - w/2, max(xs) + w/2
miny, maxy = min(ys) - h/2, max(ys) + h/2
W, H = int(maxx - minx), int(maxy - miny)
canvas = np.zeros((H, W, 3), np.float32); weight = np.zeros((H, W), np.float32)
wmask = np.zeros((h, w), np.float32); wmask[y0:y1, x0:x1] = 1.0
for k, (dx, dy) in offsets.items():
    img = load(frames[k]).astype(np.float32)
    gx, gy = int(round(dx - minx)), int(round(dy - miny))
    sx0, sy0 = max(0, -gx), max(0, -gy)
    dx0, dy0 = max(0, gx), max(0, gy)
    cw = min(w - sx0, W - dx0); ch = min(h - sy0, H - dy0)
    if cw <= 0 or ch <= 0: continue
    src = img[sy0:sy0+ch, sx0:sx0+cw]
    m = wmask[sy0:sy0+ch, sx0:sx0+cw]
    canvas[dy0:dy0+ch, dx0:dx0+cw] += src * m[..., None]
    weight[dy0:dy0+ch, dx0:dx0+cw] += m
weight = np.maximum(weight, 1e-6)
stitched = (canvas / weight[..., None]).clip(0, 255).astype(np.uint8)
out = os.path.join(OUT, "stitched.png")
cv2.imencode(".png", stitched)[1].tofile(out)
print("STITCHED %dx%d -> %s" % (stitched.shape[1], stitched.shape[0], out))
