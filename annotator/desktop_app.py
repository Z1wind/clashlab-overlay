# -*- coding: utf-8 -*-
"""桌面版标注器：原生窗口（WebView2），直接保存 JSON 到导出目录。"""
import json, os, sys
import webview

if not getattr(sys, 'frozen', False):
    _ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _ROOT not in sys.path:
        sys.path.insert(0, _ROOT)

APP_TITLE = "ClashLab 阵型标注（桌面版 v6.3 · annotator 子目录 + 25 张标注 + 高亮检查 + 分等级上限）"
def _default_export_dir():
    for drive in ("E:\\", "D:\\"):
        if os.path.isdir(drive):
            return os.path.join(drive, "ClashLab", "exports")
    return os.path.join(os.path.expanduser("~"), "Downloads", "ClashLab标注")
EXPORT_DIR = _default_export_dir()
if getattr(sys, "frozen", False):
    APP_BASE = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMPORT_DIR = os.path.join(APP_BASE, "clashlab_imports")
IMPORT_MAP = {}   # image_id -> 本地文件路径

def resource_path(rel):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, rel)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist", rel)

_ANNOTATOR = None
IMG_DIR = None

def get_annotator():
    global _ANNOTATOR
    if _ANNOTATOR is None:
        from annotator.preannotate_core import HybridAnnotator
        _ANNOTATOR = HybridAnnotator(
            resource_path(os.path.join("models", "hybrid_gate.onnx")),
            resource_path(os.path.join("models", "hybrid_emb.onnx")),
            resource_path(os.path.join("models", "hybrid_protos.npz")),
            resource_path(os.path.join("models", "hybrid_meta.json")),
            caps_path=resource_path(os.path.join("models", "hybrid_caps.json")),
        )
    return _ANNOTATOR

def resolve_image_path(image_rel):
    if image_rel in IMPORT_MAP:
        return IMPORT_MAP[image_rel]
    if isinstance(image_rel, str) and image_rel.startswith("import/"):
        cand = os.path.join(IMPORT_DIR, os.path.basename(image_rel))
        if os.path.exists(cand):
            return cand
    name = os.path.basename(str(image_rel))
    return os.path.join(get_img_dir(), name)

def get_img_dir():
    global IMG_DIR
    if IMG_DIR is None:
        IMG_DIR = resource_path("img")
    return IMG_DIR

