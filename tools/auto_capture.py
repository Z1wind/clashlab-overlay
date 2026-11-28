# -*- coding: utf-8 -*-
"""带自检的自动采集拼接：
1) 多方向拖动采集帧（每步 ORB 校验位移）
2) 静态 UI 检测 + 最近有效源拼接
3) 自检：阵型区域黑块比例 > 阈值 → 继续补采；仍不达标 → 明确报「需重截」
用法：python tools/auto_capture.py [输出名]
"""
import os, subprocess, sys, time, json, shutil
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
ADB = r"E:\leidian\LDPlayer9\adb.exe"
OUT = os.path.join(BASE, "out", "auto_capture")
os.makedirs(OUT, exist_ok=True)
import cv2, numpy as np
class Abort(Exception): pass
def adb(args, timeout=25):
    try: return subprocess.run([ADB] + args, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired: raise Abort("adb timeout")
seq = [0]
def shot():
    p = os.path.join(OUT, "f_%03d.png" % seq[0]); seq[0] += 1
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
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def orb_shift(a, b):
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
def home(img):
    return img
frames = []      # list of (img, (acc_x, acc_y)) 相对首页
def capture_round(home_img, exist_frames):
    """在当前视角四方向探索，收集可动方向的帧。"""
    added = []
    dirs = [("L", -450, 0), ("R", 450, 0), ("U", 0, -450), ("D", 0, 450)]
    for name, mx, my in dirs:
        cur = home_img if not added else home_img
        swipe(CX, CY, CX + mx, CY + my)
        img = shot()
        res = orb_shift(cur, img)
        if res is None or res[1] < 0.5 or abs(res[0][0]) + abs(res[0][1]) < 80:
            swipe(CX + mx, CY + my, CX, CY)  # 回中
            continue
        # 沿该方向继续最多 2 步
        base_img = cur; d = res[0]
        accx, accy = 0.0, 0.0
        step = 0
        while step < 3:
            accx -= d[0]; accy -= d[1]
            added.append((img, (accx, accy)))
            print("  dir %s step%d shift=(%.0f,%.0f) acc=(%.0f,%.0f)" % (name, step, d[0], d[1], accx, accy), flush=True)
            step += 1
            prev = img
            swipe(CX, CY, CX + mx, CY + my)
            img = shot()
            res2 = orb_shift(prev, img)
            if res2 is None or res2[1] < 0.5 or abs(res2[0][0]) + abs(res2[0][1]) < 80:
                break
            d = res2[0]
        for _ in range(step):
            swipe(CX + mx, CY + my, CX, CY)
    return added
def stitch(all_frames):
    imgs = [f[0] for f in all_frames]
    h, w = imgs[0].shape[:2]
    offs = [f[1] for f in all_frames]
    xs = [o[0] for o in offs]; ys = [o[1] for o in offs]
    minx, miny = min(xs), min(ys)
    W = int(round(max(xs)-minx+w)); H = int(round(max(ys)-miny+h))
    # 1) 中值画布
    tmp = np.zeros((H, W, 3), np.float32); cnt = np.zeros((H, W), np.float32)
    for img, (dx, dy) in zip(imgs, offs):
        x = int(round(dx-minx)); y = int(round(dy-miny))
        tmp[y:y+h, x:x+w] += img.astype(np.float32); cnt[y:y+h, x:x+w] += 1.0
    med = tmp / np.maximum(cnt, 1e-9)[..., None]
    # 2) 对齐后差异 => UI/动画掩码（每帧）
    bestd = np.full((H, W), 1e18, np.float32); out = np.zeros((H, W, 3), np.uint8)
    valid = np.zeros((H, W), bool)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5))
    for img, (dx, dy) in zip(imgs, offs):
        x = int(round(dx-minx)); y = int(round(dy-miny))
        diff = np.abs(img.astype(np.float32) - med[y:y+h, x:x+w]).max(2)
        bad = cv2.dilate((diff > 80).astype(np.uint8), k).astype(bool)
        ok = ~bad
        yy, xx = np.mgrid[0:h, 0:w]
        cxf = x + w/2.0; cyf = y + h/2.0
        dist = ((xx + x - cxf)**2 + (yy + y - cyf)**2).astype(np.float32)
        sb = bestd[y:y+h, x:x+w]; so = out[y:y+h, x:x+w]
        m = (dist < sb) & ok
        sb[m] = dist[m]; so[m] = img[m]
        bestd[y:y+h, x:x+w] = sb; out[y:y+h, x:x+w] = so
        valid[y:y+h, x:x+w] |= ok
    holes = ~valid
    hx0, hx1 = int(W*0.15), int(W*0.85)
    hy0, hy1 = int(H*0.15), int(H*0.85)
    hole_ratio = float(holes[hy0:hy1, hx0:hx1].mean())
    return out, holes, hole_ratio, W, H
print("== 首页 ==", flush=True)
home_img = shot()
all_frames = [(home_img, (0.0, 0.0))]
added = capture_round(home_img, all_frames)
all_frames += added
print("frames total:", len(all_frames), flush=True)
best = None
for attempt in range(2):
    out, holes, ratio, W, H = stitch(all_frames)
    print("attempt %d: hole_ratio_base=%.3f%%  frames=%d canvas=%dx%d" % (attempt, ratio*100, len(all_frames), W, H), flush=True)
    if ratio <= 0.002:
        if holes.any():
            out = cv2.inpaint(out, holes.astype(np.uint8)*255, 5, cv2.INPAINT_TELEA)
        best = (out, ratio, "PASS")
        break
    best = (out, ratio, "RETRY")
    # 补采一轮
    more = capture_round(home_img, all_frames)
    if not more:
        print("  无更多可动方向，停止补采", flush=True)
        break
    all_frames += more
out, ratio, status = best
if len(all_frames) < 3:
    status = "NEED_RESCUE"
    print("!! 帧数不足（%d），说明当前视角无法拖动/拖动受限，不能保证完整覆盖 -> 需切到可自由拖动的视图（如截图模式）重采" % len(all_frames), flush=True)
elif status == "RETRY":
    if holes.any():
        out = cv2.inpaint(out, holes.astype(np.uint8)*255, 5, cv2.INPAINT_TELEA)
    status = "NEED_RESCUE" if ratio > 0.002 else "PASS_WITH_INPAINT"
name = sys.argv[1] if len(sys.argv) > 1 else "capture"
p = os.path.join(OUT, name + ".png")
cv2.imencode(".png", out)[1].tofile(p)
rep = {"file": p, "frames": len(all_frames), "canvas": [W, H], "hole_ratio_base": ratio, "status": status}
json.dump(rep, open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("RESULT:", json.dumps(rep, ensure_ascii=False))
