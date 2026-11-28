# -*- coding: utf-8 -*-
import os
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
p = os.path.join(BASE, "tools", "auto_capture.py")
t = open(p, encoding="utf-8").read()
old = '''out, ratio, status = best
if status == "RETRY":
    if holes.any():
        out = cv2.inpaint(out, holes.astype(np.uint8)*255, 5, cv2.INPAINT_TELEA)
    status = "NEED_RESCUE" if ratio > 0.01 else "PASS_WITH_INPAINT"'''
new = '''out, ratio, status = best
if len(all_frames) < 3:
    status = "NEED_RESCUE"
    print("!! 帧数不足（%d），说明当前视角无法拖动/拖动受限，不能保证完整覆盖 -> 需切到可自由拖动的视图（如截图模式）重采" % len(all_frames), flush=True)
elif status == "RETRY":
    if holes.any():
        out = cv2.inpaint(out, holes.astype(np.uint8)*255, 5, cv2.INPAINT_TELEA)
    status = "NEED_RESCUE" if ratio > 0.01 else "PASS_WITH_INPAINT"'''
if old in t:
    t = t.replace(old, new, 1)
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("self-check rule updated")
else:
    print("anchor miss")
