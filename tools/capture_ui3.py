# -*- coding: utf-8 -*-
"""有 UI 采集 v3：自适应方向 + 顺序命名 seq_000.png。"""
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
seq = [0]
def shot():
    p = os.path.join(FR, "seq_%03d.png" % seq[0]); seq[0] += 1
    for _ in range(3):
        r = adb(["exec-out", "screencap", "-p"], timeout=30)
        if r.returncode == 0 and len(r.stdout) > 100000:
            open(p, "wb").write(r.stdout); time.sleep(0.3); return p, cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)
        time.sleep(1.5)
    raise Abort("screencap")
def swipe(x1, y1, x2, y2, ms=550):
    adb(["shell", "input", "swipe", str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(ms)])
    time.sleep(2.2)
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def shift(a, b):
    h, w = a.shape[:2]
    ga = cv2.cvtColor(a[int(h*0.14):int(h*0.86), int(w*0.12):int(w*0.88)], cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(b[int(h*0.14):int(h*0.86), int(w*0.12):int(w*0.88)], cv2.COLOR_BGR2GRAY)
    k1, d1 = orb.detectAndCompute(ga, None); k2, d2 = orb.detectAndCompute(gb, None)
    if d1 is None or d2 is None: return None
    m = sorted(bf.match(d1, d2), key=lambda x: x.distance)[:300]
    if len(m) < 15: return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    d = np.stack([p2[:,0]-p1[:,0], p2[:,1]-p1[:,1]], 1)
    med = np.median(d, 0); inl = float((np.abs(d-med).max(1) < 6).mean())
    return med, inl
CX, CY = 640, 360
shot(); cur = cv2.imdecode(np.fromfile(os.path.join(FR, "seq_000.png"), np.uint8), cv2.IMREAD_COLOR)
dirs = [("L", -500, 0), ("R", 500, 0), ("U", 0, -500), ("D", 0, 500)]
usable = []
for name, mx, my in dirs:
    swipe(CX, CY, CX + mx, CY + my)
    _, img = shot()
    res = shift(cur, img)
    moved = res is not None and abs(res[0][0]) + abs(res[0][1]) > 80 and res[1] > 0.5
    print("probe %s %s usable=%s" % (name, None if res is None else ("(%.0f,%.0f) inl=%.2f" % (res[0][0], res[0][1], res[1])), moved), flush=True)
    swipe(CX + mx, CY + my, CX, CY)
    if moved: usable.append((name, mx, my, abs(res[0][0]) + abs(res[0][1])))
print("usable:", [(u[0], round(u[3])) for u in usable], flush=True)
# 清理探测帧：重命名为 probe_ 前缀（stitch 只读 seq_）
for f in os.listdir(FR):
    pass
# 重新开始：删掉探测帧后重新截首页
probe_files = sorted([f for f in os.listdir(FR) if f.startswith("seq_")])
for f in probe_files:
    os.remove(os.path.join(FR, f))
seq[0] = 0
_, cur = shot()
try:
    for name, mx, my, mv in usable:
        for k in range(2):
            swipe(CX, CY, CX + mx, CY + my)
            _, img = shot()
            res = shift(cur, img)
            if res is None or abs(res[0][0]) + abs(res[0][1]) < 80:
                print(" %s%d stop" % (name, k), flush=True); break
            print(" %s%d shift=(%.0f,%.0f) inl=%.2f" % (name, k, res[0][0], res[0][1], res[1]), flush=True)
            cur = img
        for k in range(3):
            swipe(CX + mx, CY + my, CX, CY)
        _, cur = shot()
except Abort as e:
    print("ABORT:", e, flush=True)
print("final frames:", len([f for f in os.listdir(FR) if f.startswith('seq_')]))
