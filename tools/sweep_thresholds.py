# -*- coding: utf-8 -*-
'''阈值扫描：在 12 个代表基地上扫 gate_th × emb_th，输出 精确/近差/FP/漏标。'''
import glob, json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
MD = os.path.join(BASE,'models','versions','v65_b35fix')
pa = HybridAnnotator(os.path.join(MD,'hybrid_gate.onnx'), os.path.join(MD,'hybrid_emb.onnx'),
                     os.path.join(MD,'hybrid_protos.npz'), os.path.join(MD,'hybrid_meta.json'),
                     caps_path=os.path.join(MD,'hybrid_caps.json'))
def th_of(x):
    ts = {b['type'] for b in x['buildings']}
    return '16' if ('multi-archer-tower' in ts or 'ricochet-cannon' in ts) else '15'
SUBSET = ['b01','b05','b11','b20','b34','b35','b36','b37','b38','b58','b82','b130']
items = []
for n in SUBSET:
    p = os.path.join(BASE,'dataset','labels',n+'.json')
    x = json.load(open(p, encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',x['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = x['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in x['corners_norm']])
    items.append((n, img, quad, th_of(x), [(b['tile'][0]+.5, b['tile'][1]+.5) for b in x['buildings']]))
print('bases', len(items), '| labels', sum(len(i[4]) for i in items), flush=True)
for gt in (0.50, 0.55, 0.60, 0.65):
    for et in (0.70, 0.75, 0.80):
        ok=near=fp=miss=pred=0
        for (n, img, quad, th, gts) in items:
            out = pa.detect(img, quad, gate_th=gt, emb_th=et, phases=(0.0,0.5), th=th)
            used=set(); pred += len(out)
            for o in out:
                cx, cy = o['center']; best=None
                for gi,g in enumerate(gts):
                    if gi in used: continue
                    dd = abs(cx-g[0])+abs(cy-g[1])
                    if dd < 1.6 and (best is None or dd < best[0]): best=(dd,gi)
                if best is None: fp+=1; continue
                used.add(best[1])
                if best[0] <= 0.6: ok+=1
                else: near+=1
            miss += len(gts)-len(used)
        print('gate=%.2f emb=%.2f exact=%3d/%3d (%.1f%%) near=%3d fp=%3d miss=%3d' % (gt, et, ok, pred, 100.0*ok/max(1,pred), near, fp, miss), flush=True)
print('DONE')
