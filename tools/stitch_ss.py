# -*- coding: utf-8 -*-
"""截图模式：蛇形 3x3 采集 + 链式位移拼接。"""
import os, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
OUT = os.path.join(BASE, "out", "stitch_ss"); os.makedirs(OUT, exist_ok=True)
import cv2, numpy as np
class Abort(Exception): pass
def adb(args, timeout=25):
    try:
        return subprocess.run([ADB] + args, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise Abort("adb timeout")
def shot(name):
    p = os.path.join(OUT, name)
    for a in range(3):
        r = adb(["exec-out", "screencap", "-p"], timeout=30)
        if r.returncode == 0 and len(r.stdout) > 100000:
            open(p, "wb").write(r.stdout); time.sleep(0.3); return p
        time.sleep(1.5)
    raise Abort("screencap fail " + name)
def swipe(x1, y1, x2, y2, ms=450):
    adb(["shell", "input", "swipe", str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(ms)])
    time.sleep(2.0)
load = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
def measure(a, b):
    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32)
    win = cv2.createHanningWindow((ga.shape[1], ga.shape[0]), cv2.CV_32F)
    (dx, dy), resp = cv2.phaseCorrelate(ga, gb, win)
    return float(dx), float(dy), float(resp)
# 蛇形：右、右、下、左、左、下、右、右
MOVES = [("R", 300, 0), ("R", 300, 0), ("D", 0, 300), ("L", -300, 0), ("L", -300, 0), ("D", 0, 300), ("R", 300, 0), ("R", 300, 0)]
CX, CY = 640, 360
frames = []
img0 = load(shot("p00.png")); frames.append({"tag": "p00", "img": img0, "acc": (0.0, 0.0)})
prev = img0; accx = accy = 0.0
try:
    for i, (name, mx, my) in enumerate(MOVES, 1):
        swipe(CX, CY, CX + mx, CY + my)
        img = load(shot("p%02d_%s.png" % (i, name)))
        dx, dy, resp = measure(prev, img)
        print("move%-2d %s dx=%6.1f dy=%6.1f resp=%.2f" % (i, name, dx, dy, resp), flush=True)
        if resp < 0.45:
            print("  -> low confidence, abort", flush=True); raise Abort("low resp")
        accx += dx; accy += dy
        frames.append({"tag": "p%02d%s" % (i, name), "img": img, "acc": (accx, accy)})
        prev = img
except Abort as e:
    print("ABORT:", e, flush=True)
print("frames:", len(frames), "acc_last:", (round(accx,1), round(accy,1)))
w, h = img0.shape[1], img0.shape[0]
xs = [f["acc"][0] for f in frames]; ys = [f["acc"][1] for f in frames]
minx, maxx = min(xs) - w/2, max(xs) + w/2
miny, maxy = min(ys) - h/2, max(ys) + h/2
W, H = int(maxx-minx), int(maxy-miny)
canvas = np.zeros((H, W, 3), np.float32); weight = np.zeros((H, W), np.float32)
for f in frames:
    img = f["img"].astype(np.float32)
    gx, gy = int(round(f["acc"][0] - minx)), int(round(f["acc"][1] - miny))
    canvas[gy:gy+h, gx:gx+w] += img
    weight[gy:gy+h, gx:gx+w] += 1.0
stitched = (canvas / np.maximum(weight, 1e-9)[..., None]).clip(0, 255).astype(np.uint8)
out = os.path.join(OUT, "stitched.png")
cv2.imencode(".png", stitched)[1].tofile(out)
print("STITCHED %dx%d -> %s" % (stitched.shape[1], stitched.shape[0], out))
