# -*- coding: utf-8 -*-
"""有 UI 连续向下采集 5 帧（seq 顺序）。"""
import os, subprocess, sys, time, shutil
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
FR = os.path.join(BASE, "out", "stitch_ui", "frames2")
if os.path.isdir(FR): shutil.rmtree(FR)
os.makedirs(FR, exist_ok=True)
import cv2, numpy as np
class Abort(Exception): pass
def adb(args, timeout=25):
    try: return subprocess.run([ADB] + args, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired: raise Abort("adb timeout")
seq = [0]
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def shot():
    p = os.path.join(FR, "seq_%03d.png" % seq[0]); seq[0] += 1
    for _ in range(3):
        r = adb(["exec-out", "screencap", "-p"], timeout=30)
        if r.returncode == 0 and len(r.stdout) > 100000:
            open(p, "wb").write(r.stdout); time.sleep(0.3)
            return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)
        time.sleep(1.5)
    raise Abort("screencap")
def swipe(x1, y1, x2, y2, ms=550):
    adb(["shell", "input", "swipe", str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(ms)])
    time.sleep(2.2)
def sh(a, b):
    h, w = a.shape[:2]
    ga = cv2.cvtColor(a[int(h*0.14):int(h*0.86), int(w*0.12):int(w*0.88)], cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(b[int(h*0.14):int(h*0.86), int(w*0.12):int(w*0.88)], cv2.COLOR_BGR2GRAY)
    k1, d1 = orb.detectAndCompute(ga, None); k2, d2 = orb.detectAndCompute(gb, None)
    m = sorted(bf.match(d1, d2), key=lambda x: x.distance)[:300]
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    d = np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1)
    return np.median(d, 0)
CX, CY = 640, 360
try:
    cur = shot()
    for i in range(4):
        swipe(CX, CY, CX, CY + 500)
        img = shot()
        med = sh(cur, img)
        print("frame %d shift=(%.0f,%.0f)" % (i+1, med[0], med[1]), flush=True)
        if abs(med[0]) + abs(med[1]) < 60:
            print("  no move, stop", flush=True); break
        cur = img
except Abort as e:
    print("ABORT:", e, flush=True)
print("frames:", len(os.listdir(FR)))
