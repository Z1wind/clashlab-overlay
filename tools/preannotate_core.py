# -*- coding: utf-8 -*-
"""预标注核心：门控+类型 ONNX 推理，输入图像与四角，输出建筑列表。"""
import json
import os
import numpy as np
import cv2
from clashlab.geo import Calib
from clashlab.assets import STATS

S = 96

def _crop(img, cal, tx, ty, size):
    x0, y0 = tx - 1.5, ty - 1.5
    p = [cal.tile_to_px(x0, y0), cal.tile_to_px(x0 + 4, y0),
         cal.tile_to_px(x0 + 4, y0 + 4), cal.tile_to_px(x0, y0 + 4)]
    H = cv2.getPerspectiveTransform(np.float32(p), np.float32([[0, 0], [size, 0], [size, size], [0, size]]))
    return cv2.warpPerspective(img, H, (size, size), flags=cv2.INTER_AREA)

class PreAnnotator:
    def __init__(self, gate_path, type_path, types_path, providers=None):
        import onnxruntime as ort
        providers = providers or ["CPUExecutionProvider"]
        self.gate = ort.InferenceSession(gate_path, providers=providers)
        self.tnet = ort.InferenceSession(type_path, providers=providers)
        meta = json.load(open(types_path, encoding="utf-8"))
        self.types = meta["types"]
        self.size = int(meta.get("size", 96))
        self.gate_in = self.gate.get_inputs()[0].name
        self.type_in = self.tnet.get_inputs()[0].name

    def _run_batch(self, crops):
        x = np.stack(crops)[:, :, :, ::-1].astype(np.float32) / 255.0
        x = np.transpose(x, (0, 3, 1, 2))
        g = self.gate.run(None, {self.gate_in: x})[0]
        t = self.tnet.run(None, {self.type_in: x})[0]
        eg = np.exp(g - g.max(1, keepdims=True)); pg = eg / eg.sum(1, keepdims=True)
        et = np.exp(t - t.max(1, keepdims=True)); pt = et / et.sum(1, keepdims=True)
        return pg[:, 1], pt

    def detect(self, img, quad, gate_th=0.5, score_th=0.5):
        cal = Calib.from_quad(np.float32(quad), n=44)
        cells = [(cx, cy) for cx in range(2, 42) for cy in range(2, 42)]
        cands = []
        B = 128
        for i in range(0, len(cells), B):
            cs = cells[i:i + B]
            crops = [_crop(img, cal, cx, cy, self.size) for (cx, cy) in cs]
            gprob, tprob = self._run_batch(crops)
            for k, (cx, cy) in enumerate(cs):
                if float(gprob[k]) < gate_th:
                    continue
                cls = int(tprob[k].argmax())
                score = float(gprob[k]) * float(tprob[k].max())
                if score < score_th:
                    continue
                cands.append((score, cls, cx + .5, cy + .5))
        cands.sort(reverse=True)
        kept = []
        for c in cands:
            sz = int((STATS.get(self.types[c[1]]) or {}).get("size") or 2)
            ok = True
            for q in kept:
                qsz = int((STATS.get(self.types[q[1]]) or {}).get("size") or 2)
                sep = (sz + qsz) / 2.0
                if abs(c[2] - q[2]) + abs(c[3] - q[3]) < sep * 1.15:
                    ok = False
                    break
            if ok:
                kept.append(c)
        out = []
        for score, cls, cx, cy in kept:
            out.append({"type": self.types[cls], "score": round(score, 3), "center": [round(cx, 2), round(cy, 2)]})
        return out

