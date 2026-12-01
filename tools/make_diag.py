# -*- coding: utf-8 -*-
"""四色诊断图：绿=命中(<=0.6格) 黄=近(<=1.6) 红=无对应label(FP) 蓝=漏标(label无pred)。"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
pa = HybridAnnotator(os.path.join(BASE,'models','hybrid_gate.onnx'), os.path.join(BASE,'models','hybrid_emb.onnx'),
                     os.path.join(BASE,'models','hybrid_protos.npz'), os.path.join(BASE,'models','hybrid_meta.json'),
                     caps_path=os.path.join(BASE,'models','hybrid_caps.json'))
def th_of(d):
    types = {b['type'] for b in d['buildings']}
    return '16' if ('multi-archer-tower' in types or 'ricochet-cannon' in types) else '15'
def diag(n, crop_quads=4):
    d = json.load(open(os.path.join(BASE,'dataset','labels',n+'.json'), encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',d['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = d['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in d['corners_norm']])
    cal = Calib.from_quad(quad, n=44)
    out = pa.detect(img, quad, gate_th=0.60, emb_th=0.75, phases=(0.0,0.5), th=th_of(d))
    gts = [(b['tile'][0]+.5, b['tile'][1]+.5) for b in d['buildings']]
    canvas = img.copy()
    matched = set(); fp = 0; near = 0; ok = 0
    for o in out:
        cx, cy = o['center']
        best = None
        for gi, g in enumerate(gts):
            dd = abs(cx-g[0]) + abs(cy-g[1])
            if dd < 1.6 and (best is None or dd < best[0]): best = (dd, gi)
        p = cal.tile_to_px(cx, cy); px, py = int(p[0]), int(p[1])
        if best:
            matched.add(best[1])
            if best[0] <= 0.6:
                ok += 1; cv2.circle(canvas, (px, py), 7, (0, 220, 0), -1)
            else:
                near += 1; cv2.circle(canvas, (px, py), 9, (0, 220, 255), 2)
        else:
            fp += 1; cv2.circle(canvas, (px, py), 9, (0, 0, 255), 2)
    miss = [i for i in range(len(gts)) if i not in matched]
    for i in miss:
        p = cal.tile_to_px(gts[i][0], gts[i][1])
        cv2.circle(canvas, (int(p[0]), int(p[1])), 6, (255, 120, 0), -1)
    tag = '%s labels=%d pred=%d ok=%d near=%d fp=%d miss=%d' % (n, len(gts), len(out), ok, near, fp, len(miss))
    full = os.path.join(BASE, 'out', 'logs', 'diag_%s.png' % n)
    cv2.imencode('.png', canvas)[1].tofile(full)
    print(tag, '->', full)
    H, W = canvas.shape[:2]
    if crop_quads == 4:
        for i, (x0, y0, x1, y1) in enumerate(((0,0,W//2,H//2),(W//2,0,W,H//2),(0,H//2,W//2,H),(W//2,H//2,W,H))):
            sub = canvas[y0:y1, x0:x1]
            sub = cv2.resize(sub, (sub.shape[1]*2, sub.shape[0]*2), interpolation=cv2.INTER_NEAREST)
            p = os.path.join(BASE, 'out', 'logs', 'diag_%s_q%d.png' % (n, i))
            cv2.imencode('.png', sub)[1].tofile(p)
    return tag
for n in sys.argv[1:]:
    diag(n)
