# -*- coding: utf-8 -*-
"""部落战预览：拖动采集 + 相位相关拼接原型。"""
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
    time.sleep(0.7)
import cv2, numpy as np
def load(p):
    return cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
def gray(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# 1) 采集
frames = {}
frames["C"] = shot("C.png")
swipe(900, 380, 600, 380); frames["L"] = shot("L.png")
swipe(600, 380, 900, 380); swipe(380, 380, 680, 380); frames["R"] = shot("R.png")
swipe(680, 380, 380, 380); swipe(640, 560, 640, 260); frames["U"] = shot("U.png")
swipe(640, 260, 640, 560); swipe(640, 260, 640, 560); frames["D"] = shot("D.png")
swipe(640, 560, 640, 260)  # 回中
print("captured", list(frames))
# 2) UI 掩码（地图有效区）
def valid_mask(h, w):
    m = np.zeros((h, w), np.uint8)
    m[int(h*0.22):int(h*0.86), int(w*0.10):int(w*0.90)] = 1
    return m
C = load(frames["C"]); h, w = C.shape[:2]
mask = valid_mask(h, w)
gC = gray(C).astype(np.float32)
win = cv2.createHanningWindow((mask[:, :].shape[1], mask.shape[0]), cv2.CV_32F)
# 3) 相位相关求各帧相对 C 位移
offsets = {"C": (0.0, 0.0)}
for k in ("L", "R", "U", "D"):
    g = gray(load(frames[k])).astype(np.float32)
    (dx, dy), resp = cv2.phaseCorrelate(gC, g, win)
    offsets[k] = (dx, dy)
    print("%s shift dx=%.1f dy=%.1f resp=%.3f" % (k, dx, dy, resp))
# 4) 拼图：画布取所有帧包围盒
xs = [o[0] for o in offsets.values()]; ys = [o[1] for o in offsets.values()]
minx, maxx = min(xs) - w//2, max(xs) + w//2
miny, maxy = min(ys) - h//2, max(ys) + h//2
W = int(maxx - minx); H = int(maxy - miny)
canvas = np.zeros((H, W, 3), np.float32)
weight = np.zeros((H, W), np.float32)
for k, (dx, dy) in offsets.items():
    img = load(frames[k]).astype(np.float32)
    x0 = int(dx - minx); y0 = int(dy - miny)
    roi = canvas[y0:y0+h, x0:x0+w]
    wmask = mask.astype(np.float32)
    canvas[y0:y0+h, x0:x0+w] += img * wmask[..., None]
    weight[y0:y0+h, x0:x0+w] += wmask
weight = np.maximum(weight, 1e-6)
stitched = (canvas / weight[..., None]).clip(0, 255).astype(np.uint8)
out = os.path.join(OUT, "stitched.png")
cv2.imencode(".png", stitched)[1].tofile(out)
print("STITCHED", stitched.shape[1], "x", stitched.shape[0], "->", out)
