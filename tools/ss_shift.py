# -*- coding: utf-8 -*-
import cv2, numpy as np, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
A = cv2.imdecode(np.fromfile(os.path.join(BASE,"out","ss_A.png"), np.uint8), cv2.IMREAD_GRAYSCALE).astype(np.float32)
B = cv2.imdecode(np.fromfile(os.path.join(BASE,"out","ss_B.png"), np.uint8), cv2.IMREAD_GRAYSCALE).astype(np.float32)
win = cv2.createHanningWindow((A.shape[1], A.shape[0]), cv2.CV_32F)
(dx, dy), resp = cv2.phaseCorrelate(A, B, win)
print("phase shift dx=%.1f dy=%.1f resp=%.3f" % (dx, dy, resp))
M = np.float32([[1,0,-dx],[0,1,-dy]])
B2 = cv2.warpAffine(B, M, (B.shape[1], B.shape[0]))
corr = float(np.corrcoef(A.ravel(), B2.ravel())[0,1])
print("aligned_corr=%.3f" % corr)