class HybridAnnotator:
    """门控(有没有建筑) + embedding 最近邻(类型/背景) + 原型。"""

    def __init__(self, gate_path, emb_path, protos_path, meta_path, providers=None, caps_path=None):
        import json
        import numpy as np
        import onnxruntime as ort
        providers = providers or ["CPUExecutionProvider"]
        self.gate = ort.InferenceSession(gate_path, providers=providers)
        self.emb = ort.InferenceSession(emb_path, providers=providers)
        meta = json.load(open(meta_path, encoding="utf-8"))
        z = np.load(protos_path)
        self.P = z["P"].astype(np.float32)
        self.PC = z["PC"].astype(np.int64)
        self.types = meta["types"]
        self.bg = int(meta.get("bg", len(self.types)))
        self.size = int(meta.get("size", 96))
        self.gate_th = float(meta.get("gate_th", 0.85))
        self.emb_th = float(meta.get("emb_th", 0.85))
        self.building_mask = self.PC != self.bg
        self.caps_table = {}
        self.th = 16
        if caps_path and os.path.exists(caps_path):
            try:
                cj = json.load(open(caps_path, encoding="utf-8"))
                self.caps_table = {int(k): v for k, v in cj.items() if str(k).isdigit()}
            except Exception:
                self.caps_table = {}
        self.caps16 = self.caps_table.get(16)

    def _run(self, crops):
        import numpy as np
        x = np.stack(crops)[:, :, :, ::-1].astype(np.float32) / 255.0
        x = np.transpose(x, (0, 3, 1, 2))
        gp = self.gate.run(None, {self.gate.get_inputs()[0].name: x})[0]
        e = self.emb.run(None, {self.emb.get_inputs()[0].name: x})[0]
        eg = np.exp(gp - gp.max(1, keepdims=True)); pg = eg / eg.sum(1, keepdims=True)
        return pg[:, 1], e

    def detect(self, img, quad, gate_th=None, emb_th=None, phases=(0.0,), caps=None, th=None):
        import numpy as np
        gate_th = self.gate_th if gate_th is None else gate_th
        emb_th = self.emb_th if emb_th is None else emb_th
        cal = Calib.from_quad(np.float32(quad), n=44)
        cells = [(cx + off, cy + off) for off in phases for cx in range(2, 42) for cy in range(2, 42)]
        cands = []
        B = 128
        for i in range(0, len(cells), B):
            cs = cells[i:i + B]
            crops = [_crop(img, cal, cx, cy, self.size) for (cx, cy) in cs]
            gprob, embs = self._run(crops)
            sim = embs @ self.P.T
            for k, (cx, cy) in enumerate(cs):
                if float(gprob[k]) < gate_th:
                    continue
                row = sim[k]
                bidx = int(row[self.building_mask].argmax()) if self.building_mask.any() else 0
                bmap = np.flatnonzero(self.building_mask)
                idx = int(bmap[bidx])
                bs = float(row[idx])
                bgmax = float(row[~self.building_mask].max()) if (~self.building_mask).any() else -1.0
                if bs < emb_th or bs <= bgmax:
                    continue
                cands.append((bs, int(self.PC[idx]), cx + .5, cy + .5))
        if caps is False:
            cap_map = None
        elif isinstance(caps, dict):
            cap_map = caps
        else:
            cap_map = self.caps_table.get(int(th if th is not None else self.th))
        type_counts = {}
        cands.sort(reverse=True)
        kept = []
        for c in cands:
            if cap_map is not None:
                cname = self.types[c[1]]
                lim = cap_map.get(cname)
                if lim is not None and type_counts.get(cname, 0) >= int(lim):
                    continue
            sz = int((STATS.get(self.types[c[1]]) or {}).get("size") or 2)
            ok = True
            for q in kept:
                qsz = int((STATS.get(self.types[q[1]]) or {}).get("size") or 2)
                if abs(c[2] - q[2]) + abs(c[3] - q[3]) < (sz + qsz) / 2.0 * 1.15:
                    ok = False
                    break
            if ok:
                kept.append(c)
                if cap_map is not None:
                    cname = self.types[c[1]]
                    type_counts[cname] = type_counts.get(cname, 0) + 1
        out = []
        for score, cls, cx, cy in kept:
            out.append({"type": self.types[cls], "score": round(score, 3), "center": [round(cx, 2), round(cy, 2)]})
        return out
