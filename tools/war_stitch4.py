# -*- coding: utf-8 -*-
"""部落战拼接 v4：实测位移回中 + 每个方向按实测累计，校验后才采信。"""
import os, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
OUT = os.path.join(BASE, "out", "war_stitch4"); os.makedirs(OUT, exist_ok=True)
import cv2, numpy as np
def shot(name):
    p = os.path.join(OUT, name)
    with open(p, "wb") as f: subprocess.run([ADB, "exec-out", "screencap", "-p"], stdout=f, check=True, timeout=60)
    return p
def swipe(x1, y1, x2, y2, ms=350):
    subprocess.run([ADB, "shell", "input", "swipe", str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(ms)], check=True, timeout=30)
    time.sleep(0.8)
load = lambda p: cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
CROP = (0.15, 0.28, 0.85, 0.80)
CX, CY = 640, 380
def gcor(img):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = int(w*CROP[0]), int(h*CROP[1]), int(w*CROP[2]), int(h*CROP[3])
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)[y0:y1, x0:x1]
def measure(a_img, b_img):
    a, b = gcor(a_img), gcor(b_img)
    win = cv2.createHanningWindow((a.shape[1], a.shape[0]), cv2.CV_32F)
    (dx, dy), resp = cv2.phaseCorrelate(a, b, win)
    return float(dx), float(dy), float(resp)
HOME = load(shot("home.png"))
def at_home(img, tol=60):
    dx, dy, resp = measure(HOME, img)
    return (abs(dx) < tol and abs(dy) < tol and resp > 0.5), (dx, dy, resp)
def drag(dx, dy):
    # 内容位移 -> 手指拖动（1:1 近似）
    swipe(CX, CY, CX - dx, CY - dy)
    time.sleep(0.2)
def return_home(img):
    for attempt in range(4):
        ok, (dx, dy, resp) = at_home(img)
        if ok: return img
        print("  return_home attempt%d residual dx=%.0f dy=%.0f resp=%.2f" % (attempt, dx, dy, resp), flush=True)
        drag(dx, dy)
        img = load(shot("rt%d.png" % attempt))
    return img
frames = []
def grab(tag):
    img = load(shot(tag + ".png")); frames.append({"tag": tag, "img": img}); return img
cur = grab("c0")
print("crop corr size", gcor(cur).shape)
for (sx, sy, name) in ((1,0,"hR"), (-1,0,"hL"), (0,-1,"vU"), (0,1,"vD")):
    print("== direction", name, flush=True)
    accx = accy = 0.0
    prev = cur
    for k in range(4):
        swipe(CX, CY, CX + sx*180, CY + sy*180)
        img = grab("%s%d" % (name, k))
        dx, dy, resp = measure(prev, img)
        print("  step%d dx=%.1f dy=%.1f resp=%.3f" % (k, dx, dy, resp), flush=True)
        if resp < 0.35 or (abs(dx) + abs(dy)) < 45:
            print("  -> edge/unreliable, stop direction", flush=True)
            img = load(shot("%s_bad%d.png" % (name, k)))
            frames.pop()  # 丢弃不可信帧
            cur = return_home(prev)
            break
        accx += dx; accy += dy
        prev = img; cur = img
    else:
        cur = return_home(prev)
print("accepted:", [f["tag"] for f in frames])
