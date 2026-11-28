# -*- coding: utf-8 -*-
import os
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
p = os.path.join(BASE, "tools", "desktop_app.py")
t = open(p, encoding="utf-8").read()
old = '''            img_path = os.path.join(get_img_dir(), os.path.basename(str(image_rel)))
            img = cv2.imdecode(np.fromfile(img_path, np.uint8), cv2.IMREAD_COLOR)'''
new = '''            img_path = resolve_image_path(str(image_rel))
            img = cv2.imdecode(np.fromfile(img_path, np.uint8), cv2.IMREAD_COLOR)'''
if old in t:
    t = t.replace(old, new, 1); print("preannotate path patched")
else:
    print("anchor miss")
# smoke2 增加导入测试
old2 = '''                r2 = api.preannotate(corners, [1600, 735], "img/b03.jpg", "standard", keep)
                res = {"modes": modes, "supplement": {"ok": r2.get("ok"), "n": len(r2.get("buildings") or []), "existing": len(keep), "ms": r2.get("ms")}}'''
new2 = '''                r2 = api.preannotate(corners, [1600, 735], "img/b03.jpg", "standard", keep)
                imp = api.import_files([resource_path(os.path.join("img", "b03.jpg"))])
                res = {"modes": modes, "supplement": {"ok": r2.get("ok"), "n": len(r2.get("buildings") or []), "existing": len(keep), "ms": r2.get("ms")},
                       "import": {"ok": imp.get("ok"), "items": len(imp.get("items") or []), "bytes": (imp.get("items") or [{}])[0].get("bytes") if imp.get("items") else None}}'''
if old2 in t:
    t = t.replace(old2, new2, 1); print("smoke import test patched")
else:
    print("smoke anchor miss")
open(p, "w", encoding="utf-8", newline="\n").write(t)
