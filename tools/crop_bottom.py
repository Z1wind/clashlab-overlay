# -*- coding: utf-8 -*-
import cv2, numpy as np, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
img = cv2.imdecode(np.fromfile(os.path.join(BASE,"out","after_f5.png"), np.uint8), cv2.IMREAD_COLOR)
h, w = img.shape[:2]
# 底部 240px、中间 900px 宽
crop = img[h-240:h, (w-900)//2:(w+900)//2]
p = os.path.join(BASE, "out", "crop_bottom.png")
cv2.imencode(".png", crop)[1].tofile(p)
print("crop", crop.shape, p)
