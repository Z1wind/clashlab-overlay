# -*- coding: utf-8 -*-
"""有 UI 场景：蛇形采集 9 帧到 out/stitch_ui/frames。"""
import os, subprocess, sys, time, shutil
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
FR = os.path.join(BASE, "out", "stitch_ui", "frames")
if os.path.isdir(FR): shutil.rmtree(FR)
os.makedirs(FR, exist_ok=True)
import cv2, numpy as np
class Abort(Exception): pass
def adb(args, timeout=25):
    try: return subprocess.run([ADB] + args, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired: raise Abort("adb timeout")
def shot(name):
    p = os.path.join(FR, name)
    for _ in range(3):
        r = adb(["exec-out", "screencap", "-p"], timeout=30)
        if r.returncode == 0 and len(r.stdout) > 100000:
            open(p, "wb").write(r.stdout); time.sleep(0.3); return p
        time.sleep(1.5)
    raise Abort("screencap " + name)
def swipe(x1, y1, x2, y2, ms=550):
    adb(["shell", "input", "swipe", str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(ms)])
    time.sleep(2.2)
load = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def shift(a, b, mx=0.12, my=0.14):
    h, w = a.shape[:2]
    ga = cv2.cvtColor(a[int(h*my):int(h*(1-my)), int(w*mx):int(w*(1-mx))], cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(b[int(h*my):int(h*(1-my)), int(w*mx):int(w*(1-mx))], cv2.COLOR_BGR2GRAY)
    k1, d1 = orb.detectAndCompute(ga, None); k2, d2 = orb.detectAndCompute(gb, None)
    if d1 is None or d2 is None: return None
    m = sorted(bf.match(d1, d2), key=lambda x: x.distance)[:300]
    if len(m) < 15: return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    d = np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1)
    med = np.median(d, 0); inl = float((np.abs(d-med).max(1) < 6).mean())
    return med, inl
CX, CY = 640, 360
cur = load(shot("00_home.png")); idx = 1
MOVES = [("R", 500, 0), ("R", 500, 0), ("D", 0, 500), ("L", -500, 0), ("L", -500, 0), ("D", 0, 500), ("R", 500, 0), ("R", 500, 0)]
try:
    for name, mx, my in MOVES:
        swipe(CX, CY, CX + mx, CY + my)
        img = load(shot("%02d_%s.png" % (idx, name)))
        res = shift(cur, img)
        if res is None:
            print("move %s ORB fail, stop" % name, flush=True); break
        med, inl = res
        print("move %s shift=(%.0f,%.0f) inl=%.2f" % (name, med[0], med[1], inl), flush=True)
        if inl < 0.35 or abs(med[0]) + abs(med[1]) < 60:
            print("  -> limit/unreliable, stop", flush=True); break
        cur = img; idx += 1
except Abort as e:
    print("ABORT:", e, flush=True)
print("saved", idx, "frames")