class Api:
    def save_json(self, name, content):
        try:
            os.makedirs(EXPORT_DIR, exist_ok=True)
            base = os.path.splitext(os.path.basename(name or "annot.json"))[0] or "annot"
            path = os.path.join(EXPORT_DIR, base + ".json")
            i = 2
            while os.path.exists(path):
                path = os.path.join(EXPORT_DIR, "%s_%d.json" % (base, i)); i += 1
            with open(path, "w", encoding="utf-8") as f:
                f.write(content or "")
            return {"ok": True, "path": path}
        except Exception as e:
            return {"ok": False, "error": str(e)}


    def preannotate(self, corners_norm, image_size, image_rel, mode="standard", existing=None, th=None):
        import time
        try:
            import cv2, numpy as np
            from clashlab.assets import STATS
            img_path = resolve_image_path(str(image_rel))
            img = cv2.imdecode(np.fromfile(img_path, np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                return {"ok": False, "error": "image not found: " + img_path}
            wn, hn = float(image_size[0]), float(image_size[1])
            quad = [[float(u) * wn, float(v) * hn] for u, v in corners_norm]
            from clashlab.anchors import cell_center_to_tile
            t0 = time.time()
            # 2026-11-30 调参：双相位扫描 + 降阈值（6 张 TH16 实测 P .809→.789 / R .603→.738 / F1 .691→.763）
            cfg = {
                "standard": (0.60, 0.75, (0.0, 0.5)),
                "recall": (0.50, 0.65, (0.0, 0.5)),
                "precise": (0.85, 0.90, (0.0, 0.5)),
            }.get(mode, (0.60, 0.75, (0.0, 0.5)))
            out = get_annotator().detect(img, quad, gate_th=cfg[0], emb_th=cfg[1], phases=cfg[2], th=(int(th) if th else None))
            if existing:
                ex = [(float(a), float(b)) for a, b in existing]
                out = [o for o in out if all(abs(o["center"][0]-a) + abs(o["center"][1]-b) > 1.2 for a, b in ex)]
            ms = int((time.time() - t0) * 1000)
            buildings = []
            for o in out:
                cx, cy = o["center"]
                # 模型锚点=格子中心（label tile 为占地左上角）：tile = floor(center)
                tx, ty = cell_center_to_tile(cx, cy)
                if tx < 0 or ty < 0 or tx > 43 or ty > 43:
                    continue
                buildings.append({"type": o["type"], "tile": [tx, ty]})
            return {"ok": True, "buildings": buildings, "ms": ms}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def suggest_missing(self, corners_norm, image_size, image_rel, existing=None, th=None):
        """低阈值补漏候选：返回当前建筑之外疑似漏标的建筑（青色虚线圈）。"""
        import time
        try:
            import cv2, numpy as np
            from clashlab.assets import STATS
            img_path = resolve_image_path(str(image_rel))
            img = cv2.imdecode(np.fromfile(img_path, np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                return {"ok": False, "error": "image not found"}
            wn, hn = float(image_size[0]), float(image_size[1])
            quad = [[float(u) * wn, float(v) * hn] for u, v in corners_norm]
            t0 = time.time()
            from clashlab.anchors import cell_center_to_tile
            _th = int(th) if th else None
            _caps = None
            try:
                _ct = get_annotator().caps_table.get(_th) or {}
                _caps = {k: max(1, int(round(v * 1.25))) for k, v in _ct.items()}
            except Exception:
                _caps = None
            out = get_annotator().detect(img, quad, gate_th=0.50, emb_th=0.65,
                                        phases=(0.0, 0.5), caps=_caps, th=_th)
            ex = [(float(a), float(b)) for a, b in (existing or [])]
            cand = []
            for o in out:
                cx, cy = o["center"]
                if any(abs(cx - a) + abs(cy - b) <= 1.2 for a, b in ex):
                    continue
                tx, ty = cell_center_to_tile(cx, cy)
                if tx < 0 or ty < 0 or tx > 43 or ty > 43:
                    continue
                cand.append({"type": o["type"], "tile": [tx, ty], "center": [cx, cy]})
            return {"ok": True, "buildings": cand, "ms": int((time.time() - t0) * 1000)}
        except Exception as e:
            return {"ok": False, "error": str(e)[:200]}

    def export_hud_calib(self, corners_norm, image_size):
        """把四角标定写成覆盖层可读的 config/view_quads.json。"""
        import sys as _sys
        try:
            from tools.calib_to_overlay import build_view_quads, write_view_quads, accepted_by_overlay
            import os as _os
            root = (_os.path.dirname(_os.path.abspath(_sys.executable))
                    if getattr(_sys, 'frozen', False)
                    else _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
            doc = build_view_quads({'corners_norm': corners_norm, 'image_size': image_size},
                                   'annotator')
            if not accepted_by_overlay(doc):
                return {'ok': False, 'error': '未通过覆盖层验收条件'}
            path = write_view_quads(doc, _os.path.join(root, 'config', 'view_quads.json'))
            return {'ok': True, 'path': path}
        except Exception as e:
            return {'ok': False, 'error': str(e)[:200]}

    def _import_paths(self, paths):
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

    def open_export_dir(self):
        try:
            os.makedirs(EXPORT_DIR, exist_ok=True)
            os.startfile(EXPORT_DIR)
            return {"ok": True, "path": EXPORT_DIR}
        except Exception as e:
            return {"ok": False, "error": str(e)}

def main():
    html = resource_path("ClashLabAnnotator_Desktop_v63.html")
    if not os.path.exists(html):
        html = resource_path("ClashLabAnnotator_HTML_v1.1.html")
    api = Api()
    win = webview.create_window(APP_TITLE, url=html, js_api=api,
                                width=1660, height=980, min_size=(1100, 650),
                                text_select=True)
    smoke_env = os.environ.get("CLASHLAB_SMOKE", "")
    smoke = int(smoke_env) if smoke_env.isdigit() else (1 if smoke_env == "1" else 0)
    smoke = 1 if smoke == 1 else (2 if smoke == 2 else 0)
    if smoke == 1:
        def on_loaded():
            try:
                title = win.evaluate_js("document.title")
                imgs = win.evaluate_js("(window.IMGIDS||[]).length")
                pair = win.evaluate_js('JSON.stringify([(window.IMAGES||[]).length,(window.IMGIDS||[]).length])')
                newtype = win.evaluate_js("(typeof SNAME!=='undefined' && SNAME['squad-barracks']) ? SNAME['squad-barracks'] : 'missing'")
                sc = None
                try:
                    sc1 = win.evaluate_js('JSON.stringify(window.__shortcutState?window.__shortcutState():{})')
                    win.evaluate_js('window.__press&&window.__press("f")')
                    sc2 = win.evaluate_js('JSON.stringify(window.__shortcutState?window.__shortcutState():{})')
                    win.evaluate_js('window.__press&&window.__press("]")')
                    sc3 = win.evaluate_js('JSON.stringify(window.__shortcutState?window.__shortcutState():{})')
                    sc = [sc1, sc2, sc3]
                except Exception as ex:
                    sc = 'ERR:' + str(ex)[:80]
                ocv = None
                try:
                    ocv = win.evaluate_js("JSON.stringify(window.__orderCorners([[0.0,0.5],[0.5,0.0],[1.0,0.5],[0.5,1.0]]))")          
                except Exception as ex:
                    ocv = "ERR:" + str(ex)[:80]
                sug = None
                try:
                    _sg = api.suggest_missing([[0.106, 0.51], [0.491, -0.104], [0.875, 0.508], [0.489, 1.133]], [1600, 735], "img/b23.jpg", [], 16)
                    sug = len((_sg or {}).get("buildings") or []) if _sg.get("ok") else _sg.get("error")
                except Exception as ex:
                    sug = "ERR:" + str(ex)[:80]
                pan = None
                try:
                    _pr = api.preannotate([[0.106, 0.51], [0.491, -0.104], [0.875, 0.508], [0.489, 1.133]], [1600, 735], "img/b23.jpg", "standard", None, 16)
                    pan = len((_pr or {}).get("buildings") or []) if _pr.get("ok") else _pr.get("error")
                except Exception as ex:
                    pan = "ERR:" + str(ex)[:80]
                cal = None
                try:
                    cal = api.export_hud_calib([[0.106, 0.51], [0.491, -0.104], [0.875, 0.508], [0.489, 1.133]], [1600, 736])
                except Exception as ex:
                    cal = {"ok": False, "error": str(ex)[:80]}
                thv = win.evaluate_js("(document.getElementById('thSel')||{}).value||'missing'")
                caps = None
                try:
                    caps = len((get_annotator().caps16 or {}))
                except Exception as ex:
                    caps = "ERR:" + str(ex)[:60]
                hl = win.evaluate_js("(function(){var b=document.getElementById('btnHl');if(!b)return 'missing';if(typeof hlSet!=='function')return 'nohlSet';hlSet('town-hall');var setr=[window.hlOn,window.hlType,document.getElementById('hlpanel').style.display].join(',');var c=document.getElementById('hlClear');if(!c)return 'nohlClear|set='+setr;c.click();var clr=[window.hlOn,window.hlType,document.getElementById('btnHl').textContent,document.getElementById('hlpanel').style.display].join(',');return 'ok|set='+setr+'|clear='+clr;})()")
                win.evaluate_js("document.getElementById('tip').textContent")
                r = api.save_json("smoke_test.json", json.dumps({"ok": True, "title": title, "images": imgs}, ensure_ascii=False))
                with open(os.path.join(os.path.dirname(sys.executable if getattr(sys, "frozen", False) else __file__), "smoke_result.json"), "w", encoding="utf-8") as f:
                    json.dump({"title": title, "images": imgs, "newtype": newtype, "hl": hl, "caps": caps, "cal": cal, "th": thv, "pair": pair, "oc": ocv, "pre": pan, "sug": sug, "sc": sc, "save": r}, f, ensure_ascii=False)
                print("SMOKE_OK", title, imgs, pair, newtype, hl, caps, cal, thv, ocv, pan, sug, sc, r, flush=True)
            finally:
                win.destroy()
        win.events.loaded += on_loaded

    if smoke == 2:
        def on_loaded2():
            try:
                import json
                corners = [[0.106,0.51],[0.491,-0.104],[0.875,0.508],[0.489,1.133]]
                modes = {}
                for m in ("standard", "recall", "precise"):
                    rr = api.preannotate(corners, [1600, 735], "img/b03.jpg", m)
                    modes[m] = {"ok": rr.get("ok"), "n": len(rr.get("buildings") or []), "ms": rr.get("ms"), "error": rr.get("error")}
                base = api.preannotate(corners, [1600, 735], "img/b03.jpg", "standard")
                keep = [[b["tile"][0] + 1, b["tile"][1] + 1] for b in (base.get("buildings") or [])[:10]]
                r2 = api.preannotate(corners, [1600, 735], "img/b03.jpg", "standard", keep)
                imp = api.import_files([resource_path(os.path.join("img", "b03.jpg"))])
                res = {"modes": modes, "supplement": {"ok": r2.get("ok"), "n": len(r2.get("buildings") or []), "existing": len(keep), "ms": r2.get("ms")},
                       "import": {"ok": imp.get("ok"), "items": len(imp.get("items") or []), "bytes": (imp.get("items") or [{}])[0].get("bytes") if imp.get("items") else None}}
                with open(os.path.join(os.path.dirname(sys.executable if getattr(sys, "frozen", False) else __file__), "smoke2_result.json"), "w", encoding="utf-8") as f:
                    json.dump(res, f, ensure_ascii=False)
                print("SMOKE2", res, flush=True)
            finally:
                win.destroy()
        win.events.loaded += on_loaded2

    webview.start(debug=False)

if __name__ == "__main__":
    main()
