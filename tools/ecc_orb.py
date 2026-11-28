# -*- coding: utf-8 -*-
import cv2, numpy as np, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
A = cv2.imdecode(np.fromfile(os.path.join(BASE,"out","v_A.png"), np.uint8), cv2.IMREAD_GRAYSCALE)
B = cv2.imdecode(np.fromfile(os.path.join(BASE,"out","v_B.png"), np.uint8), cv2.IMREAD_GRAYSCALE)
A32 = A.astype(np.float32)/255.0; B32 = B.astype(np.float32)/255.0
for name, w in (("full", 1.0),):
    warp = np.array([[1,0,0],[0,1,0]], np.float32)
    try:
        cc, warp = cv2.findTransformECC(A32, B32, warp, cv2.MOTION_TRANSLATION,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6))
        print("ECC cc=%.3f shift=%.1f,%.1f" % (cc, warp[0,2], warp[1,2]))
    except cv2.error as e:
        print("ECC failed", e)
# ORB 特征
orb = cv2.ORB_create(4000)
k1, d1 = orb.detectAndCompute(A, None); k2, d2 = orb.detectAndCompute(B, None)
print("keypoints", len(k1) if k1 else 0, len(k2) if k2 else 0)
if d1 is not None and d2 is not None:
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    m = sorted(bf.match(d1, d2), key=lambda x: x.distance)[:300]
    if len(m) >= 10:
        p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
        dxs = p2[:,0]-p1[:,0]; dys = p2[:,1]-p1[:,1]
        med = np.median(np.stack([dxs, dys], 1), 0)
        print("ORB matches", len(m), "median shift dx=%.1f dy=%.1f" % (med[0], med[1]))
