# -*- coding: utf-8 -*-
import cv2, numpy as np, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
A = cv2.imdecode(np.fromfile(os.path.join(BASE,"out","v_A.png"), np.uint8), cv2.IMREAD_GRAYSCALE).astype(np.float32)
B = cv2.imdecode(np.fromfile(os.path.join(BASE,"out","v_B.png"), np.uint8), cv2.IMREAD_GRAYSCALE).astype(np.float32)
win = cv2.createHanningWindow((A.shape[1], A.shape[0]), cv2.CV_32F)
(dx, dy), resp = cv2.phaseCorrelate(A, B, win)
print("A->B dx=%.1f dy=%.1f resp=%.3f" % (dx, dy, resp))
