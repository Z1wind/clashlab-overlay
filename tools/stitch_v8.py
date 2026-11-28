# -*- coding: utf-8 -*-
"""F4 放大 + 蛇形 3x3 采集 + ORB 位移拼接。"""
import os, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
OUT = os.path.join(BASE, "out", "stitch_v8"); os.makedirs(OUT, exist_ok=True)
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
def swipe(x1, y1, x2, y2, ms=500):
    adb(["shell", "input", "swipe", str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(ms)])
    time.sleep(2.2)
load = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
_orb = cv2.ORB_create(4000)
_bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def orb_shift(a, b):
    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    k1, d1 = _orb.detectAndCompute(ga, None); k2, d2 = _orb.detectAndCompute(gb, None)
    if d1 is None or d2 is None: return None
    m = sorted(_bf.match(d1, d2), key=lambda x: x.distance)[:300]
    if len(m) < 15: return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    med = np.median(np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1), 0)
    # 用内点比例作为置信度
    d = np.abs(np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1) - med).max(1)
    inlier = float((d < 6).mean())
    return float(med[0]), float(med[1]), inlier, len(m)
# 放大：发送 F4
ps = os.path.join(BASE, "tools", "ld_key.py")
def send_f4():
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(BASE, "tools", "ld_key.ps1")]
    subprocess.run(cmd, check=False, timeout=60)
print("== zoom in (F4 x2) ==", flush=True)
send_f4()
time.sleep(2.0)
CX, CY = 640, 360
frames = [("p0", load(shot("p00.png")), (0.0, 0.0))]
MOVES = [("R", 500, 0), ("R", 500, 0), ("D", 0, 500), ("L", -500, 0), ("L", -500, 0), ("D", 0, 500), ("R", 500, 0), ("R", 500, 0)]
accx = accy = 0.0
cur = frames[0][1]
try:
    for i, (name, mx, my) in enumerate(MOVES, 1):
        swipe(CX, CY, CX + mx, CY + my)
        img = load(shot("p%02d.png" % i))
        res = orb_shift(cur, img)
        if res is None:
            print("move%d %s ORB failed, abort" % (i, name), flush=True); raise Abort("orb fail")
        dx, dy, inlier, nm = res
        print("move%d %s shift=(%.0f,%.0f) inlier=%.2f matches=%d" % (i, name, dx, dy, inlier, nm), flush=True)
        if inlier < 0.35:
            print("  low inlier, abort", flush=True); raise Abort("low inlier")
        accx += dx; accy += dy
        frames.append(("p%02d" % i, img, (accx, accy)))
        cur = img
except Abort as e:
    print("ABORT:", e, flush=True)
print("frames:", len(frames), "last_acc=(%.0f,%.0f)" % (accx, accy))
w, h = frames[0][1].shape[1], frames[0][1].shape[0]
xs = [o[0] for _,_,o in frames]; ys = [o[1] for _,_,o in frames]
W = int(round(max(xs) - min(xs) + w)); H = int(round(max(ys) - min(ys) + h))
print("canvas", W, "x", H)
acc = np.zeros((H, W, 3), np.float32); cnt = np.zeros((H, W), np.float32)
for tag, img, (dx, dy) in frames:
    x = int(round(dx - min(xs))); y = int(round(dy - min(ys)))
    if x < 0 or y < 0 or x + w > W or y + h > H:
        print("skip out of bounds", tag); continue
    acc[y:y+h, x:x+w] += img.astype(np.float32); cnt[y:y+h, x:x+w] += 1.0
out = (acc / np.maximum(cnt, 1e-9)[..., None]).clip(0, 255).astype(np.uint8)
p = os.path.join(OUT, "stitched.png")
cv2.imencode(".png", out)[1].tofile(p)
print("STITCHED %dx%d -> %s" % (W, H, p))
