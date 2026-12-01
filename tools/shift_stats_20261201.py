# -*- coding: utf-8 -*-
'''统计每个基地的预测-标注系统偏移（均值向量），判断四角是否有偏差。'''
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
def run(n):
    d = json.load(open(os.path.join(BASE,'dataset','labels',n+'.json'), encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',d['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = d['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in d['corners_norm']])
    types = {b['type'] for b in d['buildings']}
    th = '16' if ({'multi-archer-tower','ricochet-cannon'} & types) else '15'
    out = pa.detect(img, quad, gate_th=0.60, emb_th=0.75, phases=(0.0,0.5), th=th)
    gts = [(b['tile'][0]+.5, b['tile'][1]+.5) for b in d['buildings']]
    dx, dy, used = [], [], set()
    for o in out:
        cx, cy = o['center']
        best = None
        for gi, g in enumerate(gts):
            if gi in used: continue
            dd = abs(cx-g[0]) + abs(cy-g[1])
            if dd < 1.6 and (best is None or dd < best[0]): best = (dd, gi, cx-g[0], cy-g[1])
        if best:
            used.add(best[1]); dx.append(best[2]); dy.append(best[3])
    if not dx:
        print(n, 'no matches'); return
    print('%-4s matched=%3d mean_shift=(%+.2f,%+.2f) | median=(%+.2f,%+.2f) | absmean=(%.2f,%.2f)' % (
        n, len(dx), float(np.mean(dx)), float(np.mean(dy)), float(np.median(dx)), float(np.median(dy)), float(np.mean(np.abs(dx))), float(np.mean(np.abs(dy)))))
for n in ('b34','b35','b36','b37','b38','b01','b02','b03'):
    run(n)
