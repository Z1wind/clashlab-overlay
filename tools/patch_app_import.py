# -*- coding: utf-8 -*-
import os
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
p = os.path.join(BASE, "tools", "desktop_app.py")
t = open(p, encoding="utf-8").read()
if "IMPORT_DIR" in t:
    print("already patched"); raise SystemExit(0)
# 1) 常量与映射
t = t.replace('APP_TITLE = "ClashLab 阵型标注（桌面版 v3.0）"',
'''APP_TITLE = "ClashLab 阵型标注（桌面版 v3.1 · 支持导入图片）"''', 1)
t = t.replace('EXPORT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "ClashLab标注")',
'''EXPORT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "ClashLab标注")
if getattr(sys, "frozen", False):
    APP_BASE = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMPORT_DIR = os.path.join(APP_BASE, "clashlab_imports")
IMPORT_MAP = {}   # image_id -> 本地文件路径''', 1)
# 2) 图像路径解析
t = t.replace('''def get_img_dir():''', '''def resolve_image_path(image_rel):
    if image_rel in IMPORT_MAP:
        return IMPORT_MAP[image_rel]
    if isinstance(image_rel, str) and image_rel.startswith("import/"):
        cand = os.path.join(IMPORT_DIR, os.path.basename(image_rel))
        if os.path.exists(cand):
            return cand
    return os.path.join(get_img_dir(), image_rel)

def get_img_dir():''', 1)
# 3) preannotate 使用解析后的路径
t = t.replace('img = cv2.imdecode(np.fromfile(os.path.join(get_img_dir(), image_rel), np.uint8), cv2.IMREAD_COLOR)',
              'img_path = resolve_image_path(image_rel)\n            img = cv2.imdecode(np.fromfile(img_path, np.uint8), cv2.IMREAD_COLOR)', 1)
# 4) 新增导入 API（open_image / import_files）
anchor = "    def open_export_dir(self):"
add = '''    def _import_paths(self, paths):
        import base64, shutil
        os.makedirs(IMPORT_DIR, exist_ok=True)
        items = []
        for src in paths:
            try:
                ext = os.path.splitext(src)[1].lower() or ".jpg"
                base = os.path.splitext(os.path.basename(src))[0]
                safe = "".join(ch for ch in base if ch.isalnum() or ch in ("-", "_"))[:40] or "img"
                dst_name = safe + ext
                dst = os.path.join(IMPORT_DIR, dst_name)
                i = 1
                while os.path.exists(dst):
                    dst_name = "%s_%d%s" % (safe, i, ext); dst = os.path.join(IMPORT_DIR, dst_name); i += 1
                shutil.copyfile(src, dst)
                raw = open(dst, "rb").read()
                mime = "image/png" if ext == ".png" else "image/jpeg"
                data_url = "data:%s;base64,%s" % (mime, base64.b64encode(raw).decode())
                image_id = "import/" + dst_name
                IMPORT_MAP[image_id] = dst
                items.append({"id": image_id, "name": dst_name, "data_url": data_url, "bytes": len(raw)})
            except Exception as e:
                items.append({"error": str(e)[:120], "name": os.path.basename(src)})
        return {"ok": True, "items": items, "dir": IMPORT_DIR}

    def import_files(self, paths):
        return self._import_paths(list(paths or []))

    def open_image(self):
        try:
            dialog = webview.windows[0].create_file_dialog(
                webview.OPEN_DIALOG, allow_multiple=True,
                file_types=("图片 (*.jpg;*.jpeg;*.png;*.webp)", "所有文件 (*.*)"))
            if not dialog:
                return {"ok": False, "items": [], "reason": "cancelled"}
            return self._import_paths(list(dialog))
        except Exception as e:
            return {"ok": False, "items": [], "error": str(e)[:200]}

    def open_import_dir(self):
        os.makedirs(IMPORT_DIR, exist_ok=True)
        try:
            os.startfile(IMPORT_DIR)
        except Exception:
            pass
        return {"ok": True, "dir": IMPORT_DIR}

'''
if anchor in t:
    t = t.replace(anchor, add + anchor, 1)
else:
    print("anchor miss"); raise SystemExit(1)
open(p, "w", encoding="utf-8", newline="\n").write(t)
print("desktop_app v3.1 import feature added")
