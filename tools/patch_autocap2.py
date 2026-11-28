# -*- coding: utf-8 -*-
import os
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
p = os.path.join(BASE, "tools", "auto_capture.py")
t = open(p, encoding="utf-8").read()
# 1) UI 掩码更宽容 + 膨胀
old = '''    ui_mask = (md < 12) if len(imgs) > 1 else np.zeros((h, w), bool)'''
new = '''    if len(imgs) > 1:
        ui_mask = (md < 30)
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        ui_mask = cv2.dilate(ui_mask.astype(np.uint8), k).astype(bool)
    else:
        ui_mask = np.zeros((h, w), bool)'''
t = t.replace(old, new, 1)
# 2) 自检阈值 0.3% -> 0.2%，且要 >=3 帧
t = t.replace("if ratio <= 0.003:", "if ratio <= 0.002:")
t = t.replace("if len(all_frames) < 3:", "if len(all_frames) < 3:")
t = t.replace("status = \"NEED_RESCUE\" if ratio > 0.01 else \"PASS_WITH_INPAINT\"",
              "status = \"NEED_RESCUE\" if ratio > 0.002 else \"PASS_WITH_INPAINT\"")
open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched ui mask + thresholds")
