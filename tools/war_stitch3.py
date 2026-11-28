# -*- coding: utf-8 -*-
"""部落战拼接 v3：逐步拖动 + 每步相位相关校验 + 链式累加偏移。"""
import os, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
OUT = os.path.join(BASE, "out", "war_stitch3"); os.makedirs(OUT, exist_ok=True)
import cv2, numpy as np
def shot(name):
    p = os.path.join(OUT, name)
    with open(p, "wb") as f: subprocess.run([ADB, "exec-out", "screencap", "-p"], stdout=f, check=True, timeout=60)
    return p
def swipe(x1, y1, x2, y2, ms=350):
    subprocess.run([ADB, "shell", "input", "swipe", str(x1), str(y1), str(x2), str(y2), str(ms)], check=True, timeout=30)
    time.sleep(0.7)
load = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
CROP = (0.15, 0.28, 0.85, 0.80)
frames = []
def grab(tag):
    p = shot(tag + ".png"); img = load(p); frames.append({"tag": tag, "img": img, "shift": None, "resp": None})
    return frames[-1]
def gcor(img):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = int(w*CROP[0]), int(h*CROP[1]), int(w*CROP[2]), int(h*CROP[3])
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return g[y0:y1, x0:x1]
base = grab("c0")
win = cv2.createHanningWindow((base["img"].shape[1], base["img"].shape[0]), cv2.CV_32F)  # placeholder
def measure(prev, cur):
    a, b = gcor(prev["img"]), gcor(cur["img"])
    w2 = cv2.createHanningWindow((a.shape[1], a.shape[0]), cv2.CV_32F)
    (dx, dy), resp = cv2.phaseCorrelate(a, b, w2)
    return (dx, dy), resp
STEP = 160
seq = [(1,0,"h+"), (-1,0,"h-"), (0,-1,"v-"), (0,1,"v+")]
total = 0
for sx, sy, name in seq:
    cx, cy = 640, 380
    for k in range(3):
        swipe(cx, cy, cx + sx*STEP, cy + sy*STEP)
        cur = grab("%s%d" % (name.replace("+","p").replace("-","m"), k))
        (dx, dy), resp = measure(frames[-2], cur)
        cur["shift"], cur["resp"] = (dx, dy), float(resp)
        print("%s step%d dx=%.1f dy=%.1f resp=%.3f" % (name, k, dx, dy, resp), flush=True)
        if resp < 0.35 or abs(dx) + abs(dy) < 40:
            print("  -> 不可信/到边界，回退并结束该方向", flush=True)
            swipe(cx + sx*STEP, cy + sy*STEP, cx, cy)
            frames.pop()
            break
    # 回到中心
    for k in range(3):
        swipe(cx + sx*STEP, cy + sy*STEP, cx, cy)
# 链式累加偏移
acc = [(0.0, 0.0)]
for i in range(1, len(frames)):
    dx, dy = frames[i]["shift"]; acc.append((acc[-1][0] + dx, acc[-1][1] + dy))
print("accepted frames:", [f["tag"] for f in frames])
print("offsets:", [(round(a,1), round(b,1)) for a,b in acc])
w, h = base["img"].shape[1], base["img"].shape[0]
xs = [a for a,b in acc]; ys = [b for a,b in acc]
minx, maxx = min(xs) - w/2, max(xs) + w/2
miny, maxy = min(ys) - h/2, max(ys) + h/2
W, H = int(maxx-minx), int(maxy-miny)
canvas = np.zeros((H, W, 3), np.float32); weight = np.zeros((H, W), np.float32)
x0c, y0c, x1c, y1c = int(w*CROP[0]), int(h*CROP[1]), int(w*CROP[2]), int(h*CROP[3])
wmask = np.zeros((h, w), np.float32); wmask[y0c:y1c, x0c:x1c] = 1.0
for f, (dx, dy) in zip(frames, acc):
    img = f["img"].astype(np.float32)
    gx, gy = int(round(dx-minx)), int(round(dy-miny))
    sx0, sy0 = max(0,-gx), max(0,-gy)
    dx0, dy0 = max(0,gx), max(0,gy)
    cw, ch = min(w-sx0, W-dx0), min(h-sy0, H-dy0)
    if cw <= 0 or ch <= 0: continue
    m = wmask[sy0:sy0+ch, sx0:sx0+cw]
    canvas[dy0:dy0+ch, dx0:dx0+cw] += img[sy0:sy0+ch, sx0:sx0+cw] * m[..., None]
    weight[dy0:dy0+ch, dx0:dx0+cw] += m
stitched = (canvas / np.maximum(weight,1e-6)[...,None]).clip(0,255).astype(np.uint8)
out = os.path.join(OUT, "stitched.png")
cv2.imencode(".png", stitched)[1].tofile(out)
print("STITCHED %dx%d -> %s" % (stitched.shape[1], stitched.shape[0], out))
