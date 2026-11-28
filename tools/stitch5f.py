# -*- coding: utf-8 -*-
"""截图模式 5 帧（中心+四方向）慢速采集与拼接。"""
import os, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
OUT = os.path.join(BASE, "out", "stitch5f"); os.makedirs(OUT, exist_ok=True)
import cv2, numpy as np
class Abort(Exception): pass
def adb(args, timeout=25):
    try: return subprocess.run([ADB] + args, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired: raise Abort("adb timeout")
def shot(name):
    p = os.path.join(OUT, name)
    for _ in range(3):
        r = adb(["exec-out", "screencap", "-p"], timeout=30)
        if r.returncode == 0 and len(r.stdout) > 100000:
            open(p, "wb").write(r.stdout); time.sleep(0.3); return p
        time.sleep(1.5)
    raise Abort("screencap " + name)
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
CX, CY = 640, 360
home = load(shot("c_home.png"))
frames = [("C", home, (0.0, 0.0))]
moves = [("L", -350, 0), ("R", 350, 0), ("U", 0, -280), ("D", 0, 280)]
try:
    for name, mx, my in moves:
        swipe(CX, CY, CX + mx, CY + my)
        img = load(shot("f_%s.png" % name))
        dx, dy, resp = measure(home, img)
        print("%s dx=%6.1f dy=%6.1f resp=%.2f" % (name, dx, dy, resp), flush=True)
        if resp < 0.30:
            print("  low resp, skip", flush=True)
        else:
            frames.append((name, img, (dx, dy)))
        swipe(CX + mx, CY + my, CX, CY)
        back = load(shot("back_%s.png" % name))
        bx, by, br = measure(home, back)
        print("  back residual dx=%.0f dy=%.0f resp=%.2f" % (bx, by, br), flush=True)
        if br < 0.5 or abs(bx) + abs(by) > 80:
            raise Abort("not back home after %s" % name)
except Abort as e:
    print("ABORT:", e, flush=True); 
print("frames:", [(t, tuple(round(v,1) for v in o)) for t, _, o in frames])
w, h = home.shape[1], home.shape[0]
xs = [o[0] for _,_,o in frames]; ys = [o[1] for _,_,o in frames]
minx, maxx = min(xs), max(xs)
miny, maxy = min(ys), max(ys)
W = int(round(maxx - minx + w)); H = int(round(maxy - miny + h))
print("canvas", W, "x", H)
acc = np.zeros((H, W, 3), np.float32); cnt = np.zeros((H, W), np.float32)
for t, img, (dx, dy) in frames:
    x = int(round(dx - minx)); y = int(round(dy - miny))
    acc[y:y+h, x:x+w] += img.astype(np.float32); cnt[y:y+h, x:x+w] += 1.0
out_img = (acc / np.maximum(cnt, 1e-9)[..., None]).clip(0,255).astype(np.uint8)
p = os.path.join(OUT, "stitched5.png")
cv2.imencode(".png", out_img)[1].tofile(p)
print("STITCHED %dx%d -> %s" % (W, H, p))
