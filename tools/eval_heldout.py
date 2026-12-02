# -*- coding: utf-8 -*-
'''在 5 个留出基地（b34–b38）上评估「37 基留出模型」的泛化表现。'''
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
os.environ['CLASHLAB_REFINE_GAIN'] = '0.00'
MD = os.path.join(BASE,'models')
pa = HybridAnnotator(os.path.join(MD,'hybrid_gate.onnx'), os.path.join(MD,'hybrid_emb.onnx'),
                     os.path.join(MD,'hybrid_protos.npz'), os.path.join(MD,'hybrid_meta.json'),
                     caps_path=os.path.join(MD,'hybrid_caps.json'))
def one(n):
    x = json.load(open(os.path.join(BASE,'dataset','labels',n+'.json'), encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',x['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = x['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in x['corners_norm']])
    out = pa.detect(img, quad, gate_th=0.55, emb_th=0.75, phases=(0.0,0.5), th='16')
    gts = [(b['type'], b['tile'][0]+.5, b['tile'][1]+.5) for b in x['buildings']]
    used=set(); ok=near=fp=tok=0
    for o in out:
        cx, cy = o['center']; best=None
        for gi,g in enumerate(gts):
            if gi in used: continue
            dd = abs(cx-g[1])+abs(cy-g[2])
            if dd < 1.6 and (best is None or dd < best[0]): best=(dd,gi)
        if best is None: fp+=1; continue
        used.add(best[1])
        if best[0] <= 0.6:
            ok+=1; tok += (o.get('type') == gts[best[1]][0])
        else: near+=1
    print('%-4s exact=%d/%d (%.1f%%) near=%d fp=%d miss=%d type=%.3f' % (n, ok, len(out), 100.0*ok/max(1,len(out)), near, fp, len(gts)-len(used), tok/max(1,ok)), flush=True)
    return ok, len(out), near, fp, len(gts)-len(used)
tot = [0,0,0,0,0]
for n in ('b34','b35','b36','b37','b38'):
    r = one(n)
    for i in range(5): tot[i] += r[i]
print('HELDOUT TOTAL exact=%d/%d (%.1f%%) near=%d fp=%d miss=%d manual=%d' % (
    tot[0], tot[1], 100.0*tot[0]/max(1,tot[1]), tot[2], tot[3], tot[4], tot[2]+tot[3]+tot[4]))
