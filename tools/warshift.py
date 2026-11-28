# -*- coding: utf-8 -*-
import cv2, numpy as np, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
A = cv2.imdecode(np.fromfile(os.path.join(BASE,"out","war_A.png"), np.uint8), cv2.IMREAD_GRAYSCALE)
B = cv2.imdecode(np.fromfile(os.path.join(BASE,"out","war_B.png"), np.uint8), cv2.IMREAD_GRAYSCALE)
print("A", A.shape, "B", B.shape)
# 去掉顶部/底部 UI，取中间地图区域做相位相关
y0, y1 = int(A.shape[0]*0.25), int(A.shape[0]*0.85)
x0, x1 = int(A.shape[1]*0.10), int(A.shape[1]*0.90)
a = A[y0:y1, x0:x1].astype(np.float32); b = B[y0:y1, x0:x1].astype(np.float32)
win = cv2.createHanningWindow((a.shape[1], a.shape[0]), cv2.CV_32F)
(shift_x, shift_y), resp = cv2.phaseCorrelate(a, b, win)
print("phase_shift dx=%.1f dy=%.1f response=%.3f" % (shift_x, shift_y, resp))
# 简易相关性：把 B 按估计位移平移后比对
M = np.float32([[1,0,-shift_x],[0,1,-shift_y]])
b2 = cv2.warpAffine(b, M, (b.shape[1], b.shape[0]))
corr = float(np.corrcoef(a.ravel(), b2.ravel())[0,1])
print("aligned_corr=%.3f" % corr)
