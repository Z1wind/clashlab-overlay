# -*- coding: utf-8 -*-
"""部落战拼接 v5：慢速 3x3 采集（每步校验+回中验证），失败立即中止。"""
import os, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
OUT = os.path.join(BASE, "out", "war_stitch5"); os.makedirs(OUT, exist_ok=True)
import cv2, numpy as np
class Abort(Exception): pass
def adb(args, timeout=25):
    try:
        return subprocess.run([ADB] + args, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise Abort("adb timeout: " + " ".join(args))
def shot(name):
    p = os.path.join(OUT, name)
    for attempt in range(3):
        r = adb(["exec-out", "screencap", "-p"], timeout=30)
        if r.returncode == 0 and len(r.stdout) > 100000:
            open(p, "wb").write(r.stdout); time.sleep(0.3); return p
        time.sleep(1.5)
    raise Abort("screencap failed: " + name)
def swipe(x1, y1, x2, y2, ms=400):
    adb(["shell", "input", "swipe", str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(ms)])
    time.sleep(2.0)
load = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
CROP = (0.15, 0.28, 0.85, 0.80)
CX, CY = 640, 380
def gcor(img):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = int(w*CROP[0]), int(h*CROP[1]), int(w*CROP[2]), int(h*CROP[3])
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)[y0:y1, x0:x1]
def measure(a, b):
    ga, gb = gcor(a), gcor(b)
    win = cv2.createHanningWindow((ga.shape[1], ga.shape[0]), cv2.CV_32F)
    (dx, dy), resp = cv2.phaseCorrelate(ga, gb, win)
    return float(dx), float(dy), float(resp)
get = lambda tag: load(shot(tag + ".png"))
print("== capture home ==", flush=True)
home = get("home")
frames = [{"tag": "c0", "img": home, "acc": (0.0, 0.0)}]
def return_home(cur):
    for k in range(5):
        dx, dy, resp = measure(home, cur)
        if abs(dx) < 40 and abs(dy) < 40 and resp > 0.55:
            return cur
        print("  return_home dx=%.0f dy=%.0f resp=%.2f" % (dx, dy, resp), flush=True)
        swipe(CX, CY, CX - dx, CY - dy)
        cur = get("rt%d" % k)
    dx, dy, resp = measure(home, cur)
    if resp > 0.55 and abs(dx) < 60 and abs(dy) < 60: return cur
    raise Abort("cannot return home (residual %.0f,%.0f resp=%.2f)" % (dx, dy, resp))
directions = [(1, 0, "R"), (-1, 0, "L"), (0, -1, "U"), (0, 1, "D")]
try:
    cur = home
    for sx, sy, name in directions:
        print("== direction", name, flush=True)
        prev = cur; accx = accy = 0.0
        for k in range(2):
            swipe(CX, CY, CX + sx*160, CY + sy*160)
            img = get("%s%d" % (name, k))
            dx, dy, resp = measure(prev, img)
            print("  step%d dx=%.0f dy=%.0f resp=%.2f" % (k, dx, dy, resp), flush=True)
            if resp < 0.5 or abs(dx) + abs(dy) < 60:
                print("  -> edge, stop", flush=True)
                break
            accx += dx; accy += dy
            frames.append({"tag": "%s%d" % (name, k), "img": img, "acc": None, "parent": len(frames)-1})
            prev = img
        cur = return_home(prev)
except Abort as e:
    print("ABORT:", e, flush=True)
    raise SystemExit(1)
# 由于每方向后回中，用链式累加需要按方向重建：重新计算每帧相对 home 的位移
for f in frames[1:]:
    pass
# 简单：用每帧与 home 直接相位相关
offs = []
for f in frames:
    dx, dy, resp = measure(home, f["img"])
    offs.append((0.0, 0.0) if f["tag"] == "c0" else (dx, dy))
    print("offset %-4s dx=%.0f dy=%.0f resp=%.2f" % (f["tag"], dx, dy, resp), flush=True)
w, h = home.shape[1], home.shape[0]
xs = [o[0] for o in offs]; ys = [o[1] for o in offs]
minx, maxx = min(xs) - w/2, max(xs) + w/2
miny, maxy = min(ys) - h/2, max(ys) + h/2
W, H = int(maxx-minx), int(maxy-miny)
canvas = np.zeros((H, W, 3), np.float32); weight = np.zeros((H, W), np.float32)
x0c, y0c, x1c, y1c = int(w*CROP[0]), int(h*CROP[1]), int(w*CROP[2]), int(h*CROP[3])
wmask = np.zeros((h, w), np.float32); wmask[y0c:y1c, x0c:x1c] = 1.0
for f, (dx, dy) in zip(frames, offs):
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
