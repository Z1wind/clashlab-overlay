# -*- coding: utf-8 -*-
import os
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
p = os.path.join(BASE, "tools", "auto_capture.py")
t = open(p, encoding="utf-8").read()
t = t.replace("bad = cv2.dilate((diff > 55).astype(np.uint8), k).astype(bool)",
              "bad = cv2.dilate((diff > 80).astype(np.uint8), k).astype(bool)", 1)
t = t.replace("k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7,7))",
              "k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5))", 1)
open(p, "w", encoding="utf-8", newline="\n").write(t)
print("relaxed ui mask")
